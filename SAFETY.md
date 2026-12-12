# Safety

**Not clinically validated. Do not use for patient care.**

- No patient data.
- No SNOMED CT content.
- No causal diagnosis claims.
- Every API response sets `clinical_use: false` and `validation: not_clinically_validated`.
- Ontology axioms are not probabilities and are not fed to the Bayesian evidence network.
- Terminology paths do not choose the quoted answer in the Healthcare Intelligence Platform.
