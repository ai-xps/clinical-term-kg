from __future__ import annotations

import re
from dataclasses import dataclass

from ctkg.audit import AuditLog, surface_hash
from ctkg.models import (
    AMBIGUITY_MARGIN,
    FHIR_CODE_SYSTEM,
    AbstainReason,
    AuditRecord,
    Coding,
    MappingState,
    NormaliseResult,
    Qualifier,
    TerminologyRelease,
)

_NEGATION_PREFIXES = (
    r"\bno\b",
    r"\bnot\b",
    r"\bdenies\b",
    r"\bwithout\b",
    r"\babsent\b",
)
_SEVERITY = {
    "mild": ("mild", "CTKG-ACS-0110"),
    "moderate": ("moderate", "CTKG-ACS-0111"),
    "severe": ("severe", "CTKG-ACS-0112"),
}
_LATERALITY = {
    "left": ("left", "CTKG-ACS-0120"),
    "left-sided": ("left", "CTKG-ACS-0120"),
    "right": ("right", "CTKG-ACS-0121"),
    "right-sided": ("right", "CTKG-ACS-0121"),
    "bilateral": ("bilateral", "CTKG-ACS-0122"),
}
_TEMPORALITY = {
    "current": ("current", "CTKG-ACS-0130"),
    "historical": ("historical", "CTKG-ACS-0131"),
    "previous": ("historical", "CTKG-ACS-0131"),
    "prior": ("historical", "CTKG-ACS-0131"),
}
_CERTAINTY = {
    "confirmed": ("confirmed", "CTKG-ACS-0140"),
    "suspected": ("suspected", "CTKG-ACS-0141"),
    "possible": ("suspected", "CTKG-ACS-0141"),
}

# Surfaces that intentionally cannot be parsed as qualifiers.
_UNPARSED_QUALIFIER_MARKERS = ("???", "[unparsed]")


@dataclass
class _Candidate:
    concept_id: str
    score: float
    match_kind: str
    mapping_id: str | None = None


def _strip_qualifiers(surface: str) -> tuple[str, list[Qualifier], bool]:
    """Return focus text, qualifiers, and whether an unparsed marker was seen."""
    text = surface.strip()
    lower = text.lower()
    qualifiers: list[Qualifier] = []
    unparsed = any(marker in lower for marker in _UNPARSED_QUALIFIER_MARKERS)
    for marker in _UNPARSED_QUALIFIER_MARKERS:
        text = text.replace(marker, " ")
        lower = text.lower()

    negated = False
    for pattern in _NEGATION_PREFIXES:
        if re.search(pattern, lower):
            negated = True
            text = re.sub(pattern, " ", text, flags=re.IGNORECASE)
            lower = text.lower()
            break
    if negated:
        qualifiers.append(
            Qualifier(kind="negation", value="absent", value_concept_id="CTKG-ACS-0100")
        )

    for token, (value, cid) in _SEVERITY.items():
        if re.search(rf"\b{re.escape(token)}\b", lower):
            qualifiers.append(Qualifier(kind="severity", value=value, value_concept_id=cid))
            text = re.sub(rf"\b{re.escape(token)}\b", " ", text, flags=re.IGNORECASE)
            lower = text.lower()
            break

    for token, (value, cid) in _LATERALITY.items():
        if re.search(rf"\b{re.escape(token)}\b", lower):
            qualifiers.append(Qualifier(kind="laterality", value=value, value_concept_id=cid))
            text = re.sub(rf"\b{re.escape(token)}\b", " ", text, flags=re.IGNORECASE)
            lower = text.lower()
            break

    for token, (value, cid) in _TEMPORALITY.items():
        if re.search(rf"\b{re.escape(token)}\b", lower):
            qualifiers.append(Qualifier(kind="temporality", value=value, value_concept_id=cid))
            text = re.sub(rf"\b{re.escape(token)}\b", " ", text, flags=re.IGNORECASE)
            lower = text.lower()
            break

    for token, (value, cid) in _CERTAINTY.items():
        if re.search(rf"\b{re.escape(token)}\b", lower):
            qualifiers.append(Qualifier(kind="certainty", value=value, value_concept_id=cid))
            text = re.sub(rf"\b{re.escape(token)}\b", " ", text, flags=re.IGNORECASE)
            lower = text.lower()
            break

    focus = re.sub(r"\s+", " ", text).strip(" -,:;")
    return focus, qualifiers, unparsed


