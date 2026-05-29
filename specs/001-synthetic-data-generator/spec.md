# Feature Specification: Synthetic Data Generator

**Feature Branch**: `001-synthetic-data-generator`

**Created**: 2026-05-28

**Status**: Draft

**Input**: Generate realistic synthetic datasets for the three Design Partner mini-cases
(DP-PET-001, DP-MODA-001, DP-SAAS-001) to enable end-to-end pipeline testing and
demonstration without exposing real client data.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Generate Demo-Ready Datasets (Priority: P1)

Cairo needs to run the full MVP pipeline (DIAG-001 → RETEN-001 → output generation)
end-to-end before any real client data arrives, using synthetic data that is statistically
realistic enough that trained models produce plausible AUC scores (0.70–0.82) rather than
trivially perfect or trivially random results.

**Why this priority**: Without demo-ready data, none of the three cases can be validated,
demonstrated to stakeholders, or used to verify that QA gates work as designed. This is
the foundational capability that unlocks everything else.

**Independent Test**: Running `python synthetic/run_all.py --mode demo --seed 42` completes
in under 60 seconds, produces all required CSV files under `cases/*/data/raw/`, and those
files pass the same schema validators used in the real pipeline.

**Acceptance Scenarios**:

1. **Given** the generator is invoked with `--mode demo --seed 42`, **When** it completes,
   **Then** all three case directories contain the required raw CSV files with the correct
   column schemas and row counts within ±10% of targets.

2. **Given** generated pet `orders.csv` is fed into the churn model pipeline,
   **When** training completes, **Then** holdout AUC is between 0.70 and 0.82.

3. **Given** the same seed is used twice, **When** both runs complete, **Then** the
   output files are byte-for-byte identical (full reproducibility).

---

### User Story 2 — Inject Realistic Data Quality Problems (Priority: P2)

Cairo needs each generated dataset to contain the specific data-quality issues that
DIAG-001 is designed to detect (guest checkout gaps, missing UTM, duplicate records,
MRR mismatches) so the diagnostic task has real findings to report — validating both
the generator and the DIAG-001 implementation.

**Why this priority**: A generator that produces clean data makes DIAG-001 trivial and
useless for validating the pipeline. The injected problems are the mechanism by which
the entire diagnostic workflow can be tested end-to-end.

**Independent Test**: After generation, `qa/injected_issues.json` exists in each case
directory and lists every injected problem. The schema validator reports exactly those
problems (and no others) as expected findings.

**Acceptance Scenarios**:

1. **Given** the pet generator runs with default parameters, **When** schema validation
   runs on `orders.csv`, **Then** `customer_id` fill rate is reported as ~72%
   (target: 28% guest checkout) and flagged as RISK.

2. **Given** the moda generator runs, **When** the validation report is produced,
   **Then** `channel_source` fill rate is ~69% (31% UTM missing) and flagged as
   insufficient for cohort analysis.

3. **Given** the SaaS generator runs, **When** accounts and CRM data are cross-referenced,
   **Then** ~11% of accounts show MRR mismatch between sources.

4. **Given** `qa/injected_issues.json` is read, **When** compared against DIAG-001 findings,
   **Then** every injected issue appears as a finding in the diagnostic report with the
   correct severity classification.

---

### User Story 3 — Support Stress Testing of QA Gates (Priority: P3)

Cairo needs a stress mode that generates intentionally degraded data (guest checkout 45%,
UTM missing 50%) to verify that QA Gate 1 correctly blocks a pipeline run and emits the
right blocking alerts.

**Why this priority**: QA gate logic can only be validated if inputs exist that are
guaranteed to fail specific thresholds. Without stress mode, gate blocking behavior
can only be tested against real client failures.

**Independent Test**: Running `--mode stress --seed 777` and then executing
`scripts/validate-inputs.py` on the output produces a Gate 1 report with status
`BLOCKED` and at least one blocking issue citing the history or fill-rate threshold.

**Acceptance Scenarios**:

1. **Given** stress-mode data is generated, **When** Gate 1 runs on the pet case,
   **Then** the gate report has `status: BLOCKED` due to `customer_id` fill rate
   below the 60% threshold.

2. **Given** stress-mode data is generated, **When** the pipeline attempts to proceed
   past Gate 1, **Then** it halts and logs the blocking issue to `qa/gate1_report.json`.

---

### Edge Cases

- What happens when `--n-customers` is set below the minimum required for a statistically
  valid churn model (e.g., fewer than 200 customers)?
- How does the generator behave when the target output directory already contains CSV files
  from a previous run (overwrite vs. error)?
