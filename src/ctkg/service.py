from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from ctkg.audit import AuditLog
from ctkg.entailment import load_ontology, ontology_path, run_entailment, stated_hash
from ctkg.importer import apply_delta, import_snapshot, repo_data_root
from ctkg.models import TerminologyRelease
from ctkg.normaliser import Normaliser
from ctkg.projection import default_out_path, schema_path
from ctkg.shacl_validate import validate_graph


@lru_cache(maxsize=1)
def load_current_release() -> TerminologyRelease:
    root = repo_data_root()
    snapshot = import_snapshot(root / "acs-2026.12.0")
    return apply_delta(snapshot, root / "acs-2026.12.1")


@lru_cache(maxsize=1)
def load_snapshot_only() -> TerminologyRelease:
    return import_snapshot(repo_data_root() / "acs-2026.12.0")


def clear_release_caches() -> None:
    load_current_release.cache_clear()
    load_snapshot_only.cache_clear()


def get_normaliser(release: TerminologyRelease | None = None) -> Normaliser:
    rel = release or load_current_release()
    audit_path = Path(__file__).resolve().parents[2] / "artifacts" / "audit.jsonl"
    return Normaliser(rel, AuditLog(audit_path))


def health_report() -> dict[str, Any]:
    """Operational readiness: release load, ontology parse, SHACL, projection present."""
    release = load_current_release()
    stated = load_ontology(ontology_path())
    conforms, shacl_text = validate_graph(stated)
    _, entailment = run_entailment(stated)
    projection_path = default_out_path()
    return {
        "status": "ok" if conforms and not entailment.inconsistent else "degraded",
        "release_id": release.meta.release_id,
        "concept_count": len(release.concepts),
        "active_concept_count": len(release.active_concepts()),
        "ontology_triples": len(stated),
        "stated_graph_hash": stated_hash(stated)[:16],
        "shacl_conforms": conforms,
        "entailment_inconsistent": entailment.inconsistent,
        "checker": f"{entailment.checker_name}@{entailment.checker_version}",
        "projection_present": projection_path.exists(),
        "projection_path": str(projection_path),
        "schema_present": schema_path().exists(),
        "shacl_detail": None if conforms else shacl_text[:500],
        "safety": {
            "clinical_use": False,
            "validation": "not_clinically_validated",
        },
    }
