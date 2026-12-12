from __future__ import annotations

import pytest

from ctkg.entailment import load_ontology, ontology_path
from ctkg.sparql_safe import SparqlNotAllowlisted, run_allowlisted


def test_allowlisted_preferred_terms() -> None:
    graph = load_ontology(ontology_path())
    rows = run_allowlisted(graph, "preferred_terms")
    assert rows
    assert any("STEMI" in r.get("term", "") or "elevation" in r.get("term", "").lower() for r in rows)


def test_rejects_unknown_query() -> None:
    graph = load_ontology(ontology_path())
    with pytest.raises(SparqlNotAllowlisted):
        run_allowlisted(graph, "DROP_ALL")
