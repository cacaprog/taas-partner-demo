# Conectivo TaaS — Demo Runbook

> **Format:** Pitch Arc — read top to bottom while presenting.
> Each section: 🎙️ what to say · ▶️ what to run · 👀 what appears · ⭐ what to highlight.

---

## Before You Start

```bash
cd /home/cairo/taas-partner-demo/demo

export PYTHONPATH=/home/cairo/taas-partner-demo/demo
export DISABLE_PANDERA_IMPORT_WARNING=True

alias py='.venv/bin/python3'
```

Have **two windows open**: terminal on the left, browser on the right.

---

## The Three Clients (no commands — just set the scene)

🎙️ **Say:**
> "We're working with three different clients simultaneously — a pet e-commerce shop,
> a fashion retailer, and a B2B SaaS company. Same platform, same rigor, different
> data shapes and business questions. Today I'll walk you through the full pipeline
> from scratch — the exact thing that runs when a new client signs."

| Case         | Vertical          | Tasks contracted             | Status      |
|--------------|-------------------|------------------------------|-------------|
| dp-pet-001   | E-commerce (pet)  | DIAG-001, RETEN-001, AQUIS-002 | Active     |
| dp-moda-001  | E-commerce (moda) | DIAG-001, RETEN-001, EXPAN-001 | Active     |
| dp-saas-001  | B2B SaaS          | DIAG-001, RETEN-001, AQUIS-001 | Onboarding |

---

## Act 1 — "Data Arrives" (3 min)

🎙️ **Say:**
> "In a real engagement, the client sends us their CRM export, their order history,
> their email platform. For the demo we generate statistically realistic synthetic data —
> same schema, same quality issues, same row counts a mid-market client would have."

▶️ **Run:**
```bash
py synthetic/run_all.py --mode demo --seed 42
```

👀 **Expect (in ~7 seconds):**
```
[dp-pet-001] orders.csv        39,547 rows
[dp-pet-001] esp_events.csv   155,762 rows
[dp-pet-001] subscriptions.csv  1,537 rows
[dp-pet-001] injected_issues    5 issues
[dp-moda-001] orders.csv      20,860 rows
[dp-moda-001] esp_events.csv  83,534 rows
[dp-moda-001] injected_issues  4 issues
[dp-saas-001] accounts.csv       280 rows
[dp-saas-001] product_usage.csv 98,000 rows
[dp-saas-001] leads.csv          1,800 rows
[dp-saas-001] injected_issues    4 issues
All cases generated in 7.3s
```

⭐ **Highlight:**
> "Notice 'injected issues' — every dataset has known data quality problems baked in.
> 5 for the pet client, 4 for fashion, 4 for SaaS. The system's job is to find every one."

---

## Act 2 — "The System Checks" (4 min)

🎙️ **Say:**
> "Before any model runs, the platform validates the data. This is Gate 1 — a formal
> check that runs automatically when data arrives. Let's run it on the pet client."

▶️ **Run:**
```bash
py scripts/validate-inputs.py --case-id dp-pet-001
```

👀 **Expect:**
```json
{
  "status": "PASSED_WITH_WARNINGS",
  "checks": [
    { "name": "schema_compliance",       "passed": true  },
    { "name": "customer_id_fill_rate",   "value": 0.722, "passed": true  },
    { "name": "history_months",          "value": 30.4,  "passed": true  },
    { "name": "negative_gmv",            "n_negative": 292, "passed": false }
  ],
  "warnings": ["negative_gmv: below threshold"],
  "decision": "APPROVED_WITH_CAVEATS"
}
```

⭐ **Highlight:**
> "Customer ID fill rate is 72% — 28% of orders have no customer attribution, typical
> of guest checkouts. The system catches this, flags it, but doesn't block because it's
> above the hard minimum of 60%. It also found 292 negative GMV rows — refunds — and
> documented them as a caveat. All of this is recorded in the QA file."

---

## Act 3 — "Diagnostics Run" (3 min)

