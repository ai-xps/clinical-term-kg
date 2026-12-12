from __future__ import annotations

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

from ctkg.entailment import load_ontology, ontology_path
from ctkg.shacl_validate import validate_graph

ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")


def test_shipped_ontology_conforms_to_concept_shape() -> None:
    data = load_ontology(ontology_path())
    conforms, results = validate_graph(data)
    assert conforms is True, results


def test_ungrouped_severity_mutant_fails_when_laterality_missing() -> None:
    """Severity without laterality fails the post-coordinated shape (CQ09 negative helper)."""
    data = load_ontology(ontology_path())
    expr = URIRef("https://clinical-term-kg.local/id/synthetic-acs/mutant-ungrouped")
    data.add((expr, RDF.type, ONTO.Finding))
    data.add((expr, ONTO.localCode, Literal("CTKG-ACS-0098")))
    data.add((expr, ONTO.definitionStatus, Literal("primitive")))
    data.add((expr, ONTO.active, Literal(True)))
    data.add((expr, ONTO.moduleId, Literal("ctkg-module-acs")))
    data.add((expr, ONTO.effectiveTime, Literal("20261211")))
    data.add((expr, ONTO.preferredTerm, Literal("Mutant")))
    data.add((expr, ONTO.hasSeverity, CTKG["severity-severe"]))
    # Intentionally no hasLaterality and severity conceptually "ungrouped".
    conforms, _ = validate_graph(data)
    assert conforms is False
