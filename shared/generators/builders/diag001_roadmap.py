"""Entregável 4 — Gap Analysis & Remediation Roadmap builder (PDF + PPTX)."""

from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .diag001_models import DataGap, EngagementConfig, RoadmapResult, ViabilityEntry, ViabilityResult
from .diag001_pdf_utils import compile_pdf
from .diag001_vertical_config import VerticalConfig

_TEMPLATES_DIR = Path(__file__).parents[2] / "templates" / "diag001"


_GAP_PLAYBOOK: dict[str, dict[str, str]] = {
    "historico_contratos": {
        "root_cause": (
            "Contratos sem data de início preenchida no CRM, ou o CRM foi adotado "
            "há menos de 12 meses — histórico insuficiente para ciclos completos de renovação"
        ),
        "internal": (
            "Exportar histórico de cobranças do sistema financeiro (Stripe/RecorrePay) e "
            "importar retroativamente no CRM com contract_start e mrr por conta"
        ),
        "external": (
            "Conectivo estrutura pipeline de importação retroativa do financeiro para o CRM "
            "em 2–3 dias úteis"
        ),
    },
    "historico_contas": {
        "root_cause": (
            "A unidade conta (empresa) não está separada de contato no CRM, ou o histórico "
            "de upgrades/downgrades não foi registrado — impossível calcular LTV por conta"
        ),
        "internal": (
            "Criar objeto Account no CRM e migrar contatos para a hierarquia Conta > Contato; "
            "registrar MRR e plano por conta com histórico retroativo"
        ),
        "external": (
            "Conectivo provê mapeamento de campos e script de migração CRM em 3–5 dias úteis"
        ),
    },
    "dados_produto": {
        "root_cause": (
            "Dados de uso do produto (login, feature usage, eventos) não estão integrados "
            "com o CRM — maior fonte de sinal preditivo para churn em SaaS está isolada"
        ),
        "internal": (
            "Configurar webhook ou export diário do Mixpanel/Amplitude/Intercom com "
            "account_id como chave de junção; importar para o data warehouse do cliente"
        ),
        "external": (
            "Conectivo configura pipeline de integração produto→CRM com account_id "
            "em 5–7 dias úteis"
        ),
    },
    "mrr_dessincronizado": {
        "root_cause": (
            "Processo de atualização de contrato não sincronizado entre CRM e sistema "
            "financeiro — upgrades e cancelamentos registrados em apenas um dos sistemas"
        ),
        "internal": (
            "Mapear divergências campo a campo; configurar webhook de cobrança no "
            "Stripe/RecorrePay para atualizar MRR no CRM automaticamente"
        ),
        "external": (
            "Conectivo audita divergências e configura sync automático CRM↔financeiro "
            "em 3–5 dias úteis"
        ),
    },
    "default": {
        "root_cause": (
            "Pré-condição de dados não atendida para esta task — "
            "ver seção de Sinais de Risco do ICP no relatório de diagnóstico"
        ),
        "internal": (
            "Equipe técnica interna implementa a remediação; "
            "Conectivo disponibiliza checklist detalhado sob demanda"
        ),
        "external": (
            "Conectivo provê suporte de implementação técnica para esta remediação"
        ),
    },
}


def _match_playbook(precondition: str) -> dict[str, str]:
    p = precondition.lower()
    if "contrato" in p and ("12" in p or "hist" in p):
        return _GAP_PLAYBOOK["historico_contratos"]
    if ("conta" in p or "ltv" in p) and ("12" in p or "hist" in p):
        return _GAP_PLAYBOOK["historico_contas"]
    if "produto" in p or "usage" in p or "mixpanel" in p or "amplitude" in p:
        return _GAP_PLAYBOOK["dados_produto"]
    if "mrr" in p and ("sincron" in p or "financeiro" in p or "diferente" in p):
        return _GAP_PLAYBOOK["mrr_dessincronizado"]
    return _GAP_PLAYBOOK["default"]


