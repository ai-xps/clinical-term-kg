from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class MappingState(StrEnum):
    draft = "draft"
    in_review = "in_review"
    accepted = "accepted"
    rejected = "rejected"
    superseded = "superseded"


# Legal transitions for the mapping state machine.
MAPPING_TRANSITIONS: dict[MappingState, set[MappingState]] = {
    MappingState.draft: {MappingState.in_review, MappingState.rejected},
    MappingState.in_review: {
        MappingState.accepted,
        MappingState.rejected,
        MappingState.draft,
    },
    MappingState.accepted: {MappingState.superseded},
    MappingState.rejected: {MappingState.draft},
    MappingState.superseded: set(),
}


class AbstainReason(StrEnum):
    unknown_span = "unknown_span"
    ambiguous_candidates = "ambiguous_candidates"
    inactive_concept = "inactive_concept"
    mapping_not_accepted = "mapping_not_accepted"
    qualifier_unparsed = "qualifier_unparsed"
    provenance_missing = "provenance_missing"
    release_mismatch = "release_mismatch"


# Fixed before held-out runs (ADR 0006).
AMBIGUITY_MARGIN = 0.05

FHIR_CODE_SYSTEM = "https://clinical-term-kg.local/fhir/CodeSystem/synthetic-acs"
CONCEPT_IRI_PREFIX = "https://clinical-term-kg.local/id/synthetic-acs/"
PRODUCT_HEADER = "synthetic-clinical-term-kg"
REQUIRED_LICENCE = "CC0-1.0"
MODULE_ID = "ctkg-module-acs"

# SCTID pattern: 6–18 digits, no CTKG- prefix.
SCTID_PATTERN = r"^[0-9]{6,18}$"
SNOMED_URI_MARKER = "http://snomed.info/sct"


class ReleaseMeta(BaseModel):
    product: str
    release_id: str
    version: str
    kind: Literal["snapshot", "delta"]
    effective_time: str
    module_id: str
    licence: str
    status: str
    supersedes: str | None = None
    base_snapshot: str | None = None
    ontology_version_iri: str
    fhir_code_system: str
    description: str


class Concept(BaseModel):
    id: str
    key: str
    effective_time: str
    active: bool
    module_id: str
    definition_status: Literal["primitive", "sufficiently_defined"]
    iri: str = ""

    def model_post_init(self, __context: Any) -> None:
        if not self.iri:
            object.__setattr__(self, "iri", f"{CONCEPT_IRI_PREFIX}{self.key}")


class Description(BaseModel):
    id: str
    concept_id: str
    language_code: str
    type: Literal["fsn", "synonym"]
    term: str
    case_significance: str
    active: bool
    effective_time: str
    acceptability: Literal["preferred", "acceptable", "unacceptable"] | None = None


class Relationship(BaseModel):
    id: str
    source_id: str
    type_id: str
    destination_id: str
    relationship_group: int
    characteristic_type: Literal["stated", "inferred"]
    active: bool
    effective_time: str
    source_passage_id: str


class Association(BaseModel):
    id: str
    referenced_component_id: str
    target_component_id: str
    association_type: str
    active: bool
    effective_time: str


class Mapping(BaseModel):
    id: str
    pathway_code: str
    concept_id: str
    reviewer_confidence: float = Field(ge=0.0, le=1.0)
    state: MappingState
    role_id: str
    active: bool
    effective_time: str


class Qualifier(BaseModel):
    kind: Literal["negation", "temporality", "severity", "certainty", "laterality"]
    value: str
    value_concept_id: str | None = None


class Coding(BaseModel):
    system: str = FHIR_CODE_SYSTEM
    code: str
    display: str
    key: str


class NormaliseResult(BaseModel):
    outcome: Literal["matched", "abstained"]
    coding: Coding | None = None
    qualifiers: list[Qualifier] = Field(default_factory=list)
    abstain_reason: AbstainReason | None = None
    release_id: str
    audit_rule_id: str
    safety: dict[str, Any] = Field(
        default_factory=lambda: {
            "clinical_use": False,
            "validation": "not_clinically_validated",
        }
    )


class AuditRecord(BaseModel):
    surface_hash: str
    release_id: str
    candidate_ids: list[str]
    match_kind: str
    selected_id: str | None
    qualifiers: list[Qualifier]
    mapping_id: str | None
    abstain_reason: AbstainReason | None
    rule_id: str


class TerminologyRelease(BaseModel):
    meta: ReleaseMeta
    concepts: dict[str, Concept]
    descriptions: list[Description]
    relationships: list[Relationship]
    associations: list[Association]
    mappings: list[Mapping]

    def active_concepts(self) -> dict[str, Concept]:
        return {cid: c for cid, c in self.concepts.items() if c.active}

    def preferred_term(self, concept_id: str) -> str | None:
        for d in self.descriptions:
            if (
                d.concept_id == concept_id
                and d.active
                and d.type == "synonym"
                and d.acceptability == "preferred"
            ):
                return d.term
        for d in self.descriptions:
            if d.concept_id == concept_id and d.active and d.type == "fsn" and d.acceptability == "preferred":
                return d.term
        return None

    def display_synonyms(self, concept_id: str) -> list[str]:
        """Preferred and acceptable synonyms only (CQ01 negative case)."""
        out: list[str] = []
        for d in self.descriptions:
            if (
                d.concept_id == concept_id
                and d.active
                and d.type == "synonym"
                and d.acceptability in {"preferred", "acceptable"}
            ):
                out.append(d.term)
        return out
