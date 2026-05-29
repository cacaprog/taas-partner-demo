"""DIAG-001 pipeline — Data Readiness Report generation."""

import json
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd

from shared.validators.gate1 import run_gate1

_VERTICAL_FILES = {
    "ecommerce-pet":  {"orders": "orders.csv", "esp": "esp_events.csv"},
    "ecommerce-moda": {"orders": "orders.csv", "esp": "esp_events.csv"},
    "b2b-saas":       {"accounts": "accounts.csv", "usage": "product_usage.csv", "leads": "leads.csv"},
}

_VERTICAL_DATE_COL = {
    "ecommerce-pet":  "order_date",
    "ecommerce-moda": "order_date",
    "b2b-saas":       "contract_start",
}


def run(case_id: str, vertical: str) -> None:
    case_root = Path(f"cases/{case_id}")
    raw_dir = case_root / "data" / "raw"
    interim_dir = case_root / "data" / "interim"
    outputs_dir = case_root / "outputs"
    qa_dir = case_root / "qa"

    for d in [interim_dir, outputs_dir, qa_dir]:
        d.mkdir(parents=True, exist_ok=True)

    print(f"[{case_id}] Running Gate 1...")
    gate1_report = run_gate1(case_id, str(raw_dir))
    if gate1_report["status"] == "BLOCKED":
        print(f"[{case_id}] Gate 1 BLOCKED — pipeline halted.")
        print(f"  Blocking issues: {gate1_report['blocking_issues']}")
        raise SystemExit(2)
    print(f"[{case_id}] Gate 1: {gate1_report['status']}")

    print(f"[{case_id}] Standardizing columns...")
    df_orders = _load_primary_table(case_id, vertical, raw_dir)
    orders_std = _standardize(df_orders, vertical)
    std_path = interim_dir / "orders_std.parquet"
    orders_std.to_parquet(std_path, index=False)
    print(f"[{case_id}] Saved {len(orders_std)} rows to {std_path.relative_to('.')}")

    print(f"[{case_id}] Computing quality metrics...")
    quality_report = _compute_quality_metrics(orders_std, vertical, gate1_report)
    with open(qa_dir / "quality_report.json", "w") as f:
        json.dump(quality_report, f, indent=2, ensure_ascii=False)

    print(f"[{case_id}] Generating Data Readiness Report...")
    report_md = _render_diag_report(case_id, vertical, quality_report, gate1_report)
    report_path = outputs_dir / "DIAG-001-report.md"
    report_path.write_text(report_md, encoding="utf-8")

    pdf_path = outputs_dir / "DIAG-001-report.pdf"
    _compile_pdf(report_path, pdf_path)

    scorecard = {
        "case_id": case_id,
        "task_id": "DIAG-001",
        "generated_at": datetime.now().isoformat(),
        "gate1_status": gate1_report["status"],
        "quality_metrics": quality_report,
        "decision": gate1_report["decision"],
    }
    with open(outputs_dir / "scorecard.json", "w") as f:
        json.dump(scorecard, f, indent=2, ensure_ascii=False)

    print(f"[{case_id}] DIAG-001 complete. Outputs:")
    print(f"  {report_path.relative_to('.')}")
    print(f"  {pdf_path.relative_to('.')}")
    print(f"  {(outputs_dir / 'scorecard.json').relative_to('.')}")


def _load_primary_table(case_id: str, vertical: str, raw_dir: Path) -> pd.DataFrame:
    if vertical in ("ecommerce-pet", "ecommerce-moda"):
        path = raw_dir / "orders.csv"
        return pd.read_csv(path, parse_dates=["order_date"])
    else:
        path = raw_dir / "accounts.csv"
        return pd.read_csv(path)


def _standardize(df: pd.DataFrame, vertical: str) -> pd.DataFrame:
    df = df.copy()
    if "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    if "gmv" in df.columns:
        df = df[df["gmv"] >= 0].copy()
    if "order_id" in df.columns:
        df = df.drop_duplicates(subset=["order_id"]).copy()
    return df


def _compute_quality_metrics(df: pd.DataFrame, vertical: str, gate1: dict) -> dict:
    metrics: dict = {"vertical": vertical, "computed_at": datetime.now().isoformat()}
    if "customer_id" in df.columns:
        metrics["customer_id_fill_rate"] = round(float(df["customer_id"].notna().mean()), 3)
    if "channel_source" in df.columns:
        metrics["channel_source_fill_rate"] = round(float(df["channel_source"].notna().mean()), 3)
    if "order_date" in df.columns:
        months = (df["order_date"].max() - df["order_date"].min()).days / 30.0
        metrics["history_months"] = round(float(months), 1)
    if "gmv" in df.columns:
        metrics["gmv_positive_rate"] = round(float((df["gmv"] > 0).mean()), 3)
        metrics["avg_order_value"] = round(float(df["gmv"].mean()), 2)
    metrics["total_rows"] = len(df)
    metrics["gate1_status"] = gate1["status"]
    return metrics


def _render_diag_report(case_id: str, vertical: str, quality: dict, gate1: dict) -> str:
    decision = gate1["decision"].replace("_", " ")
    warnings_text = "\n".join(f"- {w}" for w in gate1.get("warnings", [])) or "- None"
    metrics_rows = "\n".join(
        f"| {k} | {v} |"
        for k, v in quality.items()
        if k not in ("vertical", "computed_at", "gate1_status")
    )
    return f"""# Data Readiness Report — {case_id}

**Gerado em:** {datetime.now().strftime('%Y-%m-%d')}
**Preparado por:** Cairo Cananéa
**Vertical:** {vertical}

---

## 1. Data Stack Avaliado

Dados recebidos em `cases/{case_id}/data/raw/` foram validados contra os
schemas declarados no Input Contract.

---

## 2. Qualidade por Fonte

| Métrica | Valor |
|---------|-------|
{metrics_rows}

---

## 3. Problemas Encontrados

{warnings_text}

---

## 4. Recomendações

{"Prosseguir com as tasks principais." if gate1["status"] != "BLOCKED" else "Solicitar correção dos dados antes de iniciar as tasks."}

---

## 5. Decisão de Viabilidade

**{decision}**

Gate 1 status: `{gate1["status"]}`
"""


def _compile_pdf(md_path: Path, pdf_path: Path) -> None:
    import shutil
    if not shutil.which("pandoc"):
        print(f"  [WARN] pandoc not found — skipping PDF generation. Markdown report available at {md_path}")
        return
    result = subprocess.run(
        ["pandoc", str(md_path), "-o", str(pdf_path), "--pdf-engine=xelatex"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"  [WARN] pandoc PDF compilation failed: {result.stderr[:200]}")
