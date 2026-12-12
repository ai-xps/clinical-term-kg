# SNOMED CT Expression Constraint Language

| Field | Note |
| --- | --- |
| Problem | How to write computable terminology queries. |
| Concepts | descendantOf; memberOf; attribute refinement; conjunction. |
| Definition | ECL is a grammar for selecting concept sets from a terminology. |
| Example | Fixtures under `fixtures/ecl/` for descendant-or-self, memberOf, one refinement. |
| Evidence | Official ECL specification. |
| Limitation | Full parser is specified, not built in January; bounded grammar is February backlog item 1. |
| Implementation implication | API must not accept an ECL string until the grammar merges. |
| Question tested in code | Fixture bindings match expected concept sets without a public ECL endpoint. |
