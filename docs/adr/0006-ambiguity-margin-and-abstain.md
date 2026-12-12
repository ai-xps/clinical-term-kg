# ADR 0006 — Ambiguity margin and abstain enum

## Decision

Normalisation returns either a selected coding plus qualifiers, or one of:

`unknown_span`, `ambiguous_candidates`, `inactive_concept`, `mapping_not_accepted`, `qualifier_unparsed`, `provenance_missing`, `release_mismatch`.

Ambiguity rule: if the top two lexical/mapping candidates have scores within **0.05** of each other, return `ambiguous_candidates` rather than a silent top-1. The margin is fixed before any held-out run.

The platform `clinical_boundary` gate remains separate and fires before retrieval.

## Why

Silent top-1 on near-ties hides uncertainty. A closed enum makes abstention auditable and testable.

## Status

Accepted.
