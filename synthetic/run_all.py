#!/usr/bin/env python3
"""Generate synthetic datasets for all three Design Partner cases."""

import argparse
import sys
import time
from pathlib import Path


MODE_SEEDS = {"demo": 42, "dev": 99, "stress": 777}


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic datasets for all three Design Partner cases."
    )
    parser.add_argument(
        "--mode",
        choices=["demo", "dev", "stress"],
        default="demo",
        help="Generation mode (default: demo)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Override the mode's default seed",
    )
    parser.add_argument(
        "--output-dir",
        default="cases/",
        help="Root output directory (default: cases/)",
    )
    args = parser.parse_args()

    seed = args.seed if args.seed is not None else MODE_SEEDS[args.mode]
    output_root = Path(args.output_dir)

    if not output_root.exists():
        print(f"Error: output directory '{output_root}' does not exist.", file=sys.stderr)
        print("Run scripts/new-case.sh for each case first, or create cases/ manually.", file=sys.stderr)
        sys.exit(1)

    start = time.time()

    _run_pet(seed, args.mode, output_root)
    _run_moda(seed, args.mode, output_root)
    _run_saas(seed, args.mode, output_root)

    elapsed = time.time() - start
    print(f"All cases generated in {elapsed:.1f}s")


def _run_pet(seed: int, mode: str, output_root: Path) -> None:
    from synthetic.generators.pet_generator import PetGenerator
    out = output_root / "dp-pet-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = PetGenerator("synthetic/config/pet_params.yaml", seed=seed, mode=mode)
    gen.generate(str(out))


def _run_moda(seed: int, mode: str, output_root: Path) -> None:
    from synthetic.generators.moda_generator import ModaGenerator
    out = output_root / "dp-moda-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = ModaGenerator("synthetic/config/moda_params.yaml", seed=seed, mode=mode)
    gen.generate(str(out))


def _run_saas(seed: int, mode: str, output_root: Path) -> None:
    from synthetic.generators.saas_generator import SaasGenerator
    out = output_root / "dp-saas-001" / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    gen = SaasGenerator("synthetic/config/saas_params.yaml", seed=seed, mode=mode)
    gen.generate(str(out))


if __name__ == "__main__":
    main()
