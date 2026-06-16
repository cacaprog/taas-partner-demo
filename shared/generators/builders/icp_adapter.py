"""ICP differentiation adapter for Universal Output Template.

Transforms a ReportContext produced by a TaskContentMap by applying
ICP-specific language rules. Pure function — returns a new context,
never mutates the input.
"""

from __future__ import annotations

import copy
from typing import Any


class IcpAdapter:
    """Apply ICP differentiation rules to a canonical ReportContext."""

    # B2B SaaS tier labels that require the automation restriction note
    _SAAS_RESTRICTED_TIERS = {"ENTERPRISE", "MID-MARKET", "CRITICAL", "HIGH"}

    # RFM segment name map for E-commerce action rows
    _RFM_MAP = {
        "HOT": "Champions",
        "WARM": "Loyal Customers",
        "NURTURE": "Potential Loyalists",
        "SUPRIMIR": "Hibernating / Lost",
        "SUPPRESS": "Hibernating / Lost",
    }

    def apply(self, context: dict, icp: str) -> dict:
        """Apply ICP rules. Returns a new context dict, never mutates input."""
        ctx = copy.deepcopy(context)
        if icp == "b2b_saas":
            return self._apply_saas_rules(ctx)
        if icp == "ecommerce":
            return self._apply_ecomm_rules(ctx)
        return ctx

    # ── B2B SaaS ────────────────────────────────────────────────────────

    def _apply_saas_rules(self, ctx: dict) -> dict:
        # Enforce automation_restriction on enterprise/critical-tier rows
        for row in ctx.get("panel_actions", {}).get("rows", []):
            tier = row.get("tier_label", "").upper()
            if any(label in tier for label in self._SAAS_RESTRICTED_TIERS):
                row["automation_restriction"] = True
        return ctx

    # ── E-commerce ──────────────────────────────────────────────────────

    def _apply_ecomm_rules(self, ctx: dict) -> dict:
        # Replace MRR labels with Receita in metric boxes
        for metric in ctx.get("panel_verdict", {}).get("metrics", []):
            lbl = metric.get("label", "")
            metric["label"] = lbl.replace("MRR", "Receita").replace("NRR", "Retenção")

        # Map generic tier labels to RFM names in action rows
        for row in ctx.get("panel_actions", {}).get("rows", []):
            tier = row.get("tier_label", "")
            mapped = self._RFM_MAP.get(tier.upper())
            if mapped:
                row["tier_label"] = mapped

        # Replace "conta" → "cliente" in record_type (Panel 04)
        pd = ctx.get("panel_data", {})
        if pd.get("record_type"):
            pd["record_type"] = (
                pd["record_type"]
                .replace("contas ativas", "clientes ativos")
                .replace("contas", "clientes")
                .replace("conta", "cliente")
            )

        return ctx
