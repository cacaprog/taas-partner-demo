# Implementation Plan: Synthetic Data Generator

**Branch**: `001-synthetic-data-generator` | **Date**: 2026-05-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-synthetic-data-generator/spec.md`

---

## Summary

Build a reproducible, parametric synthetic-data generation system for the three
Design Partner mini-cases (Pet, Moda, SaaS). Each vertical has its own generator
module driven by YAML config and customer/account profile archetypes. Generators
inject controlled data-quality issues and produce a `qa/injected_issues.json` audit
trail. The pipeline runs end-to-end in under 60 seconds (`--mode demo --seed 42`)
and feeds directly into `data/raw/` so the full MVP pipeline treats synthetic and
real data identically.

---

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:
- `faker==24.x` — pt_BR locale names, emails, company names
- `numpy==1.26.x` — reproducible random generation via `default_rng(seed)`
- `pandas==2.x` — DataFrame construction and CSV output
- `scipy==1.12.x` — LogNormal, Poisson, Beta distributions
- `pyyaml==6.x` — config file loading
- `pandera==0.18.x` — schema validation (same validators as MVP pipeline)

**Storage**: CSV files in `cases/{case-id}/data/raw/`; YAML configs in `synthetic/config/`;
JSON audit trail in `cases/{case-id}/qa/injected_issues.json`

**Testing**: pytest (unit + schema + statistical property tests)

**Target Platform**: Linux/macOS command-line; same Python environment as the MVP pipeline

**Project Type**: CLI data generation scripts (no web server, no API server)

**Performance Goals**: Full three-case generation in < 60 seconds; single-case generation
in < 25 seconds

**Constraints**:
- Zero ML dependencies in the generator (distributions only — no scikit-learn, no lightgbm)
- Reproducibility: identical seed → identical byte-for-byte CSV output
- No global state mutation: use `numpy.random.default_rng(seed)` + `Faker.seed(seed)`
- Overwrite existing files without error

**Scale/Scope**: ~165K total rows across three cases (42.5K + 85K + 1.55K pet;
24K + 46K moda; 280 + 38K + 1.8K SaaS)

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| **P1 — Spec-First** | Spec and contracts are documented and approved before implementation | ✅ Pass |
| **P2 — Case Isolation** | Each generator writes only to its own `cases/{case-id}/` directory; `synthetic/config/` and `synthetic/profiles/` are read-only inputs | ✅ Pass |
| **P3 — Traceability** | Every injected issue is recorded in `qa/injected_issues.json` with type, rate, expected finding, and severity | ✅ Pass |
| **P4 — Deliverable Separation** | Generator outputs land in `data/raw/` (internal); no client-facing deliverable is produced by this feature | ✅ Pass |
| **P5 — Computational QA** | `validate_synthetic.py` runs production pandera validators; `verify_synthetic_realism.ipynb` codifies statistical assertions with explicit thresholds (e.g., AUC 0.70–0.82, Pareto 65–75%) | ✅ Pass |
| **P6 — Feedback Loop** | This is infrastructure; no Learning Record is required. Generator calibration updates go into `synthetic/config/` YAML, tracked via git | ✅ N/A (infra feature) |

**No violations. No Complexity Tracking required.**

---

## Project Structure

### Documentation (this feature)

```text
specs/001-synthetic-data-generator/
├── plan.md                    # This file
├── spec.md                    # Feature specification
├── research.md                # Phase 0 research findings
├── data-model.md              # Entity definitions and invariants
├── quickstart.md              # Usage guide
├── contracts/
│   └── cli-contracts.md       # CLI argument contracts and output schemas
├── checklists/
│   └── requirements.md        # Quality checklist (all passing)
└── tasks.md                   # Phase 2 output (/speckit-tasks — not yet created)
```

### Source Code (repository root)

```text
synthetic/
├── run_all.py                        # Entry point: generates all 3 cases
├── generators/
│   ├── base_generator.py             # Abstract base: rng, faker, inject_issues()
│   ├── pet_generator.py              # DP-PET-001 generator
│   ├── moda_generator.py             # DP-MODA-001 generator
│   └── saas_generator.py             # DP-SAAS-001 generator
├── config/
│   ├── global_params.yaml            # Shared params: history window, default issues
│   ├── pet_params.yaml               # Pet-specific params and acquisition channels
│   ├── moda_params.yaml              # Moda-specific params and seasonality
│   └── saas_params.yaml              # SaaS-specific params and lead conversion signals
├── profiles/
│   ├── pet_customer_profiles.yaml    # 6 pet customer archetypes
│   ├── moda_customer_profiles.yaml   # 7 moda RFM segment archetypes
│   └── saas_account_profiles.yaml    # 3 account segment archetypes
├── validators/
│   └── validate_synthetic.py         # Schema + issue detection validator
└── notebooks/
    └── verify_synthetic_realism.ipynb  # Statistical property verification

tests/
└── synthetic/
    ├── test_pet_generator.py
    ├── test_moda_generator.py
    ├── test_saas_generator.py
    ├── test_validate_synthetic.py
    └── test_statistical_properties.py
```

**Structure Decision**: Single CLI project under `synthetic/` mirroring the existing
MVP source layout. Tests live in `tests/synthetic/` alongside future pipeline tests.
No web/mobile components.

---

## Phase 0 Summary

All research complete. Key decisions:

- `numpy.random.default_rng(seed)` + `Faker.seed(seed)` for full reproducibility
- Issue injection as a post-processing step after clean generation (see `research.md` §4)
- LogNormal for GMV, Normal-clipped for reorder cycles, Poisson for event counts,
  Beta for probabilities and engagement scores
- Pareto concentration validated post-generation via assertion (not forced during generation)
- Proxy AUC check at generation time using logistic regression (not the full ML pipeline)

---

## Phase 1 Summary

Design artifacts complete:

| Artifact | Location | Status |
|----------|----------|--------|
| Data model | `specs/001-synthetic-data-generator/data-model.md` | ✅ Complete |
| CLI contracts | `specs/001-synthetic-data-generator/contracts/cli-contracts.md` | ✅ Complete |
| Quickstart | `specs/001-synthetic-data-generator/quickstart.md` | ✅ Complete |

No external API contracts needed — this is a CLI tool with no inter-service communication.

---

## Complexity Tracking

> No Constitution Check violations — this section is intentionally empty.
