# ADR 0005 — Terminology paths do not change the text decision

## Decision

`TerminologyPath` is returned beside existing hand-verified claim paths when graph retrieval is enabled. Terminology hits do not enter reciprocal rank fusion and do not choose the quoted answer. The clinical demo gate still fires before retrieval.

## Why

The published text-RAG baseline must remain meaningful. Allowing terminology to alter fusion would require a separate ADR and a new freeze of the baseline report.

## Status

Accepted.
