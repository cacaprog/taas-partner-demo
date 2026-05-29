# Research: Synthetic Data Generator

**Branch**: `001-synthetic-data-generator` | **Date**: 2026-05-28

---

## 1. Reproducible Random Data Generation in Python

**Decision**: Use `numpy.random.default_rng(seed)` (NumPy 1.17+ Generator API) rather
than the legacy `np.random.seed()` or Python's `random.seed()`.

**Rationale**:
- `numpy.random.default_rng()` creates an isolated Generator object that does not share
  global state; multiple generators with different seeds can coexist without interference.
- The PCG64 bit generator (default) passes all TestU01 BigCrush tests and produces
  statistically independent streams across different seeds.
- `faker` is seeded separately via `Faker.seed(seed)` — it uses Python's `random` module
  internally. Calling `Faker.seed()` at the module level fixes the sequence globally.
- `scipy` distributions accept `random_state` parameter that accepts a `numpy.random.Generator`.

**Alternatives considered**:
- `random.seed()` — Python built-in, but only affects Python's `random` module, not NumPy
  calls. Would require two-level seeding anyway.
- Legacy `np.random.seed()` — modifies global state, incompatible with the isolated-stream
  approach needed when generators run in any order.

**Pattern**:
```python
import numpy as np
from faker import Faker

def build_generator(seed: int):
    rng = np.random.default_rng(seed)
    fake = Faker("pt_BR")
    Faker.seed(seed)
    return rng, fake
```

---

## 2. Statistical Distributions by Use Case

**Decision**: Map each data characteristic to the appropriate scipy/numpy distribution:

| Characteristic | Distribution | Parameters | Rationale |
|---------------|-------------|-----------|-----------|
| Order GMV (e-comm) | LogNormal | mean=5.2, sigma=0.33 | Positive, right-skewed; median ≈ R$ 185 |
| Reorder cycle gaps | Normal (clipped at 0) | μ, σ per category | Symmetric around mean cycle, never negative |
| Churn probability assignment | Beta | α, β tuned per profile | Bounded [0,1], flexible shape |
| Email engagement score | Beta | α=2, β=5 | Right-skewed, most users low engagement |
| Lead conversion probability | Bernoulli (p from logit) | p = f(signals) | Binary outcome with signal-based p |
| Event count per day | Poisson | λ per usage tier | Count data with mean = λ |
| Account MRR | LogNormal per segment | μ, σ per SMB/MM/Ent | Positive, within segment bounds |

**Rationale**: Using parametric distributions (rather than empirical sampling) ensures
the generator has no ML dependency and that output data cannot "train on predictions."

---

## 3. Pareto Distribution Calibration

**Decision**: Implement Pareto (80/20) revenue concentration via profile weight assignment
and LTV multipliers, validated post-generation.

**Approach**:
1. Assign each customer a profile archetype (e.g., `tutor_fiel` at 22% weight).
2. Apply LTV multiplier per archetype (champions: 4.2×, lost: 0.2×).
3. After generation, assert that `top_20pct_revenue / total_revenue` is between 0.65–0.75.
4. If assertion fails, adjust profile weights via a calibration loop (max 3 iterations).

**Rationale**: Enforcing Pareto post-hoc via assertion rather than pre-hoc via
distribution tweaking is more robust — the parametric distributions control shape but
the assertion controls the business property directly.

---

## 4. Injected Data Quality Issues — Implementation Pattern

**Decision**: Inject problems as a post-processing step after generating clean data, not
during generation.

**Pattern**:
```python
def inject_issues(df: pd.DataFrame, issues_config: dict, rng) -> tuple[pd.DataFrame, list]:
    """
    Applies issue injections to a clean DataFrame.
    Returns modified DataFrame and list of InjectedIssue records.
    """
    issues_log = []
    if "guest_checkout_rate" in issues_config:
        rate = issues_config["guest_checkout_rate"]
        mask = rng.random(len(df)) < rate
        df.loc[mask, "customer_id"] = None
        issues_log.append({"type": "guest_checkout", "rate": rate, ...})
    # ... other injections
    return df, issues_log
```

**Rationale**: Separating clean generation from issue injection makes it possible to:
1. Test the generator with and without issues independently.
2. Know exactly which rows were affected (mask is deterministic given seed).
3. Generate the `injected_issues.json` ground truth from the same injection pass.

---

## 5. Testing Strategy

**Decision**: Three-layer testing approach without ML dependencies in the test suite.

| Layer | What it tests | Tool |
|-------|-------------|------|
| Unit | Individual generator functions (distributions, profiles, injection) | pytest |
| Schema | Generated DataFrames pass pandera validators | pytest + pandera |
| Statistical | Pareto concentration, AUC range, churn rate accuracy | pytest + scipy.stats |

**Statistical test design**: AUC is estimated during generation via a simple logistic
regression on the generated features (not the final lightgbm model) — this is a
generation-time check, not a model training step. If the logistic AUC is below 0.65,
the generator parameters are likely miscalibrated.

**Rationale**: Testing the statistical properties of generated data without training the
full ML pipeline keeps test execution under 60 seconds and eliminates the ML dependency
from the test suite.

---

## 6. File Output Strategy

**Decision**: Write all outputs as CSV (not parquet) to `data/raw/` — the raw layer
of each case.

**Rationale**:
- `data/raw/` is defined as "data as received" in the directory contract.
- Real client data arrives as CSV; synthetic data should mirror that format.
- The parquet layer (`data/processed/`) is produced by the ETL pipeline, not the generator.
- CSV is human-readable for quick inspection during development.

**No overwrite protection**: The generator overwrites existing files without error.
This is intentional — developers running multiple seeds during development expect
deterministic replacement.

---

## 7. Resolved Unknowns

| Unknown | Resolution |
|---------|-----------|
| How to ensure cross-platform reproducibility | `numpy.random.default_rng` + `Faker.seed()` both use deterministic PRNG; no OS-level randomness |
| How to validate AUC range without training the full model | Logistic regression proxy check at generation time |
| How to handle faker email collisions at 5K customers | Use sequential suffix: `customer_{i}@domain.com` as fallback if Faker produces duplicate |
| Config override precedence (CLI flag vs. YAML file) | CLI flag always wins; YAML is the default |
