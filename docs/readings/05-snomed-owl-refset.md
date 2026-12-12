# SNOMED CT OWL Reference Set Specification

| Field | Note |
| --- | --- |
| Problem | How concept definitions become OWL axioms. |
| Concepts | Sufficiently defined vs primitive; role groups; stated form. |
| Definition | The OWL refset expresses concept definitions as OWL 2 axioms for classification. |
| Example | STEMI as intersection of disorder + morphology + site + acute course. |
| Evidence | Official specification. |
| Limitation | Our checker is not a full OWL 2 DL reasoner. |
| Implementation implication | Keep stated axioms in Turtle; write inferred graph as a derived artefact with hash. |
| Question tested in code | Is the inferred-only ACS parent absent from the stated snapshot? |
