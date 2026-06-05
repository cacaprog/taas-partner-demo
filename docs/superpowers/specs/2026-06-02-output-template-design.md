# Output Template Design — Conectivo TaaS Catalog
**Version:** 1.0.0  
**Date:** 2026-06-02  
**Author:** Cairo Cananéa  
**Status:** Approved

---

## Purpose

This document is the design specification for all client-facing report outputs across the Conectivo TaaS catalog. It defines the structure, content rules, visual system, and ICP-specific variants that every task report must follow when rendered in the client dashboard.

**Goal:** Deliver the same report to the executive and to the operational manager — the same person, in a single view, at two reading speeds.

---

## Design Principles

1. **One structure, every task.** The client navigates between tasks in the dashboard. The layout must be identical so they always know where to look — regardless of which task they're reading.

2. **Business gap before analytical evidence.** Every Insights panel opens with what is broken or surprising in the client's current operation, before explaining why. Clients act on implications, not on methodology.

3. **Action always has an owner, a what, and a when.** A recommendation without a responsible party and a deadline is not a recommendation — it's a note.

4. **Minimize color to maximize signal.** Two accent colors only: blue for primary/urgent, amber for secondary/time-bound. Gray for everything suppressed or inactive. No red, no green as status indicators — they trigger emotional reactions that distract from the action.

5. **Metric boxes are decisions, not decorations.** Every number in Panel 01 must be one the client can act on or report upward. Maximum 4 metric boxes — if more are needed, promote the others to Panel 02.

---

## The Universal Shell

Every task report is composed of four panels in fixed order. The layout, header format, and panel sequence never change across tasks or ICPs. Only the content inside each panel is task-specific.

```
┌─────────────────────────────────────────────────────┐
│ HEADER  Client name · Task ID · ICP badge · Date    │
├─────────────────────────────────────────────────────┤
│ 01 VERDICT   Headline + 3–4 metric boxes            │
├─────────────────────────────────────────────────────┤
│ 02 INSIGHTS  Business gap ── divider ── Evidence    │
├─────────────────────────────────────────────────────┤
│ 03 ACTIONS   Tier rows: who · what · by when        │
├─────────────────────────────────────────────────────┤
│ 04 DATA      Record count · Date · Downloads        │
└─────────────────────────────────────────────────────┘
```

### Header

| Element | Rule |
|---|---|
| Client name | Legal or commercial name of the contracting company |
| Task ID + title | e.g., `AQUIS-001 · Lead Scoring` |
| ICP badge | `B2B SaaS` or `E-commerce` — pill format, color-coded |
| Model date | `Modelo atualizado YYYY-MM-DD` — always the date of the last run |

ICP badge colors: blue tint (`#eff6ff / #1d4ed8`) for B2B SaaS · green tint (`#f0fdf4 / #166534`) for E-commerce.

---

## Panel Rules

### Panel 01 — Verdict

**Purpose:** Let the client understand the business situation in under 30 seconds.

**Structure:**
- One bold headline (max 2 lines) that answers: *"what does this mean for my business right now?"*
- 3–4 metric boxes, never more

**Headline formula:** `[Quantified finding]. [Implied urgency or consequence].`

> ✓ "18 leads estão prontos para fechar. Seu time está abordando os 1.782 errados."  
> ✓ "R$ 38.400 em MRR estão em risco nos próximos 90 dias. 12 contas precisam de ação esta semana."  
> ✗ "O modelo de lead scoring foi executado com sucesso e os resultados estão disponíveis."

**Metric boxes:** Each box has a short label (≤ 4 words) and a single value. No sub-labels, no secondary values inside the box. Values that require context go in Panel 02.

---

### Panel 02 — Insights

**Purpose:** Show what the data reveals — first the business implication, then the analytical evidence that supports it.

**Structure — two blocks separated by a horizontal divider:**

**Block A — Business gap** (above the divider)
- 2 columns max
- Left: what is wrong or surprising vs. the current state / benchmark
- Right: the financial or operational impact of that gap

**Block B — Analytical evidence** (below the divider)
- Up to 3 columns
- Left: top predictors / signals (bar chart format, 3 items max)
- Center/Right: model performance + benchmarks

**Rule:** Block A text must be readable with zero knowledge of the model. Block B assumes the reader wants to understand why.

---

### Panel 03 — Actions

**Purpose:** Tell the operational layer exactly what to do, who does it, and by when.

