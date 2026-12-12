from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

ONTO = Namespace("https://clinical-term-kg.local/ontology/synthetic-acs#")
CTKG = Namespace("https://clinical-term-kg.local/id/synthetic-acs/")

CHECKER_NAME = "ctkg-entailment-lite"
CHECKER_VERSION = "0.1.0"

# Teaching rules the lite checker covers (documented residual: not OWL 2 DL complete).
COVERED_INFERENCES = [
    "transitive_isa_closure",
    "sufficiently_defined_stemi_subclass_of_acs",
    "disjoint_finding_disorder_inconsistency",
]


@dataclass
class EntailmentReport:
    checker_name: str
    checker_version: str
    stated_graph_hash: str
    timestamp: str
    inferred_isa: list[tuple[str, str]] = field(default_factory=list)
    inconsistent: bool = False
    inconsistency_reason: str | None = None
    covered_inferences: list[str] = field(default_factory=lambda: list(COVERED_INFERENCES))
    not_covered: list[str] = field(
        default_factory=lambda: [
            "full_owl2_dl_classification",
            "property_chain_reasoning",
            "datatype_facet_reasoning",
        ]
    )


def load_ontology(path: Path) -> Graph:
    graph = Graph()
    graph.parse(path, format="turtle")
    return graph


def stated_hash(graph: Graph) -> str:
    data = graph.serialize(format="nt")
    if isinstance(data, bytes):
        data = data.decode("utf-8")
    lines = sorted(line for line in data.splitlines() if line.strip())
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _local_name(uri: URIRef) -> str:
    text = str(uri)
    if "#" in text:
        return text.rsplit("#", 1)[-1]
    return text.rsplit("/", 1)[-1]


def isa_closure(graph: Graph) -> dict[str, set[str]]:
    """Direct and transitive onto:isA plus rdfs:subClassOf between individuals/classes we care about."""
    parents: dict[str, set[str]] = {}
    for s, _, o in graph.triples((None, ONTO.isA, None)):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            parents.setdefault(_local_name(s), set()).add(_local_name(o))
    # Fixed-point transitive closure.
    changed = True
    while changed:
        changed = False
        for child, pars in list(parents.items()):
            extra: set[str] = set()
            for p in pars:
                extra |= parents.get(p, set())
            before = len(pars)
            pars |= extra
            if len(pars) != before:
                changed = True
    return parents


def check_disjoint_violation(graph: Graph) -> str | None:
    """Return a reason if any individual is typed as both Finding and Disorder."""
    findings = {s for s, _, _ in graph.triples((None, RDF.type, ONTO.Finding))}
    disorders = {s for s, _, _ in graph.triples((None, RDF.type, ONTO.Disorder))}
    both = findings & disorders
    if both:
        names = ", ".join(sorted(_local_name(u) for u in both if isinstance(u, URIRef)))
        return f"Finding disjoint Disorder violated by: {names}"
    # Also check owl:disjointWith axiom presence (documentation).
    if (ONTO.Finding, OWL.disjointWith, ONTO.Disorder) not in graph and (
        ONTO.Disorder,
        OWL.disjointWith,
        ONTO.Finding,
    ) not in graph:
        return None
    return None


def classify_stemi(graph: Graph) -> list[tuple[str, str]]:
    """
    Teaching rule: sufficiently defined STEMI with infarction morphology,
    ST elevation, myocardium site, and acute course is inferred under ACS and MI.

    This is an explicit rule, not a complete DL classifier.
    """
    stemi = CTKG["stemi"]
    required = [
        (ONTO.associatedMorphology, CTKG["infarction-morphology"]),
        (ONTO.associatedMorphology, CTKG["st-elevation"]),
        (ONTO.findingSite, CTKG["myocardium"]),
        (ONTO.clinicalCourse, CTKG["course-acute"]),
    ]
    if (stemi, RDF.type, ONTO.Disorder) not in graph:
        return []
    for prop, obj in required:
        if (stemi, prop, obj) not in graph:
            return []
    # Inferred IS_A edges (not present as onto:isA in the stated graph for STEMI→ACS).
    inferred = [
        ("stemi", "myocardial-infarction"),
        ("stemi", "acute-coronary-syndrome"),
    ]
    return inferred


def run_entailment(stated: Graph) -> tuple[Graph, EntailmentReport]:
    report = EntailmentReport(
        checker_name=CHECKER_NAME,
        checker_version=CHECKER_VERSION,
        stated_graph_hash=stated_hash(stated),
        timestamp=datetime.now(UTC).isoformat(),
    )
    reason = check_disjoint_violation(stated)
    if reason:
        report.inconsistent = True
        report.inconsistency_reason = reason
        return Graph(), report

    inferred = Graph()
    inferred += stated
    inferred_edges = classify_stemi(stated)
    for child, parent in inferred_edges:
        inferred.add((CTKG[child], ONTO.isA, CTKG[parent]))
        inferred.add((CTKG[child], RDFS.subClassOf, CTKG[parent]))
        report.inferred_isa.append((child, parent))

    # Materialise transitive closure of onto:isA as additional inferred triples
    # without mutating the caller's stated graph object.
    closure = isa_closure(inferred)
    for child, parents in closure.items():
        for parent in parents:
            triple = (CTKG[child], ONTO.isA, CTKG[parent])
            if triple not in stated:
                inferred.add(triple)
                if (child, parent) not in report.inferred_isa:
                    report.inferred_isa.append((child, parent))

    return inferred, report


def ontology_path() -> Path:
    return Path(__file__).resolve().parents[2] / "ontology" / "clinical-term-kg.ttl"
