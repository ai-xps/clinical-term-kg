from __future__ import annotations

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from ctkg.entailment import load_ontology, ontology_path, run_entailment
from ctkg.shacl_validate import shapes_path, validate_graph

ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")


def _expression_with_severity_only() -> Graph:
    """Post-coordinated chest-pain with severity but missing laterality."""
    g = Graph()
    g.parse(ontology_path(), format="turtle")
    expr = URIRef("https://clinical-term-kg.local/id/synthetic-acs/expr-chest-pain-severe")
    g.add((expr, RDF.type, ONTO.Finding))
    g.add((expr, ONTO.localCode, Literal("CTKG-ACS-0099")))
    g.add((expr, ONTO.definitionStatus, Literal("primitive")))
    g.add((expr, ONTO.active, Literal(True)))
    g.add((expr, ONTO.moduleId, Literal("ctkg-module-acs")))
    g.add((expr, ONTO.effectiveTime, Literal("20261211")))
    g.add((expr, ONTO.preferredTerm, Literal("Severe chest pain expression")))
    g.add((expr, ONTO.hasSeverity, CTKG["severity-severe"]))
    return g


def test_missing_laterality_fails_shacl_but_owl_does_not_assert_absence() -> None:
    data = _expression_with_severity_only()
    conforms, results = validate_graph(data)
    assert conforms is False
    assert "laterality" in results.lower() or "Post-coordinated" in results

    # Open-world: OWL/entailment does not conclude that laterality is absent.
    _, report = run_entailment(data)
    assert report.inconsistent is False
    # No triple asserting negation of hasLaterality — open world residual.
    laterality_triples = list(data.triples((None, ONTO.hasLaterality, None)))
    # The expression itself has no laterality triple; that is missing data, not a false fact.
    expr = URIRef("https://clinical-term-kg.local/id/synthetic-acs/expr-chest-pain-severe")
    assert list(data.objects(expr, ONTO.hasLaterality)) == []
    # Entailment report must not invent a "laterality absent" axiom.
    assert report.inconsistency_reason is None
    _ = shapes_path
    _ = XSD