def _topological_sort(gaps: list[DataGap]) -> list[DataGap]:
    """Assign roadmap_day values respecting upstream_deps order.

    Raises ValueError on circular dependencies.
    """
    gap_map = {g.gap_id: g for g in gaps}
    visited: set[str] = set()
    in_progress: set[str] = set()
    ordered: list[DataGap] = []

    def visit(gap_id: str) -> None:
        if gap_id in visited:
            return
        if gap_id in in_progress:
            raise ValueError(f"Circular dependency detected involving gap '{gap_id}'")
        in_progress.add(gap_id)
        gap = gap_map.get(gap_id)
        if gap:
            for dep in gap.upstream_deps:
                visit(dep)
        in_progress.discard(gap_id)
        visited.add(gap_id)
        if gap:
            ordered.append(gap)

    for g in gaps:
        visit(g.gap_id)

    day = 1
    dep_end_day: dict[str, int] = {}
    for g in ordered:
        if g.upstream_deps:
            start = max(dep_end_day.get(dep, 0) for dep in g.upstream_deps) + 1
        else:
            start = day
        g.roadmap_day = start
        effort_weeks = 2
        dep_end_day[g.gap_id] = start + effort_weeks * 7

    return ordered


def _gaps_from_viability(viability_result: ViabilityResult) -> list[DataGap]:
    """Derive DataGap objects from unmet preconditions in the viability result."""
    gaps: list[DataGap] = []
    rank = 1
    for task in viability_result.tasks:
        if task.status == "green":
            continue
        for precondition in task.unmet_preconditions:
            gap_id = f"GAP-{rank:03d}"
            playbook = _match_playbook(precondition)
            gaps.append(DataGap(
                gap_id=gap_id,
                priority_rank=rank,
                root_cause=playbook["root_cause"],
                internal_option=playbook["internal"],
                external_option=playbook["external"],
                effort_estimate=task.remediation_effort,
                upstream_deps=[],
                downstream_tasks=[task.task_id],
            ))
            rank += 1
    return gaps


def build_pdf(
    case_id: str,
    config: VerticalConfig,
    engagement: EngagementConfig,
    viability_result: ViabilityResult,
) -> RoadmapResult:
    """Build Entregável 4 PDF — Gap Analysis & Remediation Roadmap."""
    gaps = _gaps_from_viability(viability_result)
    gaps = _topological_sort(gaps)

    green_tasks = [t for t in viability_result.tasks if t.status == "green"]
    yellow_tasks = [t for t in viability_result.tasks if t.status == "yellow"]
    recommended = (green_tasks + yellow_tasks)[0] if (green_tasks or yellow_tasks) else None

    from .diag001_scorecard_pdf import _composite
    engagement_composite = 0.0

    result = RoadmapResult(
        case_id=case_id,
        gaps=gaps,
        recommended_next_task=recommended,
        engagement_composite=engagement_composite,
        overall_viability="green" if green_tasks else ("yellow" if yellow_tasks else "red"),
        client_label=engagement.client_label,
        declared_objective=engagement.declared_objective,
    )

    out_dir = Path(f"cases/{case_id}/outputs/diag001")
    out_dir.mkdir(parents=True, exist_ok=True)

    roadmap_data = {
        "case_id": case_id,
        "generated_at": result.generated_at,
        "gaps": [
            {
                "gap_id": g.gap_id,
                "priority_rank": g.priority_rank,
                "root_cause": g.root_cause,
                "internal_option": g.internal_option,
                "external_option": g.external_option,
                "effort_estimate": g.effort_estimate,
                "upstream_deps": g.upstream_deps,
                "downstream_tasks": g.downstream_tasks,
                "roadmap_day": g.roadmap_day,
            }
            for g in gaps
        ],
        "recommended_next_task": recommended.task_id if recommended else None,
    }
    with open(out_dir / "roadmap.json", "w", encoding="utf-8") as f:
        json.dump(roadmap_data, f, indent=2, ensure_ascii=False)

    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("04_roadmap.md.j2")
    rendered = template.render(engagement=engagement, roadmap=result)

    md_path = out_dir / "04_roadmap.md"
    md_path.write_text(rendered, encoding="utf-8")
    pdf_path = out_dir / "04_roadmap.pdf"
    compile_pdf(md_path, pdf_path)

    return result