- What happens if `faker` cannot generate unique emails for the requested customer count
  (collision exhaustion)?

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The generator MUST produce all required raw CSV files for each of the three
  verticals: pet (`orders.csv`, `esp_events.csv`, `subscriptions.csv`), moda
  (`orders.csv`, `esp_events.csv`), and SaaS (`accounts.csv`, `product_usage.csv`,
  `leads.csv`).

- **FR-002**: Generated datasets MUST pass the same schema validators used in the real
  pipeline with zero critical schema errors (excluding intentionally injected problems).

- **FR-003**: All three generators MUST be fully reproducible: identical seed values MUST
  produce byte-for-byte identical output files across runs and environments.

- **FR-004**: The generator MUST inject the specified data-quality problems at the declared
  rates (guest checkout, UTM missing, duplicates, MRR mismatch, etc.) and document each
  injected problem in `qa/injected_issues.json` per case.

- **FR-005**: Statistical distributions MUST reflect vertical-specific behavior: pet reorder
  cycles (~22 days for food), moda seasonality (November 1.4× average), SaaS churn
  correlation with product usage decline (r > 0.55).

- **FR-006**: The generator MUST support three operating modes: `demo` (seed 42, clean
  results), `dev` (seed 99, higher noise), and `stress` (seed 777, intentionally
  degraded data that triggers QA Gate blocking).

- **FR-007**: The generator MUST complete a full three-case run (`run_all.py`) in under
  60 seconds on standard hardware.

- **FR-008**: Customer profiles MUST produce coherent trajectories: high-RFM customers
  MUST have low churn probability; churned-archetype customers MUST have churn probability
  ≥ 0.90.

- **FR-009**: Revenue distributions MUST exhibit the Pareto pattern: the top 20% of
  customers by spend MUST account for 65–75% of total GMV per vertical.

- **FR-010**: The generator MUST accept per-case overrides via CLI flags (`--churn-rate`,
  `--n-customers`) without requiring config file edits.

### Key Entities

- **Customer / Account**: The primary behavioral unit. E-commerce cases use
  `customer_id` + `customer_email`; SaaS uses `account_id` + `account_name`.
  Each entity has an archetype (profile) that determines its purchase trajectory
  and churn probability.

- **Order / Event**: A time-stamped transaction or behavioral signal. Orders carry
  GMV, product category, channel source, and subscription status. ESP events carry
  engagement type and campaign reference.

- **Profile**: A parameterized archetype (e.g., `tutor_fiel`, `risco_alto`,
  `inativo_reativavel`) that governs the statistical distribution of customer behavior.
  Profiles are loaded from YAML and applied stochastically at customer-generation time.

- **Injected Issue**: A documented data-quality defect deliberately introduced at a
  controlled rate. Stored in `qa/injected_issues.json` with `id`, `type`, `description`,
  `expected_finding`, and `severity`.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All three demo-mode datasets are generated in under 60 seconds with a single
  `run_all.py --mode demo --seed 42` command.

- **SC-002**: Churn models trained on pet and moda demo-mode data achieve holdout AUC
  between 0.70 and 0.82 — confirming the data has realistic signal without being
  artificially perfect.

- **SC-003**: Lead scoring model trained on SaaS demo-mode data achieves holdout AUC
  between 0.71 and 0.80.

- **SC-004**: Every injected data-quality issue listed in `qa/injected_issues.json`
  is independently detectable and appears as a finding in a DIAG-001 run, confirming
  100% issue discoverability.

- **SC-005**: Stress-mode data causes QA Gate 1 to emit a `BLOCKED` status on at least
  two distinct threshold violations per vertical.

- **SC-006**: Top-20% revenue concentration falls between 65% and 75% of total GMV
  for each e-commerce vertical (Pareto check passes).

- **SC-007**: Two runs with the same seed, mode, and parameters on different machines
  produce identical CSV files (reproducibility verified via file hash comparison).

---

## Assumptions

- The generator runs in the same Python 3.11+ environment as the main MVP pipeline;
  no separate virtual environment or container is required.
- `faker`, `numpy`, `pandas`, `scipy`, `pyyaml`, and `pandera` are available as
  project dependencies — the generator does not manage its own dependency installation.
- The `cases/` directory structure has already been bootstrapped (e.g., via
  `scripts/new-case.sh`) before the generator writes to `data/raw/`.
- Output files overwrite existing files when re-run with the same parameters; the
  generator does not maintain versioned output history.
- The generator does not use ML models to produce data — all distributions are
  parametric (LogNormal, Poisson, Beta) to ensure the pipeline models are not
  "training on their own predictions."
- Locale is `pt_BR` for all Faker-generated strings (names, emails, company names).
- The `snapshot_date` used for RFM calculation is fixed at `2026-05-01` in
  `config/global_params.yaml`; it is not derived from the system clock.
