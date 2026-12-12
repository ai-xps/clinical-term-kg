from __future__ import annotations

from rdflib import RDF, Graph, Literal, Namespace

from ctkg.entailment import (
    CHECKER_NAME,
    classify_stemi,
    isa_closure,
    load_ontology,
    ontology_path,
    run_entailment,
    stated_hash,
)

ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")


def test_turtle_parses_with_version_iri() -> None:
    graph = load_ontology(ontology_path())
    assert len(graph) > 0
    from rdflib import OWL, URIRef

    ont = URIRef("https://clinical-term-kg.local/ontology/synthetic-acs")
    version = URIRef("https://clinical-term-kg.local/ontology/synthetic-acs/2026.12.0")
    assert (ont, OWL.versionIRI, version) in graph


def test_stemi_classifies_under_acs() -> None:
    stated = load_ontology(ontology_path())
    edges = classify_stemi(stated)
    assert ("stemi", "acute-coronary-syndrome") in edges
    assert ("stemi", "myocardial-infarction") in edges
    # Stated graph must not already have STEMI IS_A ACS (CQ04 negative).
    assert (CTKG["stemi"], ONTO.isA, CTKG["acute-coronary-syndrome"]) not in stated


def test_inferred_not_written_back_to_stated() -> None:
    stated = load_ontology(ontology_path())
    before = stated_hash(stated)
    inferred, report = run_entailment(stated)
    assert not report.inconsistent
    assert stated_hash(stated) == before
    assert (CTKG["stemi"], ONTO.isA, CTKG["acute-coronary-syndrome"]) in inferred
    assert (CTKG["stemi"], ONTO.isA, CTKG["acute-coronary-syndrome"]) not in stated
    assert report.checker_name == CHECKER_NAME


def test_disjointness_mutant_is_inconsistent() -> None:
    stated = load_ontology(ontology_path())
    mutant = Graph()
    mutant += stated
    # Assert chest-pain is also a Disorder — violates Finding disjoint Disorder.
    mutant.add((CTKG["chest-pain"], RDF.type, ONTO.Disorder))
    _, report = run_entailment(mutant)
    assert report.inconsistent is True
    assert report.inconsistency_reason is not None


def test_chest_pain_not_descendant_of_acs() -> None:
    stated = load_ontology(ontology_path())
    inferred, _ = run_entailment(stated)
    closure = isa_closure(inferred)
    acs_descendants = {child for child, parents in closure.items() if "acute-coronary-syndrome" in parents}
    assert "stemi" in acs_descendants or ("stemi", "acute-coronary-syndrome") in [
        (a, b) for a, parents in closure.items() for b in parents
    ]
    assert "chest-pain" not in closure.get("chest-pain", set())
    assert "acute-coronary-syndrome" not in closure.get("chest-pain", set())


def test_primitive_chest_pain_has_no_equivalent_class() -> None:
    stated = load_ontology(ontology_path())
    from rdflib import OWL

    status = list(stated.objects(CTKG["chest-pain"], ONTO.definitionStatus))
    assert any(str(s) == "primitive" for s in status)
    assert list(stated.objects(CTKG["chest-pain"], OWL.equivalentClass)) == []
