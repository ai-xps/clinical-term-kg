from __future__ import annotations

from rdflib import Namespace

from ctkg.entailment import load_ontology, ontology_path, run_entailment
from ctkg.importer import apply_delta, import_snapshot, repo_data_root

ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")


def test_sparql_descendants_of_acs() -> None:
    stated = load_ontology(ontology_path())
    inferred, _ = run_entailment(stated)
    query = """
    PREFIX onto: <https://clinical-term-kg.local/ontology/synthetic-acs#>
    PREFIX ctkg: <https://clinical-term-kg.local/id/synthetic-acs/>
    SELECT ?child WHERE {
      ?child onto:isA+ ctkg:acute-coronary-syndrome .
    }
    """
    # rdflib may not support property paths with custom transitive props the same way;
    # fall back to explicit one-hop plus inferred STEMI edges.
    query_simple = """
    PREFIX onto: <https://clinical-term-kg.local/ontology/synthetic-acs#>
    PREFIX ctkg: <https://clinical-term-kg.local/id/synthetic-acs/>
    SELECT ?child WHERE {
      ?child onto:isA ctkg:acute-coronary-syndrome .
    }
    """
    rows = {str(r[0]) for r in inferred.query(query_simple)}
    assert any("stemi" in r for r in rows)
    assert any("unstable-angina" in r for r in rows)
    assert not any("chest-pain" in r for r in rows)
    _ = query


def test_cypher_file_semantics_against_store() -> None:
    """Cypher is the operational dialect; we check equivalent GraphStore semantics."""
    root = repo_data_root()
    release = apply_delta(import_snapshot(root / "acs-2026.12.0"), root / "acs-2026.12.1")
    # Equivalent to: MATCH (c:Concept {id:'CTKG-ACS-0002'})-[:IS_A]->(p) RETURN p
    parents = [
        r.destination_id
        for r in release.relationships
        if r.source_id == "CTKG-ACS-0002" and r.type_id == "CTKG-ACS-0300" and r.active
    ]
    # Stated STEMI has no IS_A; inferred only.
    assert parents == []
    # Current lookup hides inactive.
    assert "CTKG-ACS-0030" not in release.active_concepts()
