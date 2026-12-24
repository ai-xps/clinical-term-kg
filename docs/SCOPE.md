# Scope

## In scope

- Synthetic acute chest-pain terminology slice (~35 concepts).
- Disorders: acute coronary syndrome, STEMI, NSTEMI, unstable angina.
- Findings and symptoms: chest pain, radiation to the arm, dyspnoea, diaphoresis.
- Observables: electrocardiogram, troponin.
- Qualifier values: negation, temporality, severity, certainty, laterality.
- Two releases: snapshot `synthetic-acs-2026.12.0` and delta `synthetic-acs-2026.12.1`.
- OWL 2 Turtle ontology, SHACL shapes, property-graph projection.
- Closed FastAPI: concept lookup, normalisation, release metadata.
- Projection into the Healthcare Intelligence Platform beside existing Northmere claim paths.
- Frozen evaluation against lexical and vector baselines without changing fusion.

## Out of scope

- Licensed SNOMED CT content, SCTIDs, or `http://snomed.info/sct` URIs in this public tree. A local licensed copy, if present, stays outside the repository under ADR 0007.
- Patient data, Patient FHIR resources, or identifiable clinical notes.
- Causal `CAUSES` edges.
- Procedure, substance, or organism axes.
- Full Expression Constraint Language parser (February backlog: bounded grammar only).
- Public arbitrary SPARQL endpoint (February backlog after threat note).
- Changing the published text-RAG baseline fusion or quoted answer.
- Feeding ontology axioms or mapping confidence into the Bayesian evidence network.
- Clinical validation or care deployment.

## Assumptions

- A fictional guidance passage can serve as provenance without becoming a clinical guideline.
- One module (`ctkg-module-acs`) and two releases are enough to teach lifecycle rules.
- A small entailment checker is enough for CI; HermiT remains optional and separately reported.
- A role-id mapping review workflow is teaching governance, not clinical sign-off.

## Non-claims

- Not clinically validated. Not for patient care.
- Not a SNOMED CT edition or RF2 conformance suite.
- Not an OWL 2 DL completeness result.
- Not a claim that graph retrieval beats text RAG on the published baseline.