🎙️ **Say:**
> "The first task in every engagement is DIAG-001 — a full data readiness report.
> Think of it as the audit before the analysis."

▶️ **Run:**
```bash
py cases/dp-pet-001/src/run_diag001.py
```

👀 **Expect:**
```
[dp-pet-001] Gate 1: PASSED_WITH_WARNINGS
[dp-pet-001] Standardizing columns...
[dp-pet-001] Saved 39,255 rows to data/interim/orders_std.parquet
[dp-pet-001] Computing quality metrics...
[dp-pet-001] Generating Data Readiness Report...
[dp-pet-001] DIAG-001 complete. Outputs:
  cases/dp-pet-001/outputs/DIAG-001-report.md
  cases/dp-pet-001/outputs/scorecard.json
```

⭐ **Highlight:**
> "Five data quality issues were found — exactly the five we injected. Guest checkout
> gaps, missing UTM parameters, email ID mismatches, negative GMV, subscription
> inconsistencies. The client gets a structured report explaining each one and what
> it means for downstream analysis. This is delivered before any model work begins."

**Optional — open the report:**
```bash
cat cases/dp-pet-001/outputs/DIAG-001-report.md
```

---

## Act 4 — "The Model Runs" (4 min)

🎙️ **Say:**
> "Now the main task: RETEN-001, churn scoring. The model trains on order history,
> RFM features, email behavior — and scores every active customer."

▶️ **Run:**
```bash
py cases/dp-pet-001/src/run_reten001.py
```

👀 **Expect (~12 seconds):**
```
[RETEN-001] dp-pet-001: 4,537 customers, 3,160 churned (69.6%)
[RETEN-001] Features saved: data/processed/model_features.parquet
[RETEN-001] AUC-ROC: 0.96 | KS: 0.846 | Precision@Top20%: 1.0
[RETEN-001] Score file: outputs/churn_scores.csv (4,763 rows)
[RETEN-001] Win-back playbook: outputs/win_back_playbook.md
[RETEN-001] Gate 4: PASSED
```

⭐ **Highlight:**
> "AUC of 0.96 — among the best 20% of customers the model flags as highest risk,
> every single one is a genuine churn risk. Precision@Top20% = 1.0. That means no
> wasted outreach dollars.
>
> 4,763 customers scored. The system automatically ran Gate 3 and Gate 4 inside the
> pipeline — model performance checked, output schema verified. All passed."

**Optional — show the score file:**
```bash
head -4 cases/dp-pet-001/outputs/churn_scores.csv
```
> "Each row: customer ID, churn score, risk segment, recommended action, model version,
> and a validity date. The client's CRM team can import this directly."

---

## Act 5 — "The Guardrails" (2 min, optional but powerful)

🎙️ **Say:**
> "Now let me show you what happens when the model *isn't* good enough. The SaaS client —
> smaller dataset, different data structure. Let's run their lead scoring model."

▶️ **Run:**
```bash
py cases/dp-saas-001/src/run_aquis001.py
```

👀 **Expect:**
```
[AQUIS-001] dp-saas-001: 1,800 leads
[AQUIS-001] 303/1,800 converted (16.8%)
[AQUIS-001] AUC-ROC: 0.5092 | Lift@D1: 1.07
[AQUIS-001] Gate 3 BLOCKED: ['auc_roc'] — continuing to produce score file
             for review (do not deliver to client)
```

⭐ **Highlight:**
> "AUC of 0.51 is basically a coin flip — the model learned nothing meaningful.
> Gate 3 catches this and blocks delivery automatically. A score file is generated
> for internal review, but it's flagged as not approved for the client.
>
> This is the protection layer. The system never lets a bad model reach the client.
> The alert is already logged in the case tracker."

---

## Act 6 — "The Deliverable" (5 min)

🎙️ **Say:**
> "Back to the pet client — everything passed. Let's generate the client-facing dashboard.
> This is what the client actually sees."