def _score_term(focus: str, term: str) -> float:
    f = focus.lower().strip()
    t = term.lower().strip()
    if not f or not t:
        return 0.0
    if f == t:
        return 1.0
    if f in t or t in f:
        return 0.85
    f_tokens = set(f.split())
    t_tokens = set(t.split())
    if not f_tokens or not t_tokens:
        return 0.0
    overlap = len(f_tokens & t_tokens) / len(f_tokens | t_tokens)
    return overlap


class Normaliser:
    def __init__(self, release: TerminologyRelease, audit: AuditLog | None = None) -> None:
        self.release = release
        self.audit = audit or AuditLog()

    def normalise(self, surface: str, release_id: str | None = None) -> NormaliseResult:
        rid = release_id or self.release.meta.release_id
        rule_id = "rule:normalise-v1"
        if release_id is not None and release_id != self.release.meta.release_id:
            return self._abstain(
                surface,
                rid,
                [],
                "release_check",
                AbstainReason.release_mismatch,
                rule_id,
            )

        focus, qualifiers, unparsed = _strip_qualifiers(surface)
        if unparsed:
            return self._abstain(
                surface,
                rid,
                [],
                "qualifier_parse",
                AbstainReason.qualifier_unparsed,
                rule_id,
                qualifiers,
            )

        # Pathway code exact match via accepted mappings only.
        pathway_hits = [
            m
            for m in self.release.mappings
            if m.active
            and m.state == MappingState.accepted
            and m.pathway_code.lower() == surface.strip().lower()
        ]
        if pathway_hits:
            mapping = max(pathway_hits, key=lambda m: m.reviewer_confidence)
            concept = self.release.concepts.get(mapping.concept_id)
            if concept is None:
                return self._abstain(
                    surface, rid, [], "mapping", AbstainReason.unknown_span, rule_id
                )
            if not concept.active:
                return self._abstain(
                    surface,
                    rid,
                    [concept.id],
                    "mapping",
                    AbstainReason.inactive_concept,
                    rule_id,
                    mapping_id=mapping.id,
                )
            if self._relationship_provenance_missing(concept.id):
                return self._abstain(
                    surface,
                    rid,
                    [concept.id],
                    "mapping",
                    AbstainReason.provenance_missing,
                    rule_id,
                    qualifiers,
                    mapping_id=mapping.id,
                )
            return self._match(
                surface,
                rid,
                concept.id,
                qualifiers,
                "accepted_mapping",
                rule_id,
                mapping.id,
                [concept.id],
            )

        # Non-accepted mapping for an exact pathway code → abstain.
        non_accepted = [
            m
            for m in self.release.mappings
            if m.active and m.pathway_code.lower() == surface.strip().lower()
        ]
        if non_accepted:
            return self._abstain(
                surface,
                rid,
                [m.concept_id for m in non_accepted],
                "mapping",
                AbstainReason.mapping_not_accepted,
                rule_id,
                mapping_id=non_accepted[0].id,
            )

        candidates: list[_Candidate] = []
        for desc in self.release.descriptions:
            if not desc.active or desc.acceptability == "unacceptable":
                continue
            concept = self.release.concepts.get(desc.concept_id)
            if concept is None or not concept.active:
                continue
            score = _score_term(focus, desc.term)
            if score >= 0.5:
                candidates.append(
                    _Candidate(concept_id=concept.id, score=score, match_kind="description")
                )

        # Prefer highest score per concept.
        best_by_concept: dict[str, _Candidate] = {}
        for cand in candidates:
            prev = best_by_concept.get(cand.concept_id)
            if prev is None or cand.score > prev.score:
                best_by_concept[cand.concept_id] = cand
        ranked = sorted(best_by_concept.values(), key=lambda c: c.score, reverse=True)

        if not ranked:
            return self._abstain(
                surface, rid, [], "lexical", AbstainReason.unknown_span, rule_id, qualifiers
            )

        top = ranked[0]
        if len(ranked) > 1 and abs(ranked[0].score - ranked[1].score) <= AMBIGUITY_MARGIN:
            return self._abstain(
                surface,
                rid,
                [c.concept_id for c in ranked[:3]],
                "lexical",
                AbstainReason.ambiguous_candidates,
                rule_id,
                qualifiers,
            )

        concept = self.release.concepts[top.concept_id]
        if not concept.active:
            return self._abstain(
                surface,
                rid,
                [concept.id],
                "lexical",
                AbstainReason.inactive_concept,
                rule_id,
                qualifiers,
            )
        if self._relationship_provenance_missing(concept.id):
            return self._abstain(
                surface,
                rid,
                [concept.id],
                "lexical",
                AbstainReason.provenance_missing,
                rule_id,
                qualifiers,
            )

        return self._match(
            surface,
            rid,
            concept.id,
            qualifiers,
            top.match_kind,
            rule_id,
            None,
            [c.concept_id for c in ranked[:5]],
        )

    def _relationship_provenance_missing(self, concept_id: str) -> bool:
        """Fail closed when a matched concept has graph edges without a passage.

        Concepts with no active relationships keep the current lexical match.
        Frozen HIP terminology labels include findings whose passage section is
        still null; those rows are not rewritten here.
        """
        related = [
            rel
            for rel in self.release.relationships
            if rel.active and (rel.source_id == concept_id or rel.destination_id == concept_id)
        ]
        if not related:
            return False
        return any(not rel.source_passage_id for rel in related)

    def _match(
        self,
        surface: str,
        release_id: str,
        concept_id: str,
        qualifiers: list[Qualifier],
        match_kind: str,
        rule_id: str,
        mapping_id: str | None,
        candidate_ids: list[str],
    ) -> NormaliseResult:
        concept = self.release.concepts[concept_id]
        display = self.release.preferred_term(concept_id) or concept.key
        record = AuditRecord(
            surface_hash=surface_hash(surface),
            release_id=release_id,
            candidate_ids=candidate_ids,
            match_kind=match_kind,
            selected_id=concept_id,
            qualifiers=qualifiers,
            mapping_id=mapping_id,
            abstain_reason=None,
            rule_id=rule_id,
        )
        self.audit.append(record)
        return NormaliseResult(
            outcome="matched",
            coding=Coding(
                system=FHIR_CODE_SYSTEM,
                code=concept.id,
                display=display,
                key=concept.key,
            ),
            qualifiers=qualifiers,
            abstain_reason=None,
            release_id=release_id,
            audit_rule_id=rule_id,
        )

    def _abstain(
        self,
        surface: str,
        release_id: str,
        candidate_ids: list[str],
        match_kind: str,
        reason: AbstainReason,
        rule_id: str,
        qualifiers: list[Qualifier] | None = None,
        mapping_id: str | None = None,
    ) -> NormaliseResult:
        quals = qualifiers or []
        record = AuditRecord(
            surface_hash=surface_hash(surface),
            release_id=release_id,
            candidate_ids=candidate_ids,
            match_kind=match_kind,
            selected_id=None,
            qualifiers=quals,
            mapping_id=mapping_id,
            abstain_reason=reason,
            rule_id=rule_id,
        )
        self.audit.append(record)
        return NormaliseResult(
            outcome="abstained",
            coding=None,
            qualifiers=quals,
            abstain_reason=reason,
            release_id=release_id,
            audit_rule_id=rule_id,
        )