**Structure:** Stacked action rows, one per tier or segment. Maximum 4 rows.

**Each row contains:**
- Tier/segment label + count (e.g., `HOT · 18`, `CRITICAL · 12`, `WIN-BACK · 34`)
- Action description: role + action + deadline
- Optional inline tag for urgent context (e.g., `Renovação ≤ 60 dias`)

**Color rules (consistent across all tasks):**

| Color | Meaning | When to use |
|---|---|---|
| Blue (`#1d4ed8`) left border + blue tint bg | Primary / urgent | Highest tier requiring immediate action |
| Amber (`#b45309`) left border + amber tint bg | Secondary / time-bound | 24h window, important but not critical |
| Gray left border + neutral bg | Suppressed / no action | Leads/accounts to exclude from all activity |

**Never add a fourth color.** If a task requires an additional urgency level (e.g., win-back segment), use the amber tier and distinguish via the label text.

---

### Panel 04 — Data

**Purpose:** Self-service access to the operational output.

**Structure:**
- One line of metadata: record count + type + integration target + model date
- Download/action buttons row

**Standard buttons:**

| Task type | Buttons |
|---|---|
| ML models (AQUIS-001, RETEN-001, EXPAN-001) | Score file (.csv) · Relatório (.pdf) · Integração CRM/ESP |
| Diagnostic / analysis (DIAG-001, AQUIS-002, MÍDIA-001) | Relatório (.pdf) · Planilha de dados (.xlsx) · Slides executivos |
| IA systems (IA-001, IA-002, IA-003) | Dashboard operacional · Playbook · Documentação técnica |
| Frameworks (OPS-001, DIAG-001b) | Backlog (.xlsx) · Protocolo (.pdf) · Sessão de kickoff |

The primary button (leftmost, blue fill) is always the file the operational team acts on first. Maximum 4 buttons — if a task has more deliverables, group secondary files under a "Ver todos os entregáveis" link instead of adding a fifth button.

---

## Visual System

### Color palette

| Token | Hex | Use |
|---|---|---|
| `surface` | `#ffffff` | Report background |
| `page-bg` | `#f1f3f5` | Dashboard/page background |
| `border` | `#e5e7eb` | Panel borders, metric box borders |
| `border-subtle` | `#f3f4f6` | Dividers between insight blocks |
| `text-primary` | `#111827` | Headlines, metric values, labels |
| `text-secondary` | `#374151` | Action descriptions, body text |
| `text-muted` | `#6b7280` | Insight body, metadata |
| `text-label` | `#9ca3af` | Panel labels, metric box labels |
| `accent-blue` | `#1d4ed8` | Primary metric values, hot/critical tier, primary button |
| `accent-blue-bg` | `#eff6ff` | Hot/critical action row background |
| `accent-amber` | `#b45309` | Warn metric values, secondary tier |
| `accent-amber-bg` | `#fffbeb` | Secondary action row background |
| `bar-fill` | `#1d4ed8` at 70% opacity | Feature importance / predictor bars |

### Typography

- Font: system font stack (`-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`)
- Headline (Panel 01): 17px, weight 600
- Metric value: 22px, weight 700
- Panel label: 10px, weight 700, uppercase, letter-spacing 0.1em
- Body text: 12px, weight 400, line-height 1.7
- Metric label: 10px, weight 600, uppercase, letter-spacing 0.06em

### Spacing

- Panel padding: 22px top/bottom · 28px left/right
- Metric box padding: 10px top/bottom · 16px left/right
- Metric box gap: 10px
- Action row gap: 6px between rows
- Insight divider margin: 16px top and bottom

---

## ICP Differentiation Rules

### What is identical across both ICPs

- The 4-panel shell, header format, and panel sequence
- Panel label text (`01 · Verdict`, `02 · Insights`, etc.)
- Action tier colors (blue / amber / gray)
- Button row format in Panel 04
- LGPD compliance note (always present in Panel 04 metadata)
- Model date format
- Insight layout (business gap first, divider, then evidence)

### B2B SaaS — specific rules

| Element | Rule |
|---|---|
| Unit of analysis | Always **conta** (account), never "cliente" or "usuário" |
| Primary financial metric | **MRR** — all monetary values expressed as monthly recurring |
| Expansion metrics | NRR and GRR always present in EXPAN-001 and RETEN-001 reports |
| Renewal urgency | Panel 03 action rows must include an inline `Renovação ≤ X dias` tag when `days_until_renewal` is critical |
| Segment labels | SMB · Mid-Market · Enterprise — always spelled out, never abbreviated |
| Automation rule | Mid-Market and Enterprise accounts: Panel 03 must note "contato humano apenas — sem automação" |
| Integration targets | HubSpot or Salesforce (specified per client) |

