"""Synthetic data generator for DP-MODA-001."""

from pathlib import Path

import numpy as np
import pandas as pd

from synthetic.generators.base_generator import BaseGenerator


class ModaGenerator(BaseGenerator):
    def __init__(
        self,
        config_path: str,
        seed: int,
        mode: str = "demo",
        n_customers: int | None = None,
    ):
        super().__init__(config_path, seed, mode)
        self.n_customers = n_customers or self.global_config.get("n_customers_default", 5000)
        self.profiles = self.load_profiles("synthetic/profiles/moda_customer_profiles.yaml")

    def generate(self, output_dir: str) -> None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        customers = self._generate_customers()
        orders_df, esp_df = self._generate_tables(customers)

        orders_df, issues_orders = self._apply_order_injections(orders_df)
        esp_df, issues_esp = self._apply_esp_injections(esp_df)

        orders_df.to_csv(out / "orders.csv", index=False)
        esp_df.to_csv(out / "esp_events.csv", index=False)

        all_issues = issues_orders + issues_esp
        self.write_injected_issues(str(out), all_issues)

        print(f"[{self.config['case_id']}] orders.csv     {len(orders_df):,} rows")
        print(f"[{self.config['case_id']}] esp_events.csv {len(esp_df):,} rows")
        print(f"[{self.config['case_id']}] injected_issues {len(all_issues)} issues")

    def _generate_customers(self) -> list[dict]:
        cfg = self.config
        channels = list(cfg["acquisition_channels"].keys())
        channel_weights = np.array(list(cfg["acquisition_channels"].values()))
        channel_weights /= channel_weights.sum()

        categories = list(cfg["product_categories"].keys())
        cat_weights = np.array(list(cfg["product_categories"].values()))
        cat_weights /= cat_weights.sum()

        customers = []
        for _ in range(self.n_customers):
            profile = self.sample_profile(self.profiles)
            churn = self.rng.random() < profile["churn_prob"]
            channel = self.rng.choice(channels, p=channel_weights)
            first_cat = self.rng.choice(categories, p=cat_weights)
            history_window = (self.snapshot_date - self.history_start).days
            first_order_offset = int(self.rng.uniform(60, history_window))
            first_order = self.snapshot_date - pd.Timedelta(days=first_order_offset)
            customers.append({
                "customer_id": self.gen_uuid(),
                "customer_email": self.fake.unique.email(),
                "profile": profile,
                "churn_label": churn,
                "channel": channel,
                "first_purchase_category": first_cat,
                "first_order_date": first_order,
            })
        return customers

    def _generate_tables(self, customers: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
        cfg = self.config
        seasonality = {int(k): v for k, v in cfg["seasonality"].items()}
        n_orders_mean = cfg["avg_orders_per_customer_per_year"]
        categories = list(cfg["product_categories"].keys())
        cat_weights = np.array(list(cfg["product_categories"].values()))
        cat_weights /= cat_weights.sum()

        gmv_mean = cfg["avg_order_value"]["mean"]
        gmv_std = cfg["avg_order_value"]["std"]
        gmv_sigma = np.sqrt(np.log(1 + (gmv_std / gmv_mean) ** 2))
        gmv_mu = np.log(gmv_mean) - gmv_sigma ** 2 / 2
        discount_rate = cfg.get("discount_rate", 0.35)

        all_orders = []
        all_events = []

        for cust in customers:
            profile_freq = cust["profile"]["rfm"]["frequency_orders"]["mean"]
            n_orders = max(1, int(self.rng.poisson(profile_freq)))
            order_date = cust["first_order_date"]
            prev_cat = cust["first_purchase_category"]
            for i in range(n_orders):
                # apply seasonality multiplier
                month = order_date.month
                season_mult = seasonality.get(month, 1.0)
                if self.rng.random() > season_mult:
                    order_date = order_date + pd.Timedelta(days=30)
                    if order_date > self.snapshot_date:
                        break
                cat = self.rng.choice(categories, p=cat_weights)
                cycle = cfg["reorder_cycle_days"][cat]
                gmv = float(self.rng.lognormal(gmv_mu, gmv_sigma))
                discount = self.rng.random() < discount_rate
                discount_pct = float(self.rng.uniform(0.05, 0.60)) if discount else None
                status_roll = self.rng.random()
                status = "cancelled" if status_roll < 0.04 else ("refunded" if status_roll < 0.06 else "completed")
                all_orders.append({
                    "order_id": self.gen_uuid(),
                    "customer_id": cust["customer_id"],
                    "customer_email": cust["customer_email"],
                    "order_date": order_date,
                    "order_status": status,
                    "gmv": round(gmv, 2),
                    "product_category": cat,
                    "first_purchase_category": cust["first_purchase_category"],
                    "channel_source": cust["channel"],
                    "discount_applied": discount,
                    "discount_pct": round(discount_pct, 2) if discount_pct else None,
                    "utm_source": cust["channel"] if self.rng.random() > 0.15 else None,
                })
                gap = max(1, int(self.sample_normal_positive(cycle["mean"], cycle["std"])))
                order_date = order_date + pd.Timedelta(days=gap)
                if order_date > self.snapshot_date:
                    break

            # ESP events
            n_events = max(1, int(self.rng.poisson(n_orders * 2.5)))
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

        orders_df = pd.DataFrame(all_orders)
        esp_df = pd.DataFrame(all_events)
        orders_df = orders_df[orders_df["order_date"] <= self.snapshot_date].copy()
        esp_df = esp_df[esp_df["event_date"] <= self.snapshot_date].copy()
        return orders_df, esp_df

    def _apply_order_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        specs = [
            {
                "id": "moda-issue-001", "type": "guest_checkout",
                "column": "customer_id",
                "rate": ic.get("guest_checkout_rate", 0.33),
                "value": None,
                "description": f"{ic.get('guest_checkout_rate', 0.33):.0%} dos pedidos sem customer_id",
                "expected_finding": "DIAG-001 deve reportar guest checkout rate como RISCO",
                "severity": "medium", "affected_table": "orders.csv",
            },
            {
                "id": "moda-issue-002", "type": "utm_missing",
                "column": "channel_source",
                "rate": ic.get("utm_missing_rate", 0.31),
                "value": None,
                "description": f"{ic.get('utm_missing_rate', 0.31):.0%} dos pedidos sem channel_source",
                "expected_finding": "DIAG-001 deve alertar gap UTM para EXPAN-001",
                "severity": "medium", "affected_table": "orders.csv",
            },
            {
                "id": "moda-issue-003", "type": "discount_flag_missing",
                "column": "discount_applied",
                "rate": ic.get("discount_flag_missing", 0.15),
                "value": None,
                "description": "15% sem flag de desconto — afeta EXPAN-001",
                "expected_finding": "DIAG-001 deve alertar missing discount_applied flag",
                "severity": "medium", "affected_table": "orders.csv",
            },
        ]
        df, issues = self.inject_issues(df, specs)

        # Duplicate orders injection (row-level duplication, not column nulling)
        dup_rate = ic.get("duplicate_orders", 0.02)
        if dup_rate > 0:
            n_dups = max(1, int(len(df) * dup_rate))
            dup_rows = df.sample(n=n_dups, random_state=int(self.seed)).copy()
            df = pd.concat([df, dup_rows], ignore_index=True)
            issues.append({
                "id": "moda-issue-004", "type": "duplicate_orders",
                "description": f"{dup_rate:.0%} de pedidos duplicados",
                "rate": dup_rate,
                "expected_finding": "DIAG-001 deve detectar e reportar pedidos duplicados",
                "severity": "medium", "affected_table": "orders.csv",
                "affected_column": "order_id",
                "n_affected": n_dups,
            })
        return df, issues

    def _apply_esp_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        return df, []
