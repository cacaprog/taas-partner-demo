"""Synthetic data generator for DP-SAAS-001."""

import uuid
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from synthetic.generators.base_generator import BaseGenerator

_SAAS_VERTICALS = [
    "fintech", "healthtech", "edtech", "hr_tech", "logtech",
    "martech", "legaltech", "proptech", "retailtech", "insuretech",
    "agritech", "govtech", "securitytech", "devtools", "mediatech",
]


class SaasGenerator(BaseGenerator):
    def __init__(
        self,
        config_path: str,
        seed: int,
        mode: str = "demo",
        n_accounts: int | None = None,
    ):
        super().__init__(config_path, seed, mode)
        self.n_accounts = n_accounts or self.config.get("n_accounts", 280)
        self.profiles = self.load_profiles("synthetic/profiles/saas_account_profiles.yaml")

    def generate(self, output_dir: str) -> None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        accounts_df, acct_meta = self._generate_accounts()
        usage_df = self._generate_product_usage(acct_meta)
        leads_df = self._generate_leads()

        accounts_df, issues_a = self._apply_account_injections(accounts_df)
        usage_df, issues_u = self._apply_usage_injections(usage_df)
        leads_df, issues_l = self._apply_lead_injections(leads_df)

        accounts_df.to_csv(out / "accounts.csv", index=False)
        usage_df.to_csv(out / "product_usage.csv", index=False)
        leads_df.to_csv(out / "leads.csv", index=False)

        all_issues = issues_a + issues_u + issues_l
        self.write_injected_issues(str(out), all_issues)

        print(f"[{self.config['case_id']}] accounts.csv      {len(accounts_df):,} rows")
        print(f"[{self.config['case_id']}] product_usage.csv {len(usage_df):,} rows")
        print(f"[{self.config['case_id']}] leads.csv         {len(leads_df):,} rows")
        print(f"[{self.config['case_id']}] injected_issues   {len(all_issues)} issues")

    # ------------------------------------------------------------------

    def _generate_accounts(self) -> tuple[pd.DataFrame, list[dict]]:
        cfg = self.config
        segments = list(cfg["account_segments"].keys())
        seg_weights = np.array([cfg["account_segments"][s]["weight"] for s in segments])
        seg_weights /= seg_weights.sum()
        cs_owners = cfg.get("cs_owners", ["CS Agent"])
        plans_map = cfg.get("plans_by_segment", {})
        contract_mean = cfg["contract_duration_months"]["mean"]
        contract_std = cfg["contract_duration_months"]["std"]

        rows = []
        meta = []
        for _ in range(self.n_accounts):
            seg = self.rng.choice(segments, p=seg_weights)
            seg_cfg = cfg["account_segments"][seg]
            mrr = float(self.rng.uniform(seg_cfg["mrr_min"], seg_cfg["mrr_max"]))
            churn_annual = cfg["churn_rate_annual"][seg]
            is_churned = self.rng.random() < churn_annual
            status = "churned" if is_churned else ("paused" if self.rng.random() < 0.04 else "active")
            contract_months = max(1, int(self.rng.normal(contract_mean, contract_std)))
            history_window = (self.snapshot_date - self.history_start).days
            start_offset = int(self.rng.uniform(30, history_window))
            contract_start = self.snapshot_date - pd.Timedelta(days=start_offset)
            renewal = contract_start + pd.Timedelta(days=contract_months * 30)
            plan = plans_map.get(seg, "growth")
            acct_id = self.gen_uuid()
            rows.append({
                "account_id": acct_id,
                "account_name": self.fake.company(),
                "mrr": round(mrr, 2),
                "plan": plan,
                "contract_start": contract_start.date(),
                "renewal_date": renewal.date(),
                "status": status,
                "cs_owner": self.rng.choice(cs_owners),
                "account_segment": seg,
            })
            profile = next(p for p in self.profiles if p["name"] == seg)
            churn_signal_days = profile.get("churn_signal_start_days", 90)
            churn_date = (self.snapshot_date - pd.Timedelta(days=int(self.rng.uniform(30, churn_signal_days)))
                          if is_churned else None)
            meta.append({
                "account_id": acct_id,
                "segment": seg,
                "is_churned": is_churned,
                "churn_date": churn_date,
                "profile": profile,
            })
        return pd.DataFrame(rows), meta

    def _generate_product_usage(self, acct_meta: list[dict]) -> pd.DataFrame:
        cfg = self.config
        history_days = (self.snapshot_date - self.history_start).days
        usage_window = min(history_days, 365)
        gap_days = int(cfg["data_quality_issues"].get("product_usage_gap_days", 14))
        gap_start = self.snapshot_date - pd.Timedelta(days=180)
        gap_end = gap_start + pd.Timedelta(days=gap_days)

        rows = []
        for acct in acct_meta:
            profile = acct["profile"]
            health = profile.get("product_health", {})
            is_churned = acct["is_churned"]
            churn_date = acct["churn_date"]
            for d in range(usage_window):
                day = self.snapshot_date - pd.Timedelta(days=d)
                if gap_start <= day <= gap_end:
                    continue
                days_to_churn = (churn_date - day).days if (is_churned and churn_date and day < churn_date) else 999
                decline_factor = max(0.1, 1.0 - max(0, (90 - days_to_churn) / 90)) if is_churned else 1.0
                h_login = health.get("login_days_per_week", {})
                target_login = h_login.get("churning", 1.0) if is_churned else h_login.get("healthy", 4.5)
                login = int(max(0, self.rng.poisson(target_login * decline_factor)))
                h_feat = health.get("features_used_per_day", {})
                target_feat = h_feat.get("churning", 2) if is_churned else h_feat.get("healthy", 7)
                features = int(max(0, self.rng.poisson(max(0.1, target_feat * decline_factor))))
                h_tickets = health.get("support_tickets_monthly", {})
                ticket_lambda = (h_tickets.get("churning", 2.0) if is_churned else h_tickets.get("healthy", 0.8)) / 30
                tickets = int(self.rng.poisson(ticket_lambda))
                rows.append({
                    "account_id": acct["account_id"],
                    "event_date": day.date(),
                    "login_count": login,
                    "features_used": features,
                    "session_duration_min": round(float(max(0, self.rng.normal(30 * decline_factor, 10))), 1),
                    "support_tickets_opened": tickets,
                    "api_calls": int(max(0, self.rng.poisson(login * 5 * decline_factor))),
                })
        return pd.DataFrame(rows)

    def _generate_leads(self) -> pd.DataFrame:
        cfg = self.config
        leads_cfg = cfg["leads"]
        n_leads = leads_cfg["n_total_leads"]
        base_conv = leads_cfg["conversion_rate"]
        signals = leads_cfg["conversion_signals"]
        sources = list(cfg["lead_sources"].keys())
        src_weights = np.array([cfg["lead_sources"][s]["weight"] for s in sources])
        src_weights /= src_weights.sum()
        src_mult = {s: cfg["lead_sources"][s]["conversion_mult"] for s in sources}
        sizes = ["1-10", "11-50", "51-200", "201-500"]
        titles = ["CMO", "Head of Growth", "VP Sales", "CEO", "Founder"]

        rows = []
        for _ in range(n_leads):
            source = self.rng.choice(sources, p=src_weights)
            demo = bool(self.rng.random() < 0.25)
            trial = bool(self.rng.random() < 0.20)
            pricing_visits = int(self.rng.poisson(1.5))
            email_clicks = int(self.rng.poisson(1.0))
            size = self.rng.choice(sizes, p=[0.30, 0.35, 0.25, 0.10])
            size_fit = size in ["51-200", "201-500"]

            logit = (
                (signals["demo_requested"] - 1) * demo
                + (signals["free_trial_active"] - 1) * trial
                + (signals["pricing_page_visits"] - 1) * (pricing_visits >= 3)
                + (signals["email_clicks_3d"] - 1) * (email_clicks >= 2)
                + (signals["company_size_fit"] - 1) * size_fit
            )
            p_conv = base_conv * src_mult[source] * np.exp(logit * 0.15)
            p_conv = min(0.95, max(0.01, p_conv))
            converted = bool(self.rng.random() < p_conv)
            created_offset = int(self.rng.uniform(30, 540))
            created = self.snapshot_date - pd.Timedelta(days=created_offset)
            conv_date = None
            days_to_conv = None
            if converted:
                days_to_conv = max(1, int(self.rng.normal(leads_cfg["avg_deal_cycle_days"], 15)))
                conv_date = created + pd.Timedelta(days=days_to_conv)
                if conv_date > self.snapshot_date:
                    converted = False
                    conv_date = None
                    days_to_conv = None
            rows.append({
                "lead_id": self.gen_uuid(),
                "company_name": self.fake.company(),
                "contact_name": self.fake.name(),
                "contact_title": self.rng.choice(titles),
                "company_size": size,
                "vertical": self.rng.choice(_SAAS_VERTICALS),
                "lead_source": source,
                "created_date": created.date(),
                "demo_requested": demo,
                "free_trial_active": trial,
                "pricing_page_visits": pricing_visits,
                "email_clicks_3d": email_clicks,
                "converted": converted,
                "conversion_date": conv_date.date() if conv_date else None,
                "days_to_conversion": days_to_conv,
            })
        return pd.DataFrame(rows)

    def _apply_account_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        specs = [
            {
                "id": "saas-issue-001", "type": "renewal_date_missing",
                "column": "renewal_date",
                "rate": ic.get("renewal_date_missing", 0.07),
                "value": None,
                "description": "7% sem renewal_date — risco para RETEN-001",
                "expected_finding": "DIAG-001 deve reportar renewal_date completeness como RISCO",
                "severity": "high", "affected_table": "accounts.csv",
            },
        ]
        df, issues = self.inject_issues(df, specs)

        # MRR mismatch: add a second MRR column with discrepancies
        mismatch_rate = ic.get("mrr_crm_financial_mismatch", 0.11)
        df = df.copy()
        df["mrr_financial"] = df["mrr"]
        mask = self.rng.random(len(df)) < mismatch_rate
        df.loc[mask, "mrr_financial"] = df.loc[mask, "mrr"] * self.rng.uniform(0.8, 1.2, mask.sum())
        df["mrr_financial"] = df["mrr_financial"].round(2)
        issues.append({
            "id": "saas-issue-002", "type": "mrr_crm_financial_mismatch",
            "description": f"{mismatch_rate:.0%} das contas com MRR divergente entre CRM e financeiro",
            "rate": mismatch_rate,
            "expected_finding": "DIAG-001 deve reportar discrepância MRR entre colunas como BLOQUEANTE",
            "severity": "high", "affected_table": "accounts.csv",
            "affected_column": "mrr_financial",
            "n_affected": int(mask.sum()),
        })
        return df, issues

    def _apply_usage_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        cfg = self.config
        gap_days = int(cfg["data_quality_issues"].get("product_usage_gap_days", 14))
        issues = [{
            "id": "saas-issue-004", "type": "product_usage_gap_days",
            "description": f"Gap de {gap_days} dias sem dados de uso (outage simulado)",
            "rate": 1.0,
            "expected_finding": "DIAG-001 deve detectar gap temporal nos dados de uso",
            "severity": "medium", "affected_table": "product_usage.csv",
            "affected_column": "event_date",
            "n_affected": 0,
        }]
        return df, issues

    def _apply_lead_injections(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
        ic = self.issue_config
        rate = ic.get("account_contact_not_linked", 0.09)
        issues = [{
            "id": "saas-issue-003", "type": "account_contact_not_linked",
            "description": f"{rate:.0%} dos leads sem account_id (CRM estrutural)",
            "rate": rate,
            "expected_finding": "DIAG-001 deve reportar leads sem account_id como RISCO estrutural",
            "severity": "high", "affected_table": "leads.csv",
            "affected_column": "account_id",
            "n_affected": int(len(df) * rate),
        }]
        return df, issues