### E-commerce — specific rules

| Element | Rule |
|---|---|
| Unit of analysis | Always **cliente** (customer_id), never "conta" |
| Primary financial metric | **LTV** or **receita** — never MRR |
| RFM context | Segment names always spelled out: Champions · Loyal Customers · At Risk · Hibernating · Lost |
| Purchase cycle note | Panel 02 Block B must note vertical calibration when relevant (e.g., "ciclo calibrado para beleza: 30–45 dias") |
| Club/subscription flag | `is_subscriber` flag called out explicitly in Panel 03 when relevant |
| Integration targets | Klaviyo or RD Station + VTEX/Shopify (specified per client) |

---

## Task Content Maps

For each task, the following table defines exactly what goes in each panel.

### DIAG-001 — Data Readiness Audit

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: readiness status + recommended first task. Metrics: Data health score (0–10) · Tasks viable · Estimated remediation time · Number of critical gaps |
| **02 Insights** | Block A: Most critical gap and its business consequence (which task it blocks). Block B: Scorecard breakdown across 5 dimensions (Completude, Consistência, Temporalidade, Granularidade, LGPD) |
| **03 Actions** | Rows by priority: immediate gaps (blocks next task) · medium-term remediation · no action needed |
| **04 Data** | Data Inventory Report (.pdf) · Quality Scorecard (.xlsx) · Viability Assessment (.pdf) · Remediation Roadmap (.pdf) |

### DIAG-001b — Diagnóstico de Funil

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: which funnel stage is leaking + revenue impact. Metrics: Biggest gap stage · Revenue impact (MRR/receita) · Conversion rate at gap vs. benchmark · Hypotheses count |
| **02 Insights** | Block A: The funnel leak — stage, current rate vs. benchmark, delta in pp. Block B: Financial impact table per stage + top 3 hypotheses for the main gap |
| **03 Actions** | Rows: primary gap intervention (recommend next task) · secondary gaps · monitoring |
| **04 Data** | Funnel map (.pdf) · Gap analysis (.xlsx) · Slide deck (5 slides) |

### AQUIS-001 — Lead Scoring

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: hot lead count + current team mismatch. Metrics: Hot leads · MRR potential · Recommended SLA · Suppression % |
| **02 Insights** | Block A: Gap between current MQL criteria and what the data reveals (% of hot leads not in current MQL). Block B: Top 3 conversion predictors (bar chart) + model performance (AUC-ROC, Precision@20%, calibration) |
| **03 Actions** | Rows: HOT (immediate AE contact) · WARM (SDR + nurture) · NURTURE (automated sequence) · SUPPRESS (remove from all activity) |
| **04 Data** | Score file (.csv) · Feature analysis report (.pdf) · CRM integration guide |

### AQUIS-002 — Cohort Analysis por Canal

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: best channel by LTV + budget misallocation signal. Metrics: Top channel (by LTV/NRR) · LTV gap best vs. worst channel · Budget in underperforming channels · Payback period best channel |
| **02 Insights** | Block A: Gap between current budget allocation (by CPL/ROAS) and what LTV data shows. Block B: LTV and NRR/retention curves per channel + payback comparison table |
| **03 Actions** | Rows: scale (best channel) · maintain (mid channels) · reduce/review (bottom channel) · flag (if NRR < 100% across all — prioritize RETEN-001) |
| **04 Data** | Cohort curves (.pdf + .xlsx) · LTV/NRR table (.xlsx) · Budget decision matrix (.pdf) |

### RETEN-001 — Churn Prediction + Win-Back

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: MRR at risk + accounts needing action this week. Metrics: MRR at risk · Critical accounts · Win-back potential (MRR) · Current GRR |
| **02 Insights** | Block A: Gap vs. GRR benchmark + % of churns discovered reactively (after client signaled exit). Block B: Top 3 churn signals (bar chart) + model performance (AUC-ROC, Precision high-MRR, Recall renewal < 60d) |
| **03 Actions** | Rows: CRITICAL (QBR urgente, ≤ 4h — with renewal tag if applicable) · HIGH (CRM task, 24h) · WIN-BACK (by segment, this week) · SUPRIMIR (no action) |
| **04 Data** | Score file (.csv) · Operational dashboard (link) · Win-back segmentation (.csv) · Report (.pdf) |

