"""Abstract base class for all vertical generators."""

import json
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from faker import Faker


class BaseGenerator(ABC):
    def __init__(self, config_path: str, seed: int, mode: str = "demo"):
        self.seed = seed
        self.mode = mode
        self.config = self._load_config(config_path)
        self.global_config = self._load_global_config(config_path)
        self.rng = self._build_rng()
        self.fake = self._build_faker()

        self.history_start = pd.Timestamp(self.global_config["history_start"])
        self.history_end = pd.Timestamp(self.global_config["history_end"])
        self.snapshot_date = pd.Timestamp(self.global_config["snapshot_date"])

        self.issue_config = self._resolve_issue_config()

    def _load_config(self, config_path: str) -> dict:
        with open(config_path) as f:
            return yaml.safe_load(f)

    def _load_global_config(self, config_path: str) -> dict:
        global_path = Path(config_path).parent / "global_params.yaml"
        with open(global_path) as f:
            return yaml.safe_load(f)

    def _build_rng(self) -> np.random.Generator:
        return np.random.default_rng(self.seed)

    def _build_faker(self) -> Faker:
        locale = self.global_config.get("faker_locale", "pt_BR")
        Faker.seed(self.seed)
        return Faker(locale)

    def _resolve_issue_config(self) -> dict:
        base = dict(self.config.get("data_quality_issues", {}))
        mode_cfg = self.global_config.get("modes", {}).get(self.mode, {})
        overrides = mode_cfg.get("overrides", {})
        base.update(overrides)
        return base

    def inject_issues(
        self, df: pd.DataFrame, injection_specs: list[dict]
    ) -> tuple[pd.DataFrame, list[dict]]:
        """
        Apply a list of injection specs to a DataFrame.

        Each spec: {type, column, rate, value, description, expected_finding, severity, affected_table}
        Returns modified df and list of InjectedIssue dicts.
        """
        issues_log = []
        for spec in injection_specs:
            col = spec.get("column")
            rate = spec.get("rate", 0.0)
            if rate <= 0:
                continue
            mask = self.rng.random(len(df)) < rate
            n_affected = mask.sum()
            if col and col in df.columns and n_affected > 0:
                df = df.copy()
                value = spec.get("value", None)
                if value is None and df[col].dtype == bool:
                    df[col] = df[col].astype(object)
                df.loc[mask, col] = value
            issues_log.append(
                {
                    "id": spec["id"],
                    "type": spec["type"],
                    "description": spec["description"],
                    "rate": rate,
                    "expected_finding": spec["expected_finding"],
                    "severity": spec["severity"],
                    "affected_table": spec["affected_table"],
                    "affected_column": col,
                    "n_affected": int(n_affected),
                }
            )
        return df, issues_log

    def write_injected_issues(
        self, output_dir: str, issues_list: list[dict]
    ) -> None:
        case_root = Path(output_dir).parent.parent
        qa_dir = case_root / "qa"
        qa_dir.mkdir(parents=True, exist_ok=True)
        report = {
            "case_id": self.config["case_id"],
            "generated_at": datetime.now().isoformat(),
            "seed": self.seed,
            "mode": self.mode,
            "injected_issues": issues_list,
        }
        out_path = qa_dir / "injected_issues.json"
        with open(out_path, "w") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    def load_profiles(self, profiles_path: str) -> list[dict]:
        with open(profiles_path) as f:
            return yaml.safe_load(f)["profiles"]

    def sample_profile(self, profiles: list[dict]) -> dict:
        weights = np.array([p["weight"] for p in profiles])
        weights /= weights.sum()
        idx = self.rng.choice(len(profiles), p=weights)
        return profiles[idx]

    def gen_uuid(self) -> str:
        """Generate a UUID4 deterministically from the numpy rng."""
        b = self.rng.integers(0, 256, size=16, dtype=np.uint8).tobytes()
        b_list = bytearray(b)
        b_list[6] = (b_list[6] & 0x0F) | 0x40
        b_list[8] = (b_list[8] & 0x3F) | 0x80
        return str(uuid.UUID(bytes=bytes(b_list)))

    def sample_normal_positive(self, mean: float, std: float) -> float:
        val = self.rng.normal(mean, std)
        return max(val, 1.0)

    @abstractmethod
    def generate(self, output_dir: str) -> None:
        """Generate all tables and write them to output_dir."""
