from __future__ import annotations
from datetime import date, datetime
from ..models import DataFreshnessMetadata


def build_freshness(meta: DataFreshnessMetadata, today: date | None = None) -> dict:
    """Compute freshness status from DataFreshnessMetadata and return a display dict."""
    if today is None:
        today = date.today()

    # Parse last_run — accept ISO date or datetime strings
    last_run_raw = meta.get("last_run", "")
    last_run_date: date | None = None
    if last_run_raw:
        try:
            # Handle both "2026-05-01" and "2026-05-01T12:00:00" formats
            last_run_date = datetime.fromisoformat(last_run_raw).date()
        except (ValueError, TypeError):
            last_run_date = None

    if last_run_date is None:
        status = "processing"
    else:
        days_ago = (today - last_run_date).days
        if days_ago < 7:
            status = "updated"
        elif days_ago <= 14:
            status = "attention"
        else:
            status = "stale"

    _labels = {
        "updated": "Atualizado",
        "attention": "Atenção",
        "stale": "Desatualizado",
        "processing": "Processando",
    }

    _colors = {
        "updated": "--success",
        "attention": "--warning",
        "stale": "--danger",
        "processing": "--info",
    }

    # Build tooltip lines
    tooltip_lines: list[str] = []
    if last_run_date is not None:
        days_ago = (today - last_run_date).days
        tooltip_lines.append(f"Última atualização: {last_run_date.strftime('%d/%m/%Y')} ({days_ago}d atrás)")
    else:
        tooltip_lines.append("Última atualização: desconhecida")

    next_run_raw = meta.get("next_scheduled_run", "")
    if next_run_raw:
        try:
            next_run_date = datetime.fromisoformat(next_run_raw).date()
            tooltip_lines.append(f"Próxima atualização: {next_run_date.strftime('%d/%m/%Y')}")
        except (ValueError, TypeError):
            pass

    score_coverage = meta.get("score_coverage", None)
    if score_coverage is not None:
        tooltip_lines.append(f"Cobertura do score: {score_coverage * 100:.0f}%")

    records_scored = meta.get("records_scored", None)
    if records_scored is not None and records_scored > 0:
        tooltip_lines.append(f"Registros processados: {records_scored:,}".replace(",", "."))

    warnings = meta.get("warnings", [])
    for w in warnings:
        tooltip_lines.append(f"Aviso: {w}")

    return {
        "metadata": meta,
        "status": status,
        "status_label": _labels[status],
        "status_color_var": _colors[status],
        "tooltip_lines": tooltip_lines,
    }
