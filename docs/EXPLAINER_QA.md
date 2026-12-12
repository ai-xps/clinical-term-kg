# Explainer Q&A — clinical_term_KG

**One line:** Synthetic ACS terminology authority that projects into the Healthcare Intelligence Platform.

**Not clinically validated. No SNOMED CT. No patient data.**

## Foundations

### Q1. What is this repository?

The terminology authority for Segment 1. It holds concepts, descriptions, relationships, qualifiers, mappings, validation, and normalisation for a synthetic acute-coronary-syndrome slice.

### Q2. What is it not?

Not a SNOMED CT edition, not a clinical decision support system, not a second RAG application, not a Bayesian network.

### Q3. How does it connect to healthcare_intel_platform?

Through a schema-validated JSON projection. The platform loads `TerminologyPath` beside Northmere claim paths. Neither package imports the other.

### Q4. What is the licence gate?

Until an ADR names a licensed edition, the importer requires product `synthetic-clinical-term-kg` and licence `CC0-1.0`, and rejects SNOMED URIs and SCTID-shaped identifiers.

### Q5. What are competency questions?

Twelve cards in `docs/COMPETENCY_QUESTIONS.md`. Each has a negative case. They drive tests and the evaluation set.

## Model

### Q6. Ontology vs taxonomy vs knowledge graph?

Taxonomy is hierarchy only. Ontology adds axioms (e.g. Finding disjoint Disorder). The knowledge graph adds provenance passages and operational walks. See `docs/GLOSSARY.md`.

### Q7. Why is chest pain primitive and STEMI sufficiently defined?

Chest pain is not fully defined by necessary and sufficient conditions here. STEMI is defined by morphology, site, and course so the checker can classify it under ACS without that IS_A being stated.

### Q8. Stated vs inferred?

Current lookup reads the stated graph. The inferred graph is a derived artefact with checker name, version, and stated-graph hash. Inferred edges are not written back into the snapshot.

### Q9. Open world vs SHACL?

Missing laterality fails the closed SHACL shape. OWL does not conclude that laterality is absent. `tests/test_open_world.py` asserts both.

## Operations

### Q10. How do I run it?

`make demo` or `pip install -e ".[dev]" && pytest -q && ctkg-project && uvicorn ctkg.api:app --port 8001`.

### Q11. What does /health check?

Release load, ontology parse, SHACL conformance, entailment consistency, and projection file presence.

### Q12. Are ECL and SPARQL public?

No, unless `CTKG_ENABLE_ECL` / `CTKG_ENABLE_SPARQL` are set. SPARQL is allowlisted named queries only.

### Q13. How are mappings governed?

States: draft → in_review → accepted|rejected; accepted → superseded. Only `accepted` participates in normalisation. `reviewer_confidence` is not a calibrated probability.

## Evaluation and siblings

### Q14. How is evaluation frozen?

`scripts/freeze_terminology_eval.py` in the platform hashes label files and the projection. Held-out scoring refuses a hash mismatch.

### Q15. Does the graph beat text RAG?

On the teaching sample, terminology paths preserve negation better; they do not enter fusion, so they do not change the published text-baseline number. See `docs/benchmarks/terminology_vs_text.md` in the platform.

### Q16. How does finetune_model_lab relate?

It trains behaviour (answer/abstain/refuse). This repo holds terminology facts. Neither imports the other.

### Q17. How does the Bayesian module relate?

A subclass axiom is not P(child|parent). Mapping confidence is not fed to the evidence network.

### Q18. Is this a second clinical application?

No. It is a synthetic terminology authority. It does not retrieve answers, and it is not for patient care.
