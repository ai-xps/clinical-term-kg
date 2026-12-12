# RDF 1.1, OWL 2, and SHACL primers

| Field | Note |
| --- | --- |
| Problem | Which W3C standard answers which question. |
| Concepts | Triple; class; property; open world; shapes; constraints. |
| Definition | RDF states graphs; OWL adds entailment; SHACL validates closed shapes. |
| Example | Missing laterality: SHACL fails; OWL does not assert absence. |
| Evidence | W3C Recommendations. |
| Limitation | Primers are not a substitute for Allemang's worked examples when available. |
| Implementation implication | Required open-world counterexample test. |
| Question tested in code | `tests/test_open_world.py` asserts both outcomes side by side. |
