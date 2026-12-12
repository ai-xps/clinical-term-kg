from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from ctkg.models import (
    MODULE_ID,
    PRODUCT_HEADER,
    REQUIRED_LICENCE,
    SCTID_PATTERN,
    SNOMED_URI_MARKER,
    Association,
    Concept,
    Description,
    Mapping,
    MappingState,
    Relationship,
    ReleaseMeta,
    TerminologyRelease,
)

_SCTID_RE = re.compile(SCTID_PATTERN)


class LicenceGateError(ValueError):
    """Raised when a release header or identifier violates the licence gate."""


def _read_tsv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return [dict(row) for row in reader]


def _reject_snomed_tokens(*values: str) -> None:
    for value in values:
        if not value:
            continue
        if SNOMED_URI_MARKER in value:
            raise LicenceGateError(f"SNOMED URI forbidden: {value}")
        token = value.strip()
        if _SCTID_RE.match(token) and not token.startswith("CTKG-"):
            raise LicenceGateError(f"SCTID-shaped identifier forbidden: {token}")


def _validate_meta(meta: ReleaseMeta) -> None:
    if meta.product != PRODUCT_HEADER:
        raise LicenceGateError(f"product must be {PRODUCT_HEADER!r}, got {meta.product!r}")
    if meta.licence != REQUIRED_LICENCE:
        raise LicenceGateError(f"licence must be {REQUIRED_LICENCE!r}, got {meta.licence!r}")
    if meta.module_id != MODULE_ID:
        raise LicenceGateError(f"module_id must be {MODULE_ID!r}, got {meta.module_id!r}")
    _reject_snomed_tokens(meta.fhir_code_system, meta.ontology_version_iri)


def load_release_meta(path: Path) -> ReleaseMeta:
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = ReleaseMeta.model_validate(data)
    _validate_meta(meta)
    return meta


def _load_concepts(rows: list[dict[str, str]]) -> dict[str, Concept]:
    concepts: dict[str, Concept] = {}
    for row in rows:
        _reject_snomed_tokens(row["id"], row.get("key", ""))
        concept = Concept(
            id=row["id"],
            key=row["key"],
            effective_time=row["effectiveTime"],
            active=row["active"] == "1",
            module_id=row["moduleId"],
            definition_status=row["definitionStatus"],  # type: ignore[arg-type]
        )
        concepts[concept.id] = concept
    return concepts


def _load_descriptions(
    rows: list[dict[str, str]],
    language_rows: list[dict[str, str]],
) -> list[Description]:
    acceptability = {
        r["referencedComponentId"]: r["acceptability"]
        for r in language_rows
        if r.get("active", "1") == "1"
    }
    # Also keep inactive language rows for history — prefer active when both exist.
    for r in language_rows:
        if r["referencedComponentId"] not in acceptability:
            acceptability[r["referencedComponentId"]] = r["acceptability"]

    descriptions: list[Description] = []
    for row in rows:
        _reject_snomed_tokens(row["id"], row["conceptId"])
        if row.get("source", "") == "snomed-release":
            raise LicenceGateError("description marked as copied from a SNOMED release")
        descriptions.append(
            Description(
                id=row["id"],
                concept_id=row["conceptId"],
                language_code=row["languageCode"],
                type=row["type"],  # type: ignore[arg-type]
                term=row["term"],
                case_significance=row["caseSignificance"],
                active=row["active"] == "1",
                effective_time=row["effectiveTime"],
                acceptability=acceptability.get(row["id"]),  # type: ignore[arg-type]
            )
        )
    return descriptions


def _load_relationships(rows: list[dict[str, str]]) -> list[Relationship]:
    out: list[Relationship] = []
    for row in rows:
        _reject_snomed_tokens(row["id"], row["sourceId"], row["typeId"], row["destinationId"])
        passage = row.get("source_passage_id", "")
        out.append(
            Relationship(
                id=row["id"],
                source_id=row["sourceId"],
                type_id=row["typeId"],
                destination_id=row["destinationId"],
                relationship_group=int(row["relationshipGroup"]),
                characteristic_type=row["characteristicType"],  # type: ignore[arg-type]
                active=row["active"] == "1",
                effective_time=row["effectiveTime"],
                source_passage_id=passage,
            )
        )
    return out


def _load_associations(rows: list[dict[str, str]]) -> list[Association]:
    out: list[Association] = []
    for row in rows:
        if not row.get("id"):
            continue
        _reject_snomed_tokens(
            row["id"],
            row["referencedComponentId"],
            row["targetComponentId"],
        )
        out.append(
            Association(
                id=row["id"],
                referenced_component_id=row["referencedComponentId"],
                target_component_id=row["targetComponentId"],
                association_type=row["associationType"],
                active=row["active"] == "1",
                effective_time=row["effectiveTime"],
            )
        )
    return out


