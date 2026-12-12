# Walkthrough — platform projection

`ctkg-project` writes a JSON file that validates against `schemas/hip_projection.schema.json`. The Healthcare Intelligence Platform loads that file after ingest, resolves `passage:document#section` tokens to real passage ids, and returns `TerminologyPath` objects beside the existing Northmere claim paths. The soap-and-water test stays green. Fusion and the quote are unchanged.
