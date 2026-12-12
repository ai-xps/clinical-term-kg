from __future__ import annotations

from ctkg.ecl import evaluate_ecl
from ctkg.importer import apply_delta, import_snapshot, repo_data_root


def _release():
    root = repo_data_root()
    return apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")


def test_descendant_or_self_acs() -> None:
    result = evaluate_ecl(_release(), "<< CTKG-ACS-0001")
    assert "CTKG-ACS-0001" in result.concept_ids
    assert "CTKG-ACS-0004" in result.concept_ids
    assert "CTKG-ACS-0002" in result.concept_ids
    assert "CTKG-ACS-0010" not in result.concept_ids
    assert "CTKG-ACS-0030" not in result.concept_ids  # inactive


def test_refinement_severity() -> None:
    result = evaluate_ecl(
        _release(),
        "CTKG-ACS-0010 : CTKG-ACS-0304 = CTKG-ACS-0112",
    )
    assert result.concept_ids == ["CTKG-ACS-0010"]


def test_member_of_accepted_mappings() -> None:
    result = evaluate_ecl(_release(), "^ ctkg-accepted-mappings")
    assert "CTKG-ACS-0002" in result.concept_ids
