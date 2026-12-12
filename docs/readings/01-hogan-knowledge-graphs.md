# Hogan et al. — Knowledge Graphs

| Field | Note |
| --- | --- |
| Problem | How to represent entities and relations so queries and provenance stay explicit. |
| Concepts | Graph data models; RDF vs property graphs; identity; provenance. |
| Definition | A knowledge graph is a graph of data intended to accumulate and convey knowledge, with nodes for entities and edges for relations. |
| Example | Concept —MENTIONS→ Claim —SUPPORTED_BY→ Passage. |
| Evidence | Textbook survey of models, query languages, and quality. |
| Limitation | Does not prescribe healthcare terminology lifecycle. |
| Implementation implication | Keep RDF for meaning and a property-graph projection for operational walks. |
| Question tested in code | Does the projection reject an edge without `source_passage_id`? |
