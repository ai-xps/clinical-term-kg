from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from ctkg import SAFETY, __version__
from ctkg.config import Settings, get_settings
from ctkg.ecl import EclError, evaluate_ecl
from ctkg.entailment import load_ontology, ontology_path
from ctkg.models import MappingState
from ctkg.service import get_normaliser, health_report, load_current_release, load_snapshot_only
from ctkg.sparql_safe import SparqlNotAllowlisted, SparqlTimeout, run_allowlisted

app = FastAPI(
    title="Clinical Term KG",
    description="Synthetic ACS terminology authority. Not clinically validated.",
    version=__version__,
)


class NormaliseRequest(BaseModel):
    surface: str = Field(min_length=1, max_length=500)
    release_id: str | None = None


class EclRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=500)


class SparqlRequest(BaseModel):
    name: str = Field(min_length=1, max_length=64)


def _safety_payload() -> dict[str, Any]:
    return dict(SAFETY)


def verify_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    settings: Settings = Depends(get_settings),
) -> None:
    """Shared-secret gate. Open when CTKG_API_KEY is unset (local demo)."""
    expected = settings.api_key
    if not expected:
        return
    if x_api_key != expected:
        raise HTTPException(status_code=401, detail="invalid or missing API key")


@app.get("/")
def root() -> dict[str, Any]:
    settings = get_settings()
    routes = [
        "/health",
        "/concepts",
        "/concepts/{id}",
        "/normalise",
        "/releases/{id}",
        "/mappings/accepted",
    ]
    if settings.enable_ecl:
        routes.append("/ecl")
    if settings.enable_sparql:
        routes.append("/sparql")
    return {
        "service": "clinical-term-kg",
        "version": __version__,
        "safety": _safety_payload(),
        "routes": routes,
        "flags": {
            "enable_ecl": settings.enable_ecl,
            "enable_sparql": settings.enable_sparql,
            "api_key_required": bool(settings.api_key),
        },
        "note": (
            "ECL and SPARQL stay off the public surface unless CTKG_ENABLE_ECL / "
            "CTKG_ENABLE_SPARQL are set. See docs/THREAT_NOTE.md."
        ),
    }


@app.get("/health")
def health() -> dict[str, Any]:
    report = health_report()
    report["version"] = __version__
    return report


@app.get("/releases/{release_id}", dependencies=[Depends(verify_api_key)])
def get_release(release_id: str) -> dict[str, Any]:
    if release_id.endswith("2026.12.0") or release_id == "synthetic-acs-2026.12.0":
        release = load_snapshot_only()
    elif release_id.endswith("2026.12.1") or release_id == "synthetic-acs-2026.12.1":
        release = load_current_release()
    else:
        raise HTTPException(status_code=404, detail="release not found")
    return {
        "release": release.meta.model_dump(),
        "concept_count": len(release.concepts),
        "active_concept_count": len(release.active_concepts()),
        "safety": _safety_payload(),
    }


@app.get("/concepts", dependencies=[Depends(verify_api_key)])
def list_concepts(active_only: bool = True) -> dict[str, Any]:
    release = load_current_release()
    concepts = release.active_concepts() if active_only else release.concepts
    items = []
    for concept in concepts.values():
        items.append(
            {
                "id": concept.id,
                "key": concept.key,
                "preferred_term": release.preferred_term(concept.id),
                "synonyms": release.display_synonyms(concept.id),
                "active": concept.active,
                "definition_status": concept.definition_status,
                "coding": {
                    "system": release.meta.fhir_code_system,
                    "code": concept.id,
                    "display": release.preferred_term(concept.id) or concept.key,
                },
            }
        )
    return {
        "concepts": items,
        "release_id": release.meta.release_id,
        "safety": _safety_payload(),
    }


@app.get("/concepts/{concept_id}", dependencies=[Depends(verify_api_key)])
def get_concept(concept_id: str) -> dict[str, Any]:
    release = load_current_release()
    concept = release.concepts.get(concept_id)
    if concept is None:
        concept = next((c for c in release.concepts.values() if c.key == concept_id), None)
    if concept is None:
        raise HTTPException(status_code=404, detail="concept not found")
    history = None
    if not concept.active:
        assoc = next(
            (
                a
                for a in release.associations
                if a.referenced_component_id == concept.id and a.association_type == "REPLACED_BY"
            ),
            None,
        )
        history = {
            "inactive": True,
            "replaced_by": assoc.target_component_id if assoc else None,
            "release_id": release.meta.release_id,
        }
    return {
        "id": concept.id,
        "key": concept.key,
        "preferred_term": release.preferred_term(concept.id),
        "synonyms": release.display_synonyms(concept.id),
        "active": concept.active,
        "definition_status": concept.definition_status,
        "history": history,
        "coding": {
            "system": release.meta.fhir_code_system,
            "code": concept.id,
            "display": release.preferred_term(concept.id) or concept.key,
        },
        "safety": _safety_payload(),
    }


@app.post("/normalise", dependencies=[Depends(verify_api_key)])
def normalise(body: NormaliseRequest) -> dict[str, Any]:
    release = load_current_release()
    normaliser = get_normaliser(release)
    result = normaliser.normalise(body.surface, body.release_id)
    return result.model_dump()


@app.get("/mappings/accepted", dependencies=[Depends(verify_api_key)])
def accepted_mappings() -> dict[str, Any]:
    release = load_current_release()
    items = [
        m.model_dump()
        for m in release.mappings
        if m.active and m.state == MappingState.accepted
    ]
    return {"mappings": items, "safety": _safety_payload()}


@app.post("/ecl", dependencies=[Depends(verify_api_key)])
def ecl_query(body: EclRequest) -> dict[str, Any]:
    settings = get_settings()
    if not settings.enable_ecl:
        raise HTTPException(
            status_code=404,
            detail="ECL endpoint disabled; set CTKG_ENABLE_ECL=true after reading docs/THREAT_NOTE.md",
        )
    release = load_current_release()
    try:
        result = evaluate_ecl(release, body.expression)
    except EclError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "expression": result.expression,
        "concept_ids": result.concept_ids,
        "status": result.status,
        "safety": _safety_payload(),
    }


@app.post("/sparql", dependencies=[Depends(verify_api_key)])
def sparql_query(body: SparqlRequest) -> dict[str, Any]:
    settings = get_settings()
    if not settings.enable_sparql:
        raise HTTPException(
            status_code=404,
            detail=(
                "SPARQL endpoint disabled; set CTKG_ENABLE_SPARQL=true after reading "
                "docs/THREAT_NOTE.md"
            ),
        )
    graph = load_ontology(ontology_path())
    try:
        rows = run_allowlisted(
            graph,
            body.name,
            timeout_seconds=settings.sparql_timeout_seconds,
        )
    except SparqlNotAllowlisted as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SparqlTimeout as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    return {"name": body.name, "rows": rows, "safety": _safety_payload()}
