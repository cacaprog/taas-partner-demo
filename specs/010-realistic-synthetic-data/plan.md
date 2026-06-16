# Implementation Plan: Realistic Channel-Differentiated Synthetic Data (DP-PET-001)

**Branch**: `010-realistic-synthetic-data` | **Date**: 2026-06-16 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/010-realistic-synthetic-data/spec.md`

## Summary

The DP-PET-001 synthetic generator currently produces cohort curves that are nearly identical
across all acquisition channels because `ltv_multiplier_by_channel` (defined in `pet_params.yaml`)
is never applied during data generation. This feature wires up that existing multiplier and adds
two new channel-level modifiers (`churn_modifier_by_channel`, `frequency_modifier_by_channel`) so
that each channel produces a statistically distinct customer cohort — high-volume/low-quality
channels (TikTok, Meta) vs. low-volume/high-quality channels (Referral, Organic) — making the
AQUIS-002 budget reallocation recommendation credible in demos.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: numpy, pandas 2.x, pyyaml, faker 24.x (generation); pytest (tests)

**Storage**: YAML config files (`synthetic/config/pet_params.yaml`), CSV output files
(`cases/dp-pet-001/data/raw/orders.csv`, `esp_events.csv`, `subscriptions.csv`)

**Testing**: pytest — existing suite in `tests/synthetic/test_pet_generator.py` plus new
channel-differentiation assertions

**Target Platform**: Linux (local dev machine, same as the rest of the pipeline)

**Project Type**: Data pipeline — synthetic data generator module

**Performance Goals**: Deterministic with fixed seed; generation of 5,000 customers must complete
in under 60 seconds (current baseline is ~10s for 5k customers)

**Constraints**:
- All generated data MUST pass existing pandera schema validators (Gate 1) unchanged
- Generator MUST remain seed-deterministic: same seed → identical byte output
- No changes to pipeline, schema validators, or output builders (scope boundary)
- Channel modifiers compound multiplicatively with profile parameters; never override them

**Scale/Scope**: 5,000 customers default (`demo` mode); 8 acquisition channels; 3 modifier maps

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-First | ✅ PASS | `spec.md` completed and validated before any code changes |
| II. Case Isolation | ✅ PASS | Changes scoped to `synthetic/` (shared generator) and `pet_params.yaml` only; no cross-case contamination possible since each case has its own config and output directory |
| III. Traceability | ✅ PASS | New config keys are self-documenting in YAML; no modeling decisions embedded in code comments |
| IV. Deliverable vs. Process | ✅ PASS | `orders.csv`, `esp_events.csv`, `subscriptions.csv` are internal process artifacts (inputs to the pipeline), not client deliverables |
| V. Computational QA | ✅ PASS | New test assertions verify channel differentiation numerically (retention spread ≥15pp, LTV ratio ≥1.5×); no subjective visual checks |
| VI. Structured Feedback Loop | N/A | This is a generator improvement, not a case completion; Learning Record requirement applies at case close |

**Post-design re-check**: ✅ No violations introduced by Phase 1 design. Channel modifiers are
additive to existing config structure and tested with numeric thresholds.

## Project Structure

### Documentation (this feature)

```text
specs/010-realistic-synthetic-data/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── checklists/
│   └── requirements.md  # Spec quality checklist (already created)
└── tasks.md             # Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code (modified files only)

```text
synthetic/
├── config/
│   └── pet_params.yaml          # ADD: churn_modifier_by_channel, frequency_modifier_by_channel
└── generators/
    └── pet_generator.py         # MODIFY: apply 3 channel modifiers in _generate_customers + _generate_tables

tests/
└── synthetic/
    └── test_pet_generator.py    # ADD: channel-differentiation assertions (3 new test functions)
```

**Structure Decision**: Single-file changes in the existing `synthetic/` module. No new files,
no new directories, no pipeline changes.

## Complexity Tracking

> No constitution violations — section not required.
