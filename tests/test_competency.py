from __future__ import annotations

from pathlib import Path

from ctkg.entailment import classify_stemi, load_ontology, ontology_path, run_entailment
from ctkg.importer import apply_delta, import_snapshot, repo_data_root
from ctkg.models import AbstainReason, MappingState
from ctkg.normaliser import Normaliser
from ctkg.projection import build_projection


def _current():
    root = repo_data_root()
    return apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")


def test_cq_cards_file_has_twelve() -> None:
    text = Path("docs/COMPETENCY_QUESTIONS.md").read_text(encoding="utf-8")
    assert text.count("## CQ") == 12


def test_cq02_inactive_hidden_from_current() -> None:
    release = _current()
    assert release.concepts["CTKG-ACS-0030"].active is False
    assert "CTKG-ACS-0030" not in release.active_concepts()


def test_cq07_projection_relationships_have_passage() -> None:
    release = _current()
    projection = build_projection(release, inferred_isa=[("stemi", "acute-coronary-syndrome")])
    assert projection["relationships"]
    assert all(r["source_passage_id"] for r in projection["relationships"])


def test_cq08_replaced_by_and_code_not_reused() -> None:
    release = _current()
    assoc = next(a for a in release.associations if a.association_type == "REPLACED_BY")
    assert assoc.referenced_component_id == "CTKG-ACS-0030"
    assert assoc.target_component_id == "CTKG-ACS-0001"
    assert release.concepts["CTKG-ACS-0030"].key == "acs-duplicate"


def test_cq12_stemi_and_disjoint_mutant() -> None:
    from rdflib import RDF, Graph, Namespace

    ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
    CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")
    stated = load_ontology(ontology_path())
    assert ("stemi", "acute-coronary-syndrome") in classify_stemi(stated)
    mutant = Graph()
    mutant += stated
    mutant.add((CTKG["chest-pain"], RDF.type, ONTO.Disorder))
    _, report = run_entailment(mutant)
    assert report.inconsistent is True


def test_cq06_only_accepted_mappings() -> None:
    norm = Normaliser(_current())
    ok = norm.normalise("PATH-ACS-STEMI")
    assert ok.outcome == "matched"
    # Snapshot in_review path was superseded; current accepted maps PATH-ACS-DUP to ACS.
    dup = norm.normalise("PATH-ACS-DUP")
    assert dup.outcome == "matched"
    assert dup.coding is not None
    assert dup.coding.code == "CTKG-ACS-0001"
