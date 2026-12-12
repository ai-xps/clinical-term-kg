"""Allowlisted SPARQL with timeout. Not mounted on the public API by default."""

from __future__ import annotations

import signal
from typing import Any

from rdflib import Graph

# Exact query templates only — no free-form client SPARQL on the public API.
ALLOWLIST: dict[str, str] = {
    "preferred_terms": """
        PREFIX onto: <https://clinical-term-kg.local/ontology/synthetic-acs#>
        SELECT ?concept ?term WHERE {
          ?concept onto:preferredTerm ?term .
          ?concept onto:active true .
        } ORDER BY ?term
    """,
    "stated_isa": """
        PREFIX onto: <https://clinical-term-kg.local/ontology/synthetic-acs#>
        SELECT ?child ?parent WHERE {
          ?child onto:isA ?parent .
        }
    """,
}

DEFAULT_TIMEOUT_SECONDS = 2


class SparqlNotAllowlisted(ValueError):
    pass


class SparqlTimeout(TimeoutError):
    pass


def _timeout_handler(signum: int, frame: Any) -> None:
    raise SparqlTimeout("SPARQL query exceeded timeout")


def run_allowlisted(
    graph: Graph,
    name: str,
    *,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> list[dict[str, str]]:
    if name not in ALLOWLIST:
        raise SparqlNotAllowlisted(f"query {name!r} is not allowlisted")
    query = ALLOWLIST[name]
    # signal.alarm is Unix-only; acceptable for this teaching service.
    old = signal.signal(signal.SIGALRM, _timeout_handler)
    signal.alarm(timeout_seconds)
    try:
        rows = []
        for record in graph.query(query):
            rows.append({str(k): str(record[k]) for k in record.labels})
        return rows
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
