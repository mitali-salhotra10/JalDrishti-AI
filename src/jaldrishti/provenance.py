"""Data source provenance and integrity verification helpers for JalDrishti-AI."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml

DEFAULT_REGISTRY_REL = Path("config") / "data_sources_registry.yaml"


def get_project_root() -> Path:
    """Return the repository root directory resolved dynamically from this module."""
    return Path(__file__).resolve().parent.parent.parent


def compute_file_sha256(file_path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute lowercase hexadecimal SHA-256 checksum for a file without loading large inputs at once."""
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def load_data_registry(registry_path: Path | None = None) -> dict[str, Any]:
    """Load and validate the YAML data sources and provenance registry."""
    root = get_project_root()
    path = registry_path if registry_path is not None else root / DEFAULT_REGISTRY_REL
    with path.open("r", encoding="utf-8") as handle:
        registry = yaml.safe_load(handle)
    if not isinstance(registry, dict):
        raise ValueError(f"Registry at {path} must deserialize to a mapping.")
    for key in ("schema_version", "locked_baseline_assets", "raw_sources", "processed_assets"):
        if key not in registry:
            raise KeyError(f"Missing required registry top-level key: {key}")
    return registry


def verify_registry_entries(
    section: str | None = None,
    registry_path: Path | None = None,
    project_root: Path | None = None,
) -> list[dict[str, Any]]:
    """Verify disk presence, byte size, and SHA-256 digests for registered assets.

    Args:
        section: Optional single section name (``locked_baseline_assets``,
            ``raw_sources``, or ``processed_assets``). When ``None``, verifies all three.
        registry_path: Optional override path to the YAML registry.
        project_root: Optional override repository root directory.

    Returns:
        List of per-entry verification dictionaries containing ``id``, ``section``,
        ``path``, ``exists``, ``size_match``, ``sha256_match``, and ``status``.
    """
    root = project_root if project_root is not None else get_project_root()
    registry = load_data_registry(registry_path=registry_path)
    sections = (
        [section]
        if section is not None
        else ["locked_baseline_assets", "raw_sources", "processed_assets"]
    )
    results: list[dict[str, Any]] = []

    for sec in sections:
        for entry in registry.get(sec, []):
            rel_path = entry["path"]
            target = root / rel_path
            if not target.is_file():
                results.append(
                    {
                        "id": entry["id"],
                        "section": sec,
                        "path": rel_path,
                        "exists": False,
                        "size_match": False,
                        "sha256_match": False,
                        "status": "MISSING",
                    }
                )
                continue

            actual_size = target.stat().st_size
            actual_hash = compute_file_sha256(target)
            size_ok = actual_size == entry["size_bytes"]
            hash_ok = actual_hash == entry["sha256"]
            results.append(
                {
                    "id": entry["id"],
                    "section": sec,
                    "path": rel_path,
                    "exists": True,
                    "size_match": size_ok,
                    "sha256_match": hash_ok,
                    "actual_size_bytes": actual_size,
                    "actual_sha256": actual_hash,
                    "status": "PASS" if (size_ok and hash_ok) else "MISMATCH",
                }
            )
    return results


def verify_locked_baselines(project_root: Path | None = None) -> list[dict[str, Any]]:
    """Verify the four immutable Phase 3/4 SHA-256-locked baseline assets."""
    return verify_registry_entries(section="locked_baseline_assets", project_root=project_root)