### EXPAN-001 — LTV e Segmentação de Clientes

**B2B SaaS variant**

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: uncaptured expansion MRR in current base. Metrics: Expansion MRR potential · At-risk revenue (At Risk segment) · NRR current · Champion accounts count |
| **02 Insights** | Block A: Revenue concentration gap (how much MRR is in top 20% of accounts) + upsell opportunity not yet activated. Block B: Segment distribution + NRR/GRR decomposed by segment |
| **03 Actions** | Rows by segment: Champions (referral/case study program) · Growth Accounts (proactive upsell call) · At Risk — High Value (urgent QBR) · Expansion Opportunity (expansion call) |
| **04 Data** | Score file (.csv) · Segment map (.pdf) · High-LTV account profile (.pdf) · Report (.pdf) |

**E-commerce variant**

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: revenue concentration in top segment + migration opportunity. Metrics: Champions revenue share · At Risk revenue · Potential Loyalists count · LTV:CAC ratio top segment |
| **02 Insights** | Block A: Revenue concentration (top 20% of clients = X% of revenue) + At Risk revenue gap. Block B: RFM segment distribution + top-LTV client profile (channel, category, frequency) |
| **03 Actions** | Rows: Champions (ambassador program) · Loyal (loyalty club / upsell) · Potential Loyalists (activation sequence) · At Risk (urgent reengagement) · Hibernating/Lost (no action) |
| **04 Data** | Score file (.csv) · Segment map (.pdf) · High-LTV profile (.pdf) · Report (.pdf) |

### EXPAN-002 — Demand Sensing e Análise de Mercado

*ICP variants: B2B SaaS uses NRR/segment language; E-commerce uses LTV/category/marketplace language. Apply ICP Differentiation Rules (§ above) to all metric labels and action row text.*

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: Go / No-Go recommendation + key condition. Metrics: Demand trend (growing/stable/declining) · Market gap identified · Top competitor threat level · Scenarios available |
| **02 Insights** | Block A: Core question answered — is demand growing or is the company losing share? Block B: Search volume curves + competitive visibility map + addressable potential (3 scenarios) |
| **03 Actions** | Rows: Go (with conditions to monitor) · No-Go (with kill criteria) · Watch signals (metrics to track in next 90 days) |
| **04 Data** | Demand map (.pdf) · Competitive analysis (.xlsx) · Potential estimate (.xlsx) · Executive recommendation (1-pager) |

### MÍDIA-001 — Atribuição de Mídia

*ICP variants: B2B SaaS expresses ROAS in MRR (new contracts); E-commerce expresses ROAS in LTV (12/24m). B2B SaaS includes branded search inflation diagnosis; E-commerce focuses on UTM coverage and first-purchase vs. recompra attribution.*

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: % of budget misallocated + real top-ROAS channel. Metrics: Budget misallocated % · Real ROAS best channel (in MRR/LTV) · Branded search inflation factor · Reallocation scenarios |
| **02 Insights** | Block A: Branded search inflation diagnosis — how much credit Google Search is taking for conversions initiated elsewhere. Block B: Attribution comparison table (last-click vs. adjusted) per channel + journey map |
| **03 Actions** | Rows: reallocate to (best channel) · maintain · reduce (inflated channel) · next step (OPS-001 to test reallocation with rigor) |
| **04 Data** | Journey map (.pdf) · Attribution comparison (.xlsx) · Reallocation simulator (.xlsx) · Executive deck (5 slides) |

### OPS-001 — Test & Learn Framework

*ICP variants: B2B SaaS measures uplift in MRR/NRR/churn; E-commerce measures uplift in LTV/taxa de recompra/receita por e-mail. Apply ICP Differentiation Rules (§ above) to all metric labels.*

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: top experiment + estimated uplift. Metrics: Experiments prioritized · Top uplift estimate · Weeks to first conclusive result · Team capacity (hrs/week) |
| **02 Insights** | Block A: Gap between how the team currently decides vs. what statistically valid tests would reveal. Block B: Backlog table — top 5 experiments with impact, ease, velocity, and sample size |
| **03 Actions** | Rows: start now (top 3 experiments, with hypothesis + metric + sample) · queue (next 3) · deprioritize |
| **04 Data** | Experiment backlog (.xlsx) · Execution protocol (.pdf) · Statistical interpretation guide (.pdf) |

