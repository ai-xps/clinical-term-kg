# Explainer Q&A — clinical_term_KG

**One line:** Synthetic ACS terminology authority that projects into the Healthcare Intelligence Platform.

**Not clinically validated. No SNOMED CT. No patient data.**

## Foundations

### Q1. What is this repository?

The terminology authority for Segment 1. It holds concepts, descriptions, relationships, qualifiers, mappings, validation, and normalisation for a synthetic acute-coronary-syndrome slice.

### Q2. What is it not?

Not a SNOMED CT edition, not a clinical decision support system, not a second RAG application, not a Bayesian network.

### Q3. How does it connect to the platform?

Through a schema-validated JSON projection into [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform). The platform loads `TerminologyPath` beside Northmere claim paths. Neither package imports the other.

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

## Release

### Q19. What releases exist?

`synthetic-acs-2026.12.0` is the snapshot. `synthetic-acs-2026.12.1` is a delta on the same chest-pain scope: one inactivation and a `REPLACED_BY` association. See `docs/DATA_CARD.md` and `tests/test_importer.py`.

### Q20. What is the product header?

`synthetic-clinical-term-kg` with licence `CC0-1.0`. ADR 0001 says the importer rejects any other product until a licence-gate ADR names a real edition.

### Q21. May a code be reused?

No. The data card says codes are never reused. A new clinical scope needs a new release id and an updated data card.

### Q22. What would a licensed edition require?

The licence gate first: holder, permitted use, storage outside the platform corpus, and a statement that the platform still does not vendor that content. Until then there is no SCTID and no `http://snomed.info/sct` URI in `data/`.

### Q23. How big is the slice?

About 35 concepts, one chest-pain slice. There is no procedure, substance, or organism axis. One teaching annotator labelled the evaluation. That limit is on the data card.

## Qualifiers and abstention

### Q24. What does normalisation return?

A selected coding plus qualifiers, or one abstain reason from a closed enum. ADR 0006 lists `unknown_span`, `ambiguous_candidates`, `inactive_concept`, `mapping_not_accepted`, `qualifier_unparsed`, `provenance_missing`, and `release_mismatch`.

### Q25. What is the ambiguity margin?

If the top two candidates score within 0.05, the result is `ambiguous_candidates`, not a silent top-1. The margin was fixed before any held-out run.

### Q26. How are qualifiers kept?

Negation and sidedness stay on the result. `tests/test_normaliser.py` checks an absent negation and a severe left-sided chest-pain phrase. An unparsed qualifier abstains with `qualifier_unparsed`.

### Q27. What if laterality is missing?

The closed SHACL shape fails. OWL does not conclude that laterality is absent. `tests/test_open_world.py` holds both facts apart.

### Q28. What happens to an inactivated concept?

The delta records `REPLACED_BY`. Normalisation can return `inactive_concept`. The replacement is an association, not a probability that the new concept is the old one.

### Q29. Which mappings may be used?

Only `accepted`. The path is draft, then in review, then accepted or rejected. Accepted can become superseded. `reviewer_confidence` orders the review. It is not a calibrated probability.

## Projection

### Q30. What is the projection contract?

ADR 0003. This repository writes JSON. The platform loads it only after `schemas/hip_projection.schema.json` validates. Neither package imports the other.

### Q31. What must every relationship carry?

A `source_passage_id`. `tests/test_projection.py` rejects an empty one. A walk with no passage is not a terminology path.

### Q32. Do terminology paths change the quote?

No. ADR 0005: hits sit beside claim paths, they do not enter reciprocal rank fusion, and they do not choose the quoted answer. The platform's clinical demo gate still fires before retrieval.

### Q33. Where is the copy the platform reads?

The platform keeps a copy under `data/terminology/`. A side-by-side checkout can still regenerate it. The public repository is [clinical-term-kg](https://github.com/ai-xps/clinical-term-kg). The local directory name remains `clinical_term_KG`.

### Q34. What does the platform benchmark show?

On the teaching sample, terminology paths preserve negation better than text alone. They do not change the published text-baseline number, because they are not fused. See the platform's `docs/benchmarks/terminology_vs_text.md`.

## Axioms are not probabilities

### Q35. Is a subclass axiom a probability?

No. ADR 0004. "STEMI is a kind of ACS" is a description-logic axiom. It is not P(ACS|STEMI) and it is not fed to the platform's evidence network.

### Q36. Is chest pain defined the same way as STEMI?

No. Chest pain is primitive here: it is not given necessary and sufficient conditions. STEMI is sufficiently defined by morphology, site, and course so a checker can classify it under ACS without that IS_A being stated.

### Q37. Where does the Bayesian module read terminology?

It does not read mapping confidence or subclass axioms. The platform posterior, when someone asks for it, does not choose abstention, the quote, or the fusion score.

### Q38. What is stated versus inferred?

Current lookup reads the stated graph. The inferred graph is a derived file with checker name, version, and stated-graph hash. Inferred edges are not written back into the snapshot.

## Safety

### Q39. What does every API response carry?

`clinical_use: false` and `validation: not_clinically_validated`. This is a teaching terminology, not a clinical decision.

### Q40. What does /health prove?

That the release loaded, the ontology parsed, SHACL conformed, entailment was consistent, and the projection file was present. It does not prove clinical correctness.

### Q41. Are ECL and SPARQL on by default?

No. `CTKG_ENABLE_ECL` and `CTKG_ENABLE_SPARQL` start off. SPARQL is allowlisted named queries only.

### Q42. What is out of scope?

SNOMED CT content, patient data, diagnosis, triage, and any claim that an axiom or a mapping score is a probability. The slice is fictional teaching material.

### Q43. How do you run the checks?

`make demo`, or `pip install -e ".[dev]" && pytest -q && ctkg-project`. The API listens on port 8001 when you serve it. GitHub Actions runs pytest and `ctkg-project`.

### Q44. How many competency cards are there?

Twelve, in `docs/COMPETENCY_QUESTIONS.md`. Each has a negative case. They drive tests and the evaluation set.

### Q45. Who holds the facts, and who holds the behaviour?

This repository holds terminology facts. [finetune-model-lab](https://github.com/ai-xps/finetune-model-lab) trains answer, abstain, and refuse. Neither imports the other.

### Q46. Who explains the evaluation floors?

[ai-ds-learning](https://github.com/ai-xps/ai-ds-learning). Floors are chosen on a development split and scored on held-out data. The platform freezes hashes and refuses a mismatch.

### Q47. Where is the map of Segment 1?

[ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge). This repository is part of Segment 1. It is not a second application.

### Q48. What should a visitor open first?

`README.md`, `SAFETY.md`, `docs/DATA_CARD.md`, then ADR 0001 and ADR 0004. Then `make demo`.

### Q49. What is the honest limit of the graph comparison?

It is a teaching sample. Preserving negation is not a deployment effect, and it is not clinical evidence. The text baseline stays the published number.

### Q50. What must not be said about this repository?

That it is clinically validated, that it contains SNOMED CT, that a subclass axiom is a probability, or that a terminology path chose the answer.
