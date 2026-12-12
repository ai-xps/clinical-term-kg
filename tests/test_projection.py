from __future__ import annotations

from ctkg.entailment import ontology_path
from ctkg.importer import apply_delta, import_snapshot, repo_data_root
from ctkg.projection import build_projection, schema_path, validate_projection, write_projection


def test_projection_validates_against_schema(tmp_path) -> None:
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    out = tmp_path / "projection.json"
    projection = write_projection(
        release,
        out,
        ontology_path=ontology_path(),
        schema_path=schema_path(),
    )
    validate_projection(projection, schema_path())
    assert projection["safety"]["clinical_use"] is False
    # Every relationship has provenance.
    assert all(r["source_passage_id"] for r in projection["relationships"])
    # Inactive duplicate still present for history but marked inactive.
    dup = next(c for c in projection["concepts"] if c["local_code"] == "CTKG-ACS-0030")
    assert dup["active"] is False


def test_edges_without_passage_dropped() -> None:
    root = repo_data_root()
    release = import_snapshot(root / "acs-2026.12.0")
    # Mutate a copy-like structure via model_copy on one relationship.
    bad = release.relationships[0].model_copy(update={"source_passage_id": ""})
    mutated = release.model_copy(
        update={"relationships": [bad] + list(release.relationships[1:])}
    )
    projection = build_projection(mutated, inferred_isa=[])
    ids = {r["relationship_id"] for r in projection["relationships"]}
    assert bad.id not in ids
