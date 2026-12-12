# ADR 0001 — Synthetic until licence

## Decision

Ship only synthetic RF2-shaped terminology under product header `synthetic-clinical-term-kg` and licence `CC0-1.0`. Reject SNOMED URIs and SCTID-shaped identifiers at import.

## Why

The Healthcare Intelligence Platform growth map forbids SNOMED CT content before a licence check. A teaching strand must still demonstrate the logical model without crossing that boundary.

## Status

Accepted.

## Consequences

A licensed edition requires a new ADR naming edition, release date, holder, and permitted use before the importer header check may change.