### CONT-001 — Atribuição de Conteúdo *(E-commerce only)*

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: content driving repeat purchase vs. content driving only traffic. Metrics: Content pieces driving recompra · SEO gap (terms without visibility) · LTV influence rate of top content · Recommended topics count |
| **02 Insights** | Block A: Gap — which content is generating traffic but not conversion or retention. Block B: Influence map (first purchase vs. recompra distinction) + SEO gap by intent type |
| **03 Actions** | Rows: produce (highest-LTV topics) · optimize (existing high-traffic, low-conversion) · deprioritize (traffic without conversion signal) |
| **04 Data** | Influence map (.pdf + .xlsx) · SEO gap analysis (.xlsx) · Content recommendations (.pdf) |

### IA-001 — Agente de Monitoramento de Churn

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: system status + this week's interventions. Metrics: Interventions created this week · MRR protected (estimated) · CS response rate · System uptime |
| **02 Insights** | Block A: Interventions vs. CS response — are tasks being acted on? Block B: Breakdown by tier and segment + accounts rescued this cycle |
| **03 Actions** | Rows: overdue tasks (not acted on by CS within SLA) · new critical accounts this week · adjustment needed (if response rate < threshold) |
| **04 Data** | Operational dashboard (link) · Intervention log (.csv) · Playbook (.pdf) · Technical docs |

### IA-002 — Assistente de Análise Conversacional

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: assistant coverage + most-asked questions. Metrics: Questions answered this month · Coverage rate · Questions without answer (backlog) · Active users |
| **02 Insights** | Block A: Top unanswered questions — what the team wants to know but can't yet access. Block B: Usage breakdown by user role + most-queried data products |
| **03 Actions** | Rows: expand coverage (top unanswered categories) · retrain (incorrect responses logged) · new data product to connect |
| **04 Data** | Usage dashboard (link) · Coverage catalog (.pdf) · Technical docs |

### IA-003 — Sistema de Qualificação Inteligente de Leads

| Panel | Content |
|---|---|
| **01 Verdict** | Headline: leads qualified this week + pipeline generated. Metrics: Leads qualified · Hot leads escalated · Estimated MRR in pipeline · Avg. time to first human contact |
| **02 Insights** | Block A: Bot qualification rate vs. SDR qualification rate — quality comparison downstream. Block B: Distribution by segment (SMB / Mid-Market / Enterprise) + top barriers identified (E-commerce variant) |
| **03 Actions** | Rows: immediate follow-up (hot leads not yet contacted) · adjust threshold (if Enterprise escalation rate > 30%) · update script (if barrier pattern changed) |
| **04 Data** | Operational dashboard (link) · Playbook (.pdf) · Technical docs |

---

## Common vs. Distinguishing Patterns

### Common across all 12 tasks

- 4-panel shell in fixed order
- Header with client name, task ID, ICP badge, and model date
- Panel 02 always opens with business gap before analytical evidence
- Action rows always specify role + action + deadline
- Panel 04 always shows record count + model date + primary download
- LGPD compliance note in Panel 04 metadata
- Two accent colors only: blue (primary/urgent) + amber (secondary)

### Distinguishing: B2B SaaS

- Unit: **conta** (account-level analysis throughout)
- Financial anchor: **MRR** — every monetary figure expressed as monthly recurring
- Renewal urgency tag in Panel 03 when `days_until_renewal` is present
- NRR and GRR always present as reference metrics in RETEN-001 and EXPAN-001
- Automation restriction note for Mid-Market and Enterprise accounts in Panel 03
- Segment labels: SMB · Mid-Market · Enterprise

### Distinguishing: E-commerce

- Unit: **cliente** (customer-level analysis throughout)
- Financial anchor: **LTV** or **receita** — no MRR language
- RFM segment names always spelled out (Champions, At Risk, etc.)
- Purchase cycle calibration note in Panel 02 when vertical is relevant
- Club/subscription status (`is_subscriber`) called out in Panel 03 when relevant
- Segment labels: RFM-based (Champions · Loyal · Potential Loyalists · At Risk · Hibernating · Lost)

---

## Changelog

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-06-02 | Initial spec — Universal Shell design, 4-panel rules, task content maps for all 12 tasks, ICP differentiation rules |
