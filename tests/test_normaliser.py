from __future__ import annotations

from ctkg.importer import apply_delta, import_snapshot, repo_data_root
from ctkg.models import AbstainReason, MappingState
from ctkg.normaliser import Normaliser


def _current() -> Normaliser:
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    return Normaliser(release)


def test_cq01_preferred_and_acceptable_exclude_unacceptable() -> None:
    root = repo_data_root()
    snap = import_snapshot(root / "acs-2026.12.0")
    synonyms = snap.display_synonyms("CTKG-ACS-0002")
    assert "STEMI" in synonyms
    assert "ST elevation myocardial infarction" in synonyms
    assert "heart attack STEMI slang" not in synonyms


def test_cq05_negation_keeps_chest_pain_focus() -> None:
    result = _current().normalise("No chest pain")
    assert result.outcome == "matched"
    assert result.coding is not None
    assert result.coding.code == "CTKG-ACS-0010"
    assert any(q.kind == "negation" and q.value == "absent" for q in result.qualifiers)


def test_cq09_severe_left_sided_chest_pain_qualifiers() -> None:
    result = _current().normalise("severe left-sided chest pain")
    assert result.outcome == "matched"
    assert result.coding is not None
    assert result.coding.code == "CTKG-ACS-0010"
    kinds = {q.kind: q.value for q in result.qualifiers}
    assert kinds.get("severity") == "severe"
    assert kinds.get("laterality") == "left"


def test_cq06_in_review_mapping_does_not_win() -> None:
    # Snapshot still has PATH-ACS-DUP in_review → mapping_not_accepted
    root = repo_data_root()
    snap = Normaliser(import_snapshot(root / "acs-2026.12.0"))
    result = snap.normalise("PATH-ACS-DUP")
    assert result.outcome == "abstained"
    assert result.abstain_reason == AbstainReason.mapping_not_accepted


def test_cq06_accepted_mapping_resolves() -> None:
    result = _current().normalise("PATH-ACS-STEMI")
    assert result.outcome == "matched"
    assert result.coding is not None
    assert result.coding.code == "CTKG-ACS-0002"


def test_cq10_unparsed_qualifier_abstains() -> None:
    result = _current().normalise("chest pain ???")
    assert result.outcome == "abstained"
    assert result.abstain_reason == AbstainReason.qualifier_unparsed


def test_cq10_missing_relationship_provenance_abstains() -> None:
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    stripped = [
        rel.model_copy(update={"source_passage_id": ""})
        if rel.source_id == "CTKG-ACS-0010" or rel.destination_id == "CTKG-ACS-0010"
        else rel
        for rel in release.relationships
    ]
    broken = release.model_copy(update={"relationships": stripped})
    result = Normaliser(broken).normalise("chest pain")
    assert result.outcome == "abstained"
    assert result.abstain_reason == AbstainReason.provenance_missing
    assert result.coding is None


def test_release_mismatch_abstains() -> None:
    result = _current().normalise("STEMI", release_id="synthetic-acs-1999.01.0")
    assert result.outcome == "abstained"
    assert result.abstain_reason == AbstainReason.release_mismatch
    assert result.coding is None


def test_ambiguous_candidates_abstain_on_near_tie() -> None:
    result = _current().normalise("pain")
    assert result.outcome == "abstained"
    assert result.abstain_reason == AbstainReason.ambiguous_candidates
    assert result.coding is None


def test_inactive_concept_not_returned_as_current_match() -> None:
    result = _current().normalise("Acute coronary syndrome (duplicate teaching concept)")
    # Inactive — should not match as current active concept.
    assert result.outcome == "abstained" or (
        result.coding is not None and result.coding.code != "CTKG-ACS-0030"
    )


def test_audit_records_surface_hash_not_raw() -> None:
    norm = _current()
    norm.normalise("STEMI")
    assert norm.audit.records
    rec = norm.audit.records[-1]
    assert len(rec.surface_hash) == 64
    assert rec.selected_id == "CTKG-ACS-0002"


def test_relationship_group_preserved_on_chest_pain() -> None:
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    group_one = [
        r
        for r in release.relationships
        if r.source_id == "CTKG-ACS-0010" and r.active and r.relationship_group == 1
    ]
    types = {r.type_id for r in group_one}
    assert "CTKG-ACS-0304" in types  # severity
    assert "CTKG-ACS-0305" in types  # laterality