def _load_mappings(rows: list[dict[str, str]]) -> list[Mapping]:
    out: list[Mapping] = []
    for row in rows:
        _reject_snomed_tokens(row["id"], row["conceptId"], row["pathwayCode"])
        out.append(
            Mapping(
                id=row["id"],
                pathway_code=row["pathwayCode"],
                concept_id=row["conceptId"],
                reviewer_confidence=float(row["reviewer_confidence"]),
                state=MappingState(row["state"]),
                role_id=row["role_id"],
                active=row["active"] == "1",
                effective_time=row["effectiveTime"],
            )
        )
    return out


def import_snapshot(directory: Path) -> TerminologyRelease:
    """Load a snapshot release directory."""
    meta = load_release_meta(directory / "release.json")
    if meta.kind != "snapshot":
        raise ValueError(f"expected snapshot, got {meta.kind}")
    return TerminologyRelease(
        meta=meta,
        concepts=_load_concepts(_read_tsv(directory / "concepts.tsv")),
        descriptions=_load_descriptions(
            _read_tsv(directory / "descriptions.tsv"),
            _read_tsv(directory / "language_refset.tsv"),
        ),
        relationships=_load_relationships(_read_tsv(directory / "relationships.tsv")),
        associations=_load_associations(_read_tsv(directory / "association_refset.tsv")),
        mappings=_load_mappings(_read_tsv(directory / "mappings.tsv")),
    )


def _apply_concept_delta(
    concepts: dict[str, Concept],
    rows: list[dict[str, str]],
) -> None:
    for row in rows:
        _reject_snomed_tokens(row["id"], row.get("key", ""))
        concepts[row["id"]] = Concept(
            id=row["id"],
            key=row["key"],
            effective_time=row["effectiveTime"],
            active=row["active"] == "1",
            module_id=row["moduleId"],
            definition_status=row["definitionStatus"],  # type: ignore[arg-type]
        )


def _upsert_by_id(items: list, new_items: list, id_attr: str = "id") -> list:
    by_id = {getattr(item, id_attr): item for item in items}
    for item in new_items:
        by_id[getattr(item, id_attr)] = item
    return list(by_id.values())


def apply_delta(base: TerminologyRelease, delta_directory: Path) -> TerminologyRelease:
    """Apply a delta directory onto a snapshot, returning a new release."""
    meta = load_release_meta(delta_directory / "release.json")
    if meta.kind != "delta":
        raise ValueError(f"expected delta, got {meta.kind}")
    if meta.base_snapshot and meta.base_snapshot != base.meta.release_id:
        raise ValueError(
            f"delta base_snapshot {meta.base_snapshot} does not match {base.meta.release_id}"
        )

    concepts = dict(base.concepts)
    _apply_concept_delta(concepts, _read_tsv(delta_directory / "concepts.tsv"))

    descriptions = _upsert_by_id(
        base.descriptions,
        _load_descriptions(
            _read_tsv(delta_directory / "descriptions.tsv"),
            _read_tsv(delta_directory / "language_refset.tsv"),
        ),
    )
    # Re-apply language acceptability from delta language rows onto matching descriptions.
    lang_rows = _read_tsv(delta_directory / "language_refset.tsv")
    lang_acc = {r["referencedComponentId"]: (r["acceptability"], r["active"] == "1") for r in lang_rows}
    updated_descriptions: list[Description] = []
    for d in descriptions:
        if d.id in lang_acc:
            acc, active = lang_acc[d.id]
            updated_descriptions.append(
                d.model_copy(update={"acceptability": acc, "active": active and d.active})
            )
        else:
            updated_descriptions.append(d)

    relationships = _upsert_by_id(
        base.relationships,
        _load_relationships(_read_tsv(delta_directory / "relationships.tsv")),
    )
    associations = _upsert_by_id(
        base.associations,
        _load_associations(_read_tsv(delta_directory / "association_refset.tsv")),
    )
    mappings = _upsert_by_id(
        base.mappings,
        _load_mappings(_read_tsv(delta_directory / "mappings.tsv")),
    )

    return TerminologyRelease(
        meta=meta,
        concepts=concepts,
        descriptions=updated_descriptions,
        relationships=relationships,
        associations=associations,
        mappings=mappings,
    )


def import_current(data_root: Path) -> TerminologyRelease:
    """Load snapshot then apply latest delta under data/synthetic/."""
    snapshot_dir = data_root / "acs-2026.12.0"
    delta_dir = data_root / "acs-2026.12.1"
    snapshot = import_snapshot(snapshot_dir)
    return apply_delta(snapshot, delta_dir)


def repo_data_root() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "synthetic"
