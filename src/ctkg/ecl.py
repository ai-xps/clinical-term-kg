"""Bounded ECL grammar (February backlog item 1).

Supports:
- descendant-or-self: << CODE
- self: CODE
- memberOf: ^ refsetId
- conjunction: A AND B
- one attribute refinement: FOCUS : ATTR = VALUE

Does not expose a public API endpoint that accepts arbitrary ECL until
threat controls are also enabled for SPARQL.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ctkg.models import MappingState, TerminologyRelease

_CODE = r"CTKG-ACS-\d{4}"
_DESCENDANT = re.compile(rf"^\s*<<\s*({_CODE})\s*$")
_SELF = re.compile(rf"^\s*({_CODE})\s*$")
_MEMBER = re.compile(rf"^\s*\^\s*([A-Za-z0-9_-]+)\s*$")
_REFINE = re.compile(
    rf"^\s*({_CODE})\s*:\s*({_CODE})\s*=\s*({_CODE})\s*$"
)
_AND = re.compile(r"\s+AND\s+", re.IGNORECASE)


@dataclass
class EclResult:
    expression: str
    concept_ids: list[str]
    status: str = "ok"


class EclError(ValueError):
    pass


def _descendants_or_self(release: TerminologyRelease, root: str) -> set[str]:
    children: dict[str, set[str]] = {}
    for rel in release.relationships:
        if not rel.active or rel.type_id != "CTKG-ACS-0300":
            continue
        children.setdefault(rel.destination_id, set()).add(rel.source_id)
    # Include inferred STEMI → ACS from projection semantics: sufficiently defined
    # STEMI is treated as under MI and ACS for bounded ECL teaching.
    if "CTKG-ACS-0002" in release.concepts:
        children.setdefault("CTKG-ACS-0005", set()).add("CTKG-ACS-0002")
        children.setdefault("CTKG-ACS-0001", set()).add("CTKG-ACS-0002")
    out = {root}
    stack = [root]
    while stack:
        cur = stack.pop()
        for child in children.get(cur, set()):
            if child not in out:
                out.add(child)
                stack.append(child)
    return out


def _eval_atom(release: TerminologyRelease, atom: str) -> set[str]:
    atom = atom.strip()
    m = _DESCENDANT.match(atom)
    if m:
        return _descendants_or_self(release, m.group(1))
    m = _REFINE.match(atom)
    if m:
        focus, attr, value = m.group(1), m.group(2), m.group(3)
        hits = set()
        for rel in release.relationships:
            if (
                rel.active
                and rel.source_id == focus
                and rel.type_id == attr
                and rel.destination_id == value
            ):
                hits.add(focus)
        return hits
    m = _MEMBER.match(atom)
    if m:
        refset = m.group(1)
        # Language refset: return concept ids with preferred/acceptable descriptions.
        if refset == "ctkg-lang-en-gb":
            return {
                d.concept_id
                for d in release.descriptions
                if d.active and d.acceptability in {"preferred", "acceptable"}
            }
        # Mapping pathway codes are not a SNOMED refset; teaching stand-in.
        if refset == "ctkg-accepted-mappings":
            return {
                m.concept_id
                for m in release.mappings
                if m.active and m.state == MappingState.accepted
            }
        return set()
    m = _SELF.match(atom)
    if m:
        code = m.group(1)
        return {code} if code in release.concepts else set()
    raise EclError(f"unsupported or invalid ECL atom: {atom!r}")


def evaluate_ecl(release: TerminologyRelease, expression: str) -> EclResult:
    """Evaluate a bounded ECL expression against a release."""
    text = expression.strip()
    if not text or text.startswith("#"):
        raise EclError("empty ECL expression")
    # Strip comment lines.
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    text = " ".join(lines).strip()
    parts = _AND.split(text)
    sets = [_eval_atom(release, part) for part in parts]
    result = sets[0]
    for s in sets[1:]:
        result &= s
    # Active-only for current lookup semantics.
    active = {cid for cid in result if release.concepts.get(cid) and release.concepts[cid].active}
    return EclResult(expression=text, concept_ids=sorted(active))