def build_pptx(roadmap_result: RoadmapResult, output_path: Path) -> Path:
    """Build Entregável 4 PPTX — 5-slide remediation roadmap deck."""
    from pptx import Presentation
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    def _add_slide(title_text: str) -> object:
        slide = prs.slides.add_slide(blank_layout)
        txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(12), Inches(0.8))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = title_text
        p.runs[0].font.size = Pt(24)
        p.runs[0].font.bold = True
        return slide

    def _add_body(slide: object, text: str, top: float = 1.2) -> None:
        txBox = slide.shapes.add_textbox(Inches(0.5), Inches(top), Inches(12), Inches(5.5))
        tf = txBox.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = text
        tf.paragraphs[0].runs[0].font.size = Pt(12)

    # Slide 1 — Executive Summary
    s1 = _add_slide("Resumo Executivo — DIAG-001")
    summary = (
        f"Cliente: {roadmap_result.client_label}\n"
        f"Objetivo: {roadmap_result.declared_objective}\n"
        f"Viabilidade geral: {'🟢 Viável' if roadmap_result.overall_viability == 'green' else ('🟡 Condicional' if roadmap_result.overall_viability == 'yellow' else '🔴 Remediação necessária')}\n"
        f"Gaps identificados: {len(roadmap_result.gaps)}\n"
        f"Próxima task recomendada: {roadmap_result.recommended_next_task.task_id + ' — ' + roadmap_result.recommended_next_task.task_name if roadmap_result.recommended_next_task else 'Consultoria de Estruturação de Dados'}"
    )
    _add_body(s1, summary)

    # Slide 2 — Gap List
    s2 = _add_slide("Lista de Gaps Identificados")
    if roadmap_result.gaps:
        gap_lines = "\n".join(
            f"[{g.gap_id}] P{g.priority_rank} — {g.root_cause} ({g.effort_estimate})"
            for g in roadmap_result.gaps
        )
    else:
        gap_lines = "Nenhum gap crítico identificado. Tasks analíticas podem ser iniciadas."
    _add_body(s2, gap_lines)

    # Slide 3 — Remediation Options
    s3 = _add_slide("Opções de Remediação por Gap")
    if roadmap_result.gaps:
        rem_lines = "\n".join(
            f"[{g.gap_id}]\n  Interna: {g.internal_option}\n  Conectivo: {g.external_option}"
            for g in roadmap_result.gaps
        )
    else:
        rem_lines = "Sem remediações necessárias."
    _add_body(s3, rem_lines)

    # Slide 4 — 90-Day Roadmap Timeline
    s4 = _add_slide("Roadmap de 90 Dias")
    if roadmap_result.gaps:
        timeline_lines = "\n".join(
            f"Dia {g.roadmap_day:>2} │ {g.gap_id} — {g.root_cause[:50]}"
            for g in sorted(roadmap_result.gaps, key=lambda x: x.roadmap_day)
        )
    else:
        timeline_lines = "Nenhum gap — tasks podem iniciar imediatamente."
    _add_body(s4, timeline_lines)

    # Slide 5 — Recommended Next Task
    s5 = _add_slide("Próxima Task Recomendada")
    if roadmap_result.recommended_next_task:
        t = roadmap_result.recommended_next_task
        next_task_text = (
            f"Task: {t.task_id} — {t.task_name}\n"
            f"Viabilidade: {'🟢 Viável' if t.status == 'green' else '🟡 Condicional'}\n"
            f"Pré-condições restantes: {'; '.join(t.unmet_preconditions) if t.unmet_preconditions else 'Nenhuma'}\n"
            f"Esforço de início: {t.remediation_effort}"
        )
    else:
        next_task_text = (
            "Consultoria de Estruturação de Dados\n"
            "Todas as tasks analíticas estão inviáveis no momento.\n"
            "Recomendamos iniciar com uma consultoria de estruturação de dados."
        )
    _add_body(s5, next_task_text)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return output_path