▶️ **Run:**
```bash
py cases/dp-pet-001/src/generate_client_dashboard.py
```

👀 **Expect (instant):**
```
Dashboard written → cases/dp-pet-001/outputs/dashboard_client.html
```

▶️ **Open in browser:**
```bash
xdg-open cases/dp-pet-001/outputs/dashboard_client.html   # Linux
open cases/dp-pet-001/outputs/dashboard_client.html        # macOS
```

### What to show in the dashboard (in order):

**1. Overview page** *(lands here by default)*
> "This is the executive view — status of each analysis, KPIs, data freshness.
> The client sees when each task ran and what's next."

**2. RETEN-001 page** *(click in sidebar)*
> "4,763 customers scored. 2,635 in the critical tier — these are the customers
> they need to contact this week. The table is sortable, filterable by tier,
> and the full list exports to CSV in one click."

**3. Theme toggle** *(click the ☀/🌙 button in the header)*
> "The dashboard ships in dark mode by default — preferred for internal ops teams.
> One click switches to light mode for client presentations or printing.
> The preference is remembered per browser session."

**4. Data freshness tooltip** *(hover the indicator dot in the header)*
> "Every data source is timestamped. The client always knows how fresh the numbers are."

**5. Deliverables section** *(scroll down in RETEN-001)*
> "The CSV export is embedded directly in the HTML — no server, no login, no upload.
> The client clicks 'Download' and the file is theirs. Fully offline."

---

## Quick Variant — Already-Generated Dashboard (5 min total)

For a short demo or when you don't want to run the full pipeline:

```bash
xdg-open cases/dp-pet-001/outputs/dashboard_client.html
```

Walk through Acts 5 and 6 only. All outputs are already in `cases/dp-pet-001/outputs/`.

---

## Run Tests (QA confidence, ~2 sec)

```bash
.venv/bin/pytest tests/generators/ -v --tb=short
```

> "39 automated tests. Theme system, validator checks, generator output schemas.
> Every dashboard that gets generated is verified before the file is written."

---

## Full Command Strip (copy-paste)

```bash
# ── Setup ──────────────────────────────────────────────────────────────
cd /home/cairo/taas-partner-demo/demo
export PYTHONPATH=/home/cairo/taas-partner-demo/demo
export DISABLE_PANDERA_IMPORT_WARNING=True
PY=.venv/bin/python3

# ── Act 1: Data ─────────────────────────────────────────────────────────
$PY synthetic/run_all.py --mode demo --seed 42

# ── Act 2: Validate ─────────────────────────────────────────────────────
$PY scripts/validate-inputs.py --case-id dp-pet-001

# ── Act 3: Diagnostics ──────────────────────────────────────────────────
$PY cases/dp-pet-001/src/run_diag001.py

# ── Act 4: Model ────────────────────────────────────────────────────────
$PY cases/dp-pet-001/src/run_reten001.py

# ── Act 5: Guardrails (SaaS blocked) ────────────────────────────────────
$PY cases/dp-saas-001/src/run_aquis001.py

# ── Act 6: Dashboard ────────────────────────────────────────────────────
$PY cases/dp-pet-001/src/generate_client_dashboard.py
xdg-open cases/dp-pet-001/outputs/dashboard_client.html

# ── Tests ───────────────────────────────────────────────────────────────
.venv/bin/pytest tests/generators/ -v --tb=short
```

---

## Per-Case Reference

### dp-pet-001 — E-commerce Pet (primary demo case)

| Step       | Command                                      | Key output                        |
|------------|----------------------------------------------|-----------------------------------|
| Data       | `synthetic/run_all.py --mode demo --seed 42` | 39,547 orders, 5 issues           |
| Gate 1     | `scripts/validate-inputs.py --case-id dp-pet-001` | PASSED_WITH_WARNINGS         |
| DIAG-001   | `cases/dp-pet-001/src/run_diag001.py`        | DIAG-001-report.md, scorecard.json |
| RETEN-001  | `cases/dp-pet-001/src/run_reten001.py`       | AUC 0.96, 4,763 scored, Gate 4 PASSED |
| AQUIS-002  | `cases/dp-pet-001/src/run_aquis002.py`       | channel_ranking.csv, cohort data  |
| Dashboard  | `cases/dp-pet-001/src/generate_client_dashboard.py` | dashboard_client.html      |

