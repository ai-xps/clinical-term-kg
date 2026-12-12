# Threat note — query surfaces

## Default public API

Always on: `/`, `/health`, `/concepts`, `/concepts/{id}`, `/normalise`, `/releases/{id}`, `/mappings/accepted`.

Off unless flagged:

| Env | Route | Controls |
| --- | --- | --- |
| `CTKG_ENABLE_ECL=true` | `POST /ecl` | Bounded grammar only; 400 on illegal atoms |
| `CTKG_ENABLE_SPARQL=true` | `POST /sparql` | Named allowlist only; timeout (`CTKG_SPARQL_TIMEOUT_SECONDS`, default 2) |

Free-form SPARQL is rejected. Risks if mounted without controls: graph disclosure, expensive joins, denial of service.

## Surfaces and audit

Normalisation audit stores surface hashes, not raw strings. Treat surfaces as sensitive even though the teaching corpus is synthetic.

## Auth

Set `CTKG_API_KEY` to require `X-API-Key` on data routes (not on `/` or `/health`). Unset keeps the local demo open. Shared secret only — not login, not multi-tenant isolation, no high-availability claim.
