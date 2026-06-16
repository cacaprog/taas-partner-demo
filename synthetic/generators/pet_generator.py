"""Synthetic data generator for DP-PET-001."""

from pathlib import Path

import numpy as np
import pandas as pd

from synthetic.generators.base_generator import BaseGenerator


class PetGenerator(BaseGenerator):
    def __init__(
        self,
        config_path: str,
        seed: int,
        mode: str = "demo",
        n_customers: int | None = None,
    ):
        super().__init__(config_path, seed, mode)
        self.n_customers = n_customers or self.global_config.get("n_customers_default", 5000)
        self.profiles = self.load_profiles("synthetic/profiles/pet_customer_profiles.yaml")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, output_dir: str) -> None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        customers = self._generate_customers()
        orders_df, esp_df, subs_df = self._generate_tables(customers)

        orders_df, issues_orders = self._apply_order_injections(orders_df)
        esp_df, issues_esp = self._apply_esp_injections(esp_df)
        subs_df, issues_subs = self._apply_sub_injections(subs_df)

        orders_df.to_csv(out / "orders.csv", index=False)
        esp_df.to_csv(out / "esp_events.csv", index=False)
        subs_df.to_csv(out / "subscriptions.csv", index=False)

        all_issues = issues_orders + issues_esp + issues_subs
        self.write_injected_issues(str(out), all_issues)

        print(f"[{self.config['case_id']}] orders.csv        {len(orders_df):,} rows")
        print(f"[{self.config['case_id']}] esp_events.csv    {len(esp_df):,} rows")
        print(f"[{self.config['case_id']}] subscriptions.csv {len(subs_df):,} rows")
        print(f"[{self.config['case_id']}] injected_issues   {len(all_issues)} issues")

    # ------------------------------------------------------------------
    # Private generation helpers
    # ------------------------------------------------------------------

    def _generate_customers(self) -> list[dict]:
        cfg = self.config
        channels = list(cfg["acquisition_channels"].keys())
        channel_weights = np.array(list(cfg["acquisition_channels"].values()))
        channel_weights /= channel_weights.sum()

        ltv_mults = cfg.get("ltv_multiplier_by_channel", {})
        freq_mults = cfg.get("frequency_modifier_by_channel", {})
        churn_mults = cfg.get("churn_modifier_by_channel", {})

        sub_rate = cfg["subscription_club"]["subscriber_rate"]
        customers = []
        for _ in range(self.n_customers):
            profile = self.sample_profile(self.profiles)
            is_sub = self.rng.random() < sub_rate
            channel = self.rng.choice(channels, p=channel_weights)
            churn_mult = churn_mults.get(channel, 1.0)
            effective_churn = min(0.99, max(0.01, profile["churn_prob"] * churn_mult))
            churn = self.rng.random() < effective_churn
            history_window = (self.snapshot_date - self.history_start).days
            first_order_offset = int(self.rng.uniform(60, history_window))
            first_order = self.snapshot_date - pd.Timedelta(days=first_order_offset)
            customers.append({
                "customer_id": self.gen_uuid(),
                "customer_email": self.fake.unique.email(),
                "profile": profile,
                "churn_label": churn,
                "churn_type": profile["churn_type_if_churn"] if churn else None,
                "is_subscriber": is_sub,
                "channel": channel,
                "first_order_date": first_order,
                "ltv_mult": ltv_mults.get(channel, 1.0),
                "freq_mult": freq_mults.get(channel, 1.0),
            })
        return customers

    def _generate_tables(self, customers: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        cfg = self.config
        categories = list(cfg["product_categories"].keys())
        cat_weights = np.array(list(cfg["product_categories"].values()))
        cat_weights /= cat_weights.sum()

        all_orders = []
        all_events = []
        all_subs = []

        n_orders_mean = self.global_config.get("n_orders_per_active_customer", 8.5)
        gmv_mean = cfg["avg_order_value"]["mean"]
        gmv_std = cfg["avg_order_value"]["std"]
        gmv_sigma = np.sqrt(np.log(1 + (gmv_std / gmv_mean) ** 2))
        gmv_mu = np.log(gmv_mean) - gmv_sigma ** 2 / 2

        for cust in customers:
            profile = cust["profile"]
            freq_mean = max(1.0, profile["rfm"]["frequency_orders"]["mean"] * cust["freq_mult"])
            n_orders = max(1, int(self.rng.poisson(freq_mean)))
            cat = self.rng.choice(categories, p=cat_weights)
            cycle = cfg["reorder_cycle_days"][cat]
            order_date = cust["first_order_date"]
            for i in range(n_orders):
                gmv = float(self.rng.lognormal(gmv_mu, gmv_sigma)) * cust["ltv_mult"]
                status_roll = self.rng.random()
                if status_roll < 0.04:
                    status = "cancelled"
                elif status_roll < 0.06:
                    status = "refunded"
                else:
                    status = "completed"
                all_orders.append({
                    "order_id": self.gen_uuid(),
                    "customer_id": cust["customer_id"],
                    "customer_email": cust["customer_email"],
                    "order_date": order_date,
                    "order_status": status,
                    "gmv": round(gmv, 2),
                    "product_category": cat,
                    "channel_source": cust["channel"],
                    "is_subscription": cust["is_subscriber"],
                    "utm_source": cust["channel"] if self.rng.random() > 0.15 else None,
                })
                gap = max(1, int(self.sample_normal_positive(cycle["mean"], cycle["std"])))
                order_date = order_date + pd.Timedelta(days=gap)
                if order_date > self.snapshot_date:
                    break

            # ESP events
            n_events = max(1, int(self.rng.poisson(n_orders * 3)))
            engagement = float(self.rng.beta(2 if not cust["churn_label"] else 1,
                                              5 if not cust["churn_label"] else 8))
            for _ in range(n_events):
                evt_offset = int(self.rng.uniform(0, 540))
                evt_date = self.snapshot_date - pd.Timedelta(days=evt_offset)
                evt_type = self.rng.choice(
                    ["open", "click", "purchase_trigger", "unsubscribe"],
                    p=[0.50, 0.30, 0.15, 0.05],
                )
                all_events.append({
                    "customer_id": cust["customer_id"],
                    "customer_email": cust["customer_email"],
                    "event_type": evt_type,
                    "event_date": evt_date,
                    "campaign_id": self.gen_uuid()[:8] if self.rng.random() > 0.40 else None,
                    "engagement_score": round(max(0.0, min(engagement + self.rng.normal(0, 0.05), 1.0)), 3),
                })

            # Subscription
            if cust["is_subscriber"]:
                sub_status_roll = self.rng.random()
                if cust["churn_label"]:
                    sub_status = "cancelled"
                elif sub_status_roll < 0.07:
                    sub_status = "paused"
                else:
                    sub_status = "active"
                cancel_date = None
                cancel_reason = None
                if sub_status == "cancelled":
                    days_back = int(self.rng.uniform(10, 180))
                    cancel_date = self.snapshot_date - pd.Timedelta(days=days_back)
                    cancel_reason = self.rng.choice(["product_change", "price", "forgot", "other"])
                all_subs.append({
                    "customer_id": cust["customer_id"],
                    "subscription_status": sub_status,
                    "start_date": cust["first_order_date"].date(),
                    "cancellation_date": cancel_date.date() if cancel_date else None,
                    "cancellation_reason": cancel_reason,
                    "product_category": cat,
                })

        orders_df = pd.DataFrame(all_orders)
        esp_df = pd.DataFrame(all_events)
        subs_df = pd.DataFrame(all_subs)

        # Filter to history window
        orders_df = orders_df[orders_df["order_date"] <= self.snapshot_date].copy()
        esp_df = esp_df[esp_df["event_date"] <= self.snapshot_date].copy()
        return orders_df, esp_df, subs_df

    def _apply_order_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        specs = [
            {
                "id": "pet-issue-001", "type": "guest_checkout",
                "column": "customer_id",
                "rate": ic.get("guest_checkout_rate", 0.28),
                "value": None,
                "description": f"{ic.get('guest_checkout_rate', 0.28):.0%} dos pedidos sem customer_id",
                "expected_finding": "DIAG-001 deve reportar fill_rate de customer_id e classificar como RISCO",
                "severity": "medium", "affected_table": "orders.csv",
            },
            {
                "id": "pet-issue-002", "type": "utm_missing",
                "column": "channel_source",
                "rate": ic.get("utm_missing_rate", 0.22),
                "value": None,
                "description": f"{ic.get('utm_missing_rate', 0.22):.0%} dos pedidos sem channel_source",
                "expected_finding": "DIAG-001 deve alertar que análise de cohort terá cobertura reduzida",
                "severity": "medium", "affected_table": "orders.csv",
            },
            {
                "id": "pet-issue-005", "type": "negative_gmv",
                "column": "gmv",
                "rate": ic.get("negative_gmv_rate", 0.008),
                "value": -1.0,
                "description": "Estornos com GMV negativo",
                "expected_finding": "DIAG-001 deve filtrar e alertar linhas com GMV < 0",
                "severity": "low", "affected_table": "orders.csv",
            },
        ]
        return self.inject_issues(df, specs)

    def _apply_esp_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        specs = [
            {
                "id": "pet-issue-003", "type": "esp_customer_id_mismatch",
                "column": "customer_id",
                "rate": ic.get("esp_customer_id_mismatch", 0.08),
                "value": None,
                "description": "8% dos eventos de e-mail sem customer_id",
                "expected_finding": "DIAG-001 deve reportar mismatch entre pedidos e ESP",
                "severity": "medium", "affected_table": "esp_events.csv",
            },
        ]
        return self.inject_issues(df, specs)

    def _apply_sub_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        specs = [
            {
                "id": "pet-issue-004", "type": "subscription_status_inconsistency",
                "column": "subscription_status",
                "rate": ic.get("subscription_status_inconsistency", 0.04),
                "value": "unknown",
                "description": "4% de assinantes com status conflitante",
                "expected_finding": "DIAG-001 deve reportar valores inválidos em subscription_status",
                "severity": "low", "affected_table": "subscriptions.csv",
            },
        ]
        return self.inject_issues(df, specs)
