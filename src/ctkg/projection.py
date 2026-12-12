from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ctkg.entailment import run_entailment
from ctkg.models import TerminologyRelease

# Attribute type ids → relationship type names for the projection.
_TYPE_NAMES = {
    "CTKG-ACS-0300": "IS_A",
    "CTKG-ACS-0301": "FINDING_SITE",
    "CTKG-ACS-0302": "ASSOCIATED_MORPHOLOGY",
    "CTKG-ACS-0303": "CLINICAL_COURSE",
    "CTKG-ACS-0304": "HAS_SEVERITY",
    "CTKG-ACS-0305": "HAS_LATERALITY",
}

SCHEMA_VERSION = "1.0.0"


def build_projection(
    release: TerminologyRelease,
    *,
    inferred_isa: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    concepts = []
    for concept in release.concepts.values():
        preferred = release.preferred_term(concept.id) or concept.key
        synonyms = release.display_synonyms(concept.id)
        concepts.append(
            {
                "concept_id": f"concept:{concept.key}",
                "key": concept.key,
                "preferred_label": preferred,
                "synonyms": synonyms,
                "active": concept.active,
                "definition_status": concept.definition_status,
                "iri": concept.iri,
                "local_code": concept.id,
                "vocabulary": "synthetic-acs",
                "vocabulary_version": release.meta.version,
                "terminology_code": concept.id,
            }
        )

    relationships = []
    for rel in release.relationships:
        if not rel.source_passage_id:
            # Provenance rule: drop edges without passage id.
            continue
        relationships.append(
            {
                "relationship_id": rel.id,
                "source_id": rel.source_id,
                "type": _TYPE_NAMES.get(rel.type_id, rel.type_id),
                "destination_id": rel.destination_id,
                "relationship_group": rel.relationship_group,
                "characteristic_type": rel.characteristic_type,
                "active": rel.active,
                "source_passage_id": rel.source_passage_id,
                "validation_status": "hand_verified"
                if rel.characteristic_type == "stated"
                else "inferred_teaching",
            }
        )

    # Add inferred IS_A with provenance pointing at the STEMI definition passage.
    for child_key, parent_key in inferred_isa or []:
        child = next((c for c in release.concepts.values() if c.key == child_key), None)
        parent = next((c for c in release.concepts.values() if c.key == parent_key), None)
        if child is None or parent is None:
            continue
        relationships.append(
            {
                "relationship_id": f"INF-ISA-{child.id}-{parent.id}",
                "source_id": child.id,
                "type": "IS_A",
                "destination_id": parent.id,
                "relationship_group": 0,
                "characteristic_type": "inferred",
                "active": child.active and parent.active,
                "source_passage_id": "passage:northmere-acs-chest-pain#stemi-definition",
                "validation_status": "inferred_teaching",
            }
        )

    mappings = [
        {
            "mapping_id": m.id,
            "pathway_code": m.pathway_code,
            "concept_id": m.concept_id,
            "state": m.state.value,
            "reviewer_confidence": m.reviewer_confidence,
            "active": m.active,
        }
        for m in release.mappings
    ]

    associations = [
        {
            "association_id": a.id,
            "referenced_component_id": a.referenced_component_id,
            "target_component_id": a.target_component_id,
            "association_type": a.association_type,
            "active": a.active,
        }
        for a in release.associations
    ]

    return {
        "schema_version": SCHEMA_VERSION,
        "release": {
            "release_id": release.meta.release_id,
            "version": release.meta.version,
            "effective_time": release.meta.effective_time,
            "licence": release.meta.licence,
            "module_id": release.meta.module_id,
            "ontology_version_iri": release.meta.ontology_version_iri,
            "fhir_code_system": release.meta.fhir_code_system,
        },
        "concepts": concepts,
        "relationships": relationships,
        "mappings": mappings,
        "associations": associations,
        "inferred_isa": [
            {"source_key": a, "destination_key": b} for a, b in (inferred_isa or [])
        ],
        "safety": {
            "clinical_use": False,
            "validation": "not_clinically_validated",
        },
    }


def validate_projection(projection: dict[str, Any], schema_path: Path) -> None:
    import jsonschema

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.validate(instance=projection, schema=schema)


def write_projection(
    release: TerminologyRelease,
    out_path: Path,
    *,
    ontology_path: Path,
    schema_path: Path,
) -> dict[str, Any]:
    from ctkg.entailment import load_ontology

    stated = load_ontology(ontology_path)
    inferred, report = run_entailment(stated)
    if report.inconsistent:
        raise ValueError(f"cannot project inconsistent ontology: {report.inconsistency_reason}")
    # Prefer STEMI classification edges for the projection inferred list.
    inferred_isa = [
        (a, b)
        for a, b in report.inferred_isa
        if a == "stemi" and b in {"myocardial-infarction", "acute-coronary-syndrome"}
    ]
    projection = build_projection(release, inferred_isa=inferred_isa)
    validate_projection(projection, schema_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(projection, indent=2) + "\n", encoding="utf-8")
    # Silence unused inferred graph warning in some linters.
    _ = inferred
    return projection


def schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "schemas" / "hip_projection.schema.json"


def default_out_path() -> Path:
    return (
        Path(__file__).resolve().parents[2]
        / "data"
        / "projections"
        / "synthetic-acs-2026.12.1.json"
    )
