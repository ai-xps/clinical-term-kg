# ADR 0004 — Axioms are not probabilities

## Decision

Ontology subclass axioms and clinical semantic relationships are not conditional probabilities. Mapping `reviewer_confidence` is a review ordering field in [0, 1], not a calibrated probability, and is never read by the Bayesian evidence network.

## Why

Merging description-logic subsumption with probabilistic dependency would misrepresent both models and violate the platform rule that the teaching posterior does not choose the quote.

## Status

Accepted.
