"""FastAPI routes for the topic-to-digital-human-video research extension."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from gpt_researcher.retrievers.duckduckgo.duckduckgo import Duckduckgo

from .fast_script import generate_fast_scripts
from .script_package import generate_script_package


logger = logging.getLogger(__name__)
router = APIRouter()


class DuckDuckGoSearchRequest(BaseModel):
    query: str = Field(min_length=1)
    max_results: int = Field(default=5, ge=1, le=20)


class FastScriptRequest(BaseModel):
    topic: str = Field(min_length=1)
    hypotheses: List[str] = Field(default_factory=list)
    audience: str = "普通中文用户"
    duration_seconds: int = Field(default=90, ge=30, le=300)
    script_count: int = Field(default=3, ge=1, le=3)
    max_sources: int = Field(default=10, ge=4, le=15)


class ScriptPackageRequest(FastScriptRequest):
    include_visuals: bool = True
    visual_count: int = Field(default=6, ge=0, le=10)
    screenshot_timeout_seconds: int = Field(default=20, ge=5, le=45)


@router.post("/api/search/duckduckgo")
async def search_duckduckgo(request: DuckDuckGoSearchRequest) -> Dict[str, Any]:
    """Run a lightweight DuckDuckGo query without a research-planning call."""
    retriever = Duckduckgo(request.query)
    results = await asyncio.to_thread(retriever.search, max_results=request.max_results)
    return {
        "provider": "duckduckgo",
        "query": request.query,
        "count": len(results),
        "results": [
            {
                "title": item.get("title", ""),
                "url": item.get("href", ""),
                "snippet": item.get("body", ""),
            }
            for item in results
        ],
    }


@router.post("/api/script/fast")
async def create_fast_scripts(request: FastScriptRequest) -> Dict[str, Any]:
    """Generate evidence cards and up to three scripts with one LLM call."""
    try:
        return await generate_fast_scripts(request.model_dump())
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Fast script generation failed")
        raise HTTPException(
            status_code=502,
            detail=f"Fast script generation failed: {exc}",
        ) from exc


@router.post("/api/script/package")
async def create_script_package(request: ScriptPackageRequest) -> Dict[str, Any]:
    """Generate evidence, scripts, a report, screenshots, and a visual plan."""
    try:
        return await generate_script_package(request.model_dump())
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Script package generation failed")
        raise HTTPException(
            status_code=502,
            detail=f"Script package generation failed: {exc}",
        ) from exc
