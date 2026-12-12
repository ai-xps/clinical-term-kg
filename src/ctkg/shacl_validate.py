from __future__ import annotations

from pathlib import Path

from pyshacl import validate
from rdflib import Graph


def shapes_path() -> Path:
    return Path(__file__).resolve().parents[2] / "ontology" / "shapes.shacl.ttl"


def validate_graph(data_graph: Graph, shapes_graph: Graph | None = None) -> tuple[bool, str]:
    shapes = shapes_graph or Graph().parse(shapes_path(), format="turtle")
    conforms, _, results_text = validate(
        data_graph,
        shacl_graph=shapes,
        inference="rdfs",
        abort_on_first=False,
        meta_shacl=False,
        advanced=True,
        inplace=False,
    )
    return bool(conforms), str(results_text)
