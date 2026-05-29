#!/usr/bin/env python3
"""Generate synthetic datasets for all three Design Partner cases."""

import argparse
import sys
import time
from pathlib import Path


MODE_SEEDS = {"demo": 42, "dev": 99, "stress": 777}


_VALID_MODES = ("demo", "dev", "stress")
_MIN_CUSTOMERS = 200


def _parse_seed(value: str) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        print(f"Error: --seed must be an integer, got: {value!r}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic datasets for all three Design Partner cases.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--mode",
        choices=list(_VALID_MODES),
        default="demo",
        help="Generation mode: demo (seed 42), dev (seed 99), stress (seed 777). Default: demo",
    )
    parser.add_argument(
        "--seed",
        type=str,
        default=None,
        help="Override the mode's default random seed (must be a non-negative integer)",
    )
    parser.add_argument(
        "--output-dir",
        default="cases/",
        help="Root output directory (default: cases/)",
    )
    parser.add_argument(
        "--n-customers",
        type=str,
        default=None,
        dest="n_customers",
        help=f"Number of customers to generate per case (minimum {_MIN_CUSTOMERS})",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to a custom global_params.yaml config file (overrides synthetic/config/global_params.yaml)",
    )
    args = parser.parse_args()

    # Validate --seed
    if args.seed is not None:
        seed = _parse_seed(args.seed)
    else:
        seed = MODE_SEEDS[args.mode]

    # Validate --n-customers
    n_customers = None
    if args.n_customers is not None:
        try:
            n_customers = int(args.n_customers)
        except (ValueError, TypeError):
            print(f"Error: --n-customers must be an integer, got: {args.n_customers!r}", file=sys.stderr)
            sys.exit(1)
        if n_customers < _MIN_CUSTOMERS:
            print(
                f"Error: --n-customers must be at least {_MIN_CUSTOMERS} "
                f"(got {n_customers}). Smaller datasets are too sparse for reliable RFM modelling.",
                file=sys.stderr,
            )
            sys.exit(1)

    # Validate --config
    if args.config is not None:
        config_path = Path(args.config)
        if not config_path.exists():
            print(f"Error: --config path does not exist: {config_path}", file=sys.stderr)
            sys.exit(1)
        if not config_path.is_file():
            print(f"Error: --config must be a file, got a directory: {config_path}", file=sys.stderr)
            sys.exit(1)

    output_root = Path(args.output_dir)
    if not output_root.exists():
        print(f"Error: output directory '{output_root}' does not exist.", file=sys.stderr)
        print("Run scripts/new-case.sh for each case first, or create cases/ manually.", file=sys.stderr)
        sys.exit(1)

    start = time.time()

    _run_pet(seed, args.mode, output_root, n_customers)
    _run_moda(seed, args.mode, output_root, n_customers)
    _run_saas(seed, args.mode, output_root, n_customers)

    elapsed = time.time() - start
    print(f"All cases generated in {elapsed:.1f}s")


def _run_pet(seed: int, mode: str, output_root: Path, n_customers: int | None) -> None:
    from synthetic.generators.pet_generator import PetGenerator
    out = output_root / "dp-pet-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = PetGenerator("synthetic/config/pet_params.yaml", seed=seed, mode=mode,
                       n_customers=n_customers)
    gen.generate(str(out))


def _run_moda(seed: int, mode: str, output_root: Path, n_customers: int | None) -> None:
    from synthetic.generators.moda_generator import ModaGenerator
    out = output_root / "dp-moda-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = ModaGenerator("synthetic/config/moda_params.yaml", seed=seed, mode=mode,
                        n_customers=n_customers)
    gen.generate(str(out))


def _run_saas(seed: int, mode: str, output_root: Path, n_customers: int | None) -> None:
    from synthetic.generators.saas_generator import SaasGenerator
    out = output_root / "dp-saas-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = SaasGenerator("synthetic/config/saas_params.yaml", seed=seed, mode=mode,
                        n_accounts=n_customers)
    gen.generate(str(out))


if __name__ == "__main__":
    main()