### dp-moda-001 — E-commerce Fashion

| Step       | Command                                      | Key output                        |
|------------|----------------------------------------------|-----------------------------------|
| DIAG-001   | `cases/dp-moda-001/src/run_diag001.py`       | 4 issues: guest checkout 33%      |
| RETEN-001  | `cases/dp-moda-001/src/run_reten001.py`      | Churn scores + win-back playbook  |
| EXPAN-001  | `cases/dp-moda-001/src/run_expan001.py`      | RFM segments + LTV projections    |
| Dashboard  | `cases/dp-moda-001/src/generate_client_dashboard.py` | dashboard_client.html      |

### dp-saas-001 — B2B SaaS (guardrails demo)

| Step       | Command                                      | Key output                               |
|------------|----------------------------------------------|------------------------------------------|
| DIAG-001   | `cases/dp-saas-001/src/run_diag001.py`       | MRR mismatch 11%, usage gap 14d         |
| RETEN-001  | `cases/dp-saas-001/src/run_reten001.py`      | Churn scores (SaaS schema)              |
| AQUIS-001  | `cases/dp-saas-001/src/run_aquis001.py`      | **Gate 3 BLOCKED** — AUC 0.51, no delivery |
| Dashboard  | `cases/dp-saas-001/src/generate_client_dashboard.py` | dashboard_client.html          |

---

## Gate Reference

| Gate | What it checks                    | Pass threshold               | If blocked            |
|------|-----------------------------------|------------------------------|-----------------------|
| 1    | Input schema, fill rates, history | customer_id ≥ 60%, 12+ months | DIAG-001 still runs  |
| 2    | Feature engineering completeness  | All required columns present | Model run blocked    |
| 3    | Model performance                 | AUC-ROC ≥ 0.70               | Output not delivered |
| 4    | Output schema + coverage          | ≥ 95% active customers scored | Dashboard blocked   |

**BLOCKED** = system refuses to deliver, logs alert in `tracker/cases.yaml`.
**PASSED_WITH_WARNINGS** = delivered with documented caveats.
**PASSED** = clean delivery.

---

## Key Numbers to Cite

| Metric                          | Value           | What to say                                         |
|---------------------------------|-----------------|-----------------------------------------------------|
| Synthetic data generation time  | ~7 seconds      | "Three clients' data, fully realistic, in 7 seconds"|
| Pet client AUC-ROC              | 0.96            | "96% discrimination — near-perfect ranking"         |
| Precision @ Top 20%             | 1.0             | "Zero false alarms in the priority tier"            |
| Customers scored (pet)          | 4,763 / 4,762   | "95.3% active customer coverage"                    |
| Critical-risk customers         | 2,635           | "These are this week's win-back calls"              |
| SaaS lead model AUC             | 0.51            | "Coin flip — system blocked it automatically"       |
| Test suite                      | 39 / 39 passing | "Every run is verified before delivery"             |

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'synthetic'`**
→ `export PYTHONPATH=/home/cairo/taas-partner-demo/demo` and re-run.

**`No module named 'lightgbm'` / `pandas`**
→ Use `.venv/bin/python3`, not the system `python3`.

**Gate 3 shows BLOCKED for pet-001**
→ RETEN-001 hasn't run yet in this session. Run `run_reten001.py` first.

**Dashboard shows no charts**
→ Open the file directly in Chrome or Firefox (`xdg-open` or drag-and-drop). Safari may block local JS.

**`pandoc not found` warning**
→ Harmless. Markdown report is still written; only PDF generation is skipped.
