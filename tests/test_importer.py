from __future__ import annotations

import json
from pathlib import Path

import pytest

from ctkg.importer import (
    LicenceGateError,
    apply_delta,
    import_snapshot,
    repo_data_root,
)
from ctkg.models import PRODUCT_HEADER


def test_snapshot_concept_count_matches_file() -> None:
    root = repo_data_root()
    release = import_snapshot(root / "acs-2026.12.0")
    lines = (root / "acs-2026.12.0" / "concepts.tsv").read_text(encoding="utf-8").strip().splitlines()
    assert len(release.concepts) == len(lines) - 1


def test_delta_inactivates_duplicate_and_records_replaced_by() -> None:
    root = repo_data_root()
    snapshot = import_snapshot(root / "acs-2026.12.0")
    assert snapshot.concepts["CTKG-ACS-0030"].active is True
    current = apply_delta(snapshot, root / "acs-2026.12.1")
    assert current.concepts["CTKG-ACS-0030"].active is False
    assert "CTKG-ACS-0030" not in current.active_concepts()
    assoc = next(a for a in current.associations if a.association_type == "REPLACED_BY")
    assert assoc.referenced_component_id == "CTKG-ACS-0030"
    assert assoc.target_component_id == "CTKG-ACS-0001"
    # Retired code not reused for a different key.
    assert current.concepts["CTKG-ACS-0030"].key == "acs-duplicate"


def test_importer_rejects_snomed_uris_and_sctids(tmp_path: Path) -> None:
    src = repo_data_root() / "acs-2026.12.0"
    dest = tmp_path / "bad"
    dest.mkdir()
    for name in [
        "concepts.tsv",
        "descriptions.tsv",
        "language_refset.tsv",
        "relationships.tsv",
        "association_refset.tsv",
        "mappings.tsv",
    ]:
        (dest / name).write_text((src / name).read_text(encoding="utf-8"), encoding="utf-8")
    meta = json.loads((src / "release.json").read_text(encoding="utf-8"))
    meta["fhir_code_system"] = "http://snomed.info/sct"
    (dest / "release.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(LicenceGateError, match="SNOMED URI"):
        import_snapshot(dest)

    meta["fhir_code_system"] = "https://clinical-term-kg.local/fhir/CodeSystem/synthetic-acs"
    meta["product"] = PRODUCT_HEADER
    (dest / "release.json").write_text(json.dumps(meta), encoding="utf-8")
    # Inject SCTID-shaped concept id.
    concepts = (src / "concepts.tsv").read_text(encoding="utf-8")
    concepts += "\n123456789	20261211	1	ctkg-module-acs	primitive	evil\n"
    (dest / "concepts.tsv").write_text(concepts, encoding="utf-8")
    with pytest.raises(LicenceGateError, match="SCTID"):
        import_snapshot(dest)


def test_importer_rejects_wrong_product_header(tmp_path: Path) -> None:
    src = repo_data_root() / "acs-2026.12.0"
    dest = tmp_path / "bad2"
    dest.mkdir()
    for name in [
        "concepts.tsv",
        "descriptions.tsv",
        "language_refset.tsv",
        "relationships.tsv",
        "association_refset.tsv",
        "mappings.tsv",
        "release.json",
    ]:
        (dest / name).write_text((src / name).read_text(encoding="utf-8"), encoding="utf-8")
    meta = json.loads((dest / "release.json").read_text(encoding="utf-8"))
    meta["product"] = "not-synthetic"
    (dest / "release.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(LicenceGateError, match="product"):
        import_snapshot(dest)
