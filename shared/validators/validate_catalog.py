"""Catalog validator — verifies that a case's artifacts match the data catalog."""

from __future__ import annotations

from pathlib import Path


def validate_catalog(
    case_id: str,
    task_id: str,
    catalog_path: str = "tracker/data_catalog.yaml",
) -> dict:
    """Verify that artifacts declared in the catalog exist under cases/{case_id}/.

    For the current task_id: missing artifact → BLOCKED.
    For other tasks in the catalog: missing artifact → WARN.

    Returns:
        {"status": "OK" | "WARN" | "BLOCKED", "findings": [str]}
    """
    import yaml

    catalog_file = Path(catalog_path)
    if not catalog_file.exists():
        return {
            "status": "WARN",
            "findings": [f"Catalog file not found: {catalog_path}"],
        }

    with open(catalog_file) as f:
        catalog = yaml.safe_load(f)

    tasks = catalog.get("tasks", {})
    case_root = Path("cases") / case_id
    findings: list[str] = []
    has_block = False

    for tid, task_def in tasks.items():
        for artifact in task_def.get("artifacts", []):
            role = artifact["role"]
            rel_path = artifact["path"]
            full_path = case_root / rel_path
            if not full_path.exists():
                msg = f"MISSING: {rel_path} (role: {role}, task: {tid})"
                findings.append(msg)
                if tid == task_id:
                    has_block = True

    if has_block:
        status = "BLOCKED"
    elif findings:
        status = "WARN"
    else:
        status = "OK"

    return {"status": status, "findings": findings}
