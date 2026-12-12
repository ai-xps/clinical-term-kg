# Optional HermiT report

**Status:** specified, not run in default CI.

When a Java OWL 2 DL reasoner such as HermiT is available:

1. Classify `ontology/clinical-term-kg.ttl`.
2. Write the reasoner name, version, ontology SHA-256, timestamp, and inferred subclass list to `artifacts/hermit_report.json`.
3. Do not replace the lite checker report. Both must remain visible.

Default CI uses `ctkg-entailment-lite` only and documents covered versus not-covered inferences.
