# SNOMED CT-powered Knowledge Graphs preprint (critique)

| Field | Note |
| --- | --- |
| Problem | Design example linking SNOMED to structured clinical data and diagnostic reasoning. |
| Concepts | Terminology-backed graphs; diagnostic paths. |
| Definition | Treat as a preprint/design example to critique, not as clinical validation evidence. |
| Example | Contrast: our strand refuses causal CAUSES edges and clinical validation claims. |
| Evidence | Preprint only. |
| Limitation | Not peer-reviewed clinical evidence; may understate licence and safety boundaries. |
| Implementation implication | Safety banner on every response; no diagnostic claim. |
| Question tested in code | Does every API response include `validation: not_clinically_validated`? |
