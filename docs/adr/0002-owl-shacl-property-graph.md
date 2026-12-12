# ADR 0002 — OWL, SHACL, and property graph have different jobs

## Decision

- OWL answers what follows (open world, entailment).
- SHACL answers whether a record is complete (closed shapes).
- The property-graph projection answers operational walks for the platform.

One required test shows missing laterality fails SHACL while OWL does not conclude that laterality is absent.

## Why

Treating the three formalisms as interchangeable hides open-world behaviour and encourages writing inferred edges back into stated snapshots.

## Status

Accepted.
