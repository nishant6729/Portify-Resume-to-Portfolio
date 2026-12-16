"""Portify API — resume PDF in, portfolio website out.

Endpoints
---------
GET  /api/health                    service + limits check
POST /api/resume/upload             PDF -> structured profile JSON
GET  /api/templates                 template gallery metadata (20 templates)
POST /api/portfolio/preview         profile + template -> live preview HTML
POST /api/portfolio/generate        profile + template -> portfolio (id + HTML)
GET  /api/portfolio/{id}            retrieve a generated portfolio
GET  /api/portfolio/{id}/download   download it as a standalone ZIP site
"""
from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from . import config
from .generator import build_zip, render_html, render_standalone_html
from .parser import ResumeError, extract_pdf, parse_resume
from .schemas import (
    Customization,
    GenerateRequest,
    PortfolioResponse,
    PreviewResponse,
    Profile,
    TemplateMeta,
    UploadResponse,
)
from .templates import DEFAULT_TEMPLATE_ID, TEMPLATES, is_valid

app = FastAPI(
    title="Portify API",
    description="Turn a resume PDF into a portfolio website.",
    version="3.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Generated portfolios are kept in memory and mirrored to disk as JSON so a
# restart does not lose download links during a demo session.
_store: dict[str, tuple[Profile, str, Customization | None]] = {}


def _persist(portfolio_id: str, profile: Profile, template_id: str,
             customization: Customization | None = None) -> None:
    config.GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"profile": profile.model_dump(), "template_id": template_id,
               "customization": (customization.model_dump()
                                 if customization else None)}
    (config.GENERATED_DIR / f"{portfolio_id}.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")


def _load(portfolio_id: str) -> tuple[Profile, str, Customization | None]:
    if portfolio_id in _store:
        return _store[portfolio_id]
    if re.fullmatch(r"[a-f0-9]{12}", portfolio_id):
        path = Path(config.GENERATED_DIR) / f"{portfolio_id}.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if "profile" in data:  # current format
                profile = Profile.model_validate(data["profile"])
                template_id = data.get("template_id", DEFAULT_TEMPLATE_ID)
                customization = (Customization.model_validate(
                    data["customization"]) if data.get("customization")
                    else None)
            else:  # legacy: bare profile JSON
                profile = Profile.model_validate(data)
                template_id = DEFAULT_TEMPLATE_ID
                customization = None
            if not is_valid(template_id):
                template_id = DEFAULT_TEMPLATE_ID
            _store[portfolio_id] = (profile, template_id, customization)
            return profile, template_id, customization
    raise HTTPException(404, "Portfolio not found. It may have expired — "
                             "please upload your resume again.")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "max_upload_mb": config.MAX_UPLOAD_MB}


@app.get("/api/templates", response_model=list[TemplateMeta])
def list_templates() -> list[TemplateMeta]:
    return [TemplateMeta(**t.metadata()) for t in TEMPLATES]


def _check_template(template_id: str) -> str:
    if not is_valid(template_id):
        raise HTTPException(400, f"Unknown template '{template_id}'. "
                                 "See GET /api/templates for valid ids.")
    return template_id


@app.post("/api/portfolio/preview", response_model=PreviewResponse)
def preview_portfolio(request: GenerateRequest) -> PreviewResponse:
    """Render a live preview for the gallery without persisting anything,
    so users can switch templates freely on the same extracted profile."""
    template_id = _check_template(request.template_id)
    return PreviewResponse(
        template_id=template_id,
        standalone_html=render_standalone_html(
            request.profile, template_id, request.customization),
    )


@app.post("/api/resume/upload", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)) -> UploadResponse:
    filename = (file.filename or "").lower()
    if not filename.endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file (.pdf).")
    data = await file.read()
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(
            413,
            f"That PDF is larger than {config.MAX_UPLOAD_MB:g} MB. "
            "Please upload a smaller file.")
    try:
        extracted = extract_pdf(data)
        profile = parse_resume(extracted)
    except ResumeError as error:
        raise HTTPException(error.status_code, error.message) from error
    if not profile.name and not profile.contact.email and not profile.skills:
        raise HTTPException(
            422,
            "We read the PDF but could not recognise resume sections in it. "
            "Please check it is a resume with headings like Education, "
            "Experience and Skills, then try again.")
    return UploadResponse(
        profile=profile,
        pages=extracted.pages,
        characters_extracted=len(extracted.text),
    )


@app.post("/api/portfolio/generate", response_model=PortfolioResponse)
def generate_portfolio(request: GenerateRequest) -> PortfolioResponse:
    profile = request.profile
    template_id = _check_template(request.template_id)
    portfolio_id = uuid.uuid4().hex[:12]
    _store[portfolio_id] = (profile, template_id, request.customization)
    _persist(portfolio_id, profile, template_id, request.customization)
    return PortfolioResponse(
        id=portfolio_id,
        template_id=template_id,
        profile=profile,
        html=render_html(profile, template_id, request.customization),
        standalone_html=render_standalone_html(
            profile, template_id, request.customization),
    )


@app.post("/api/portfolio/download")
def download_portfolio_stateless(request: GenerateRequest) -> Response:
    """Download the ZIP directly from profile + template.

    Stateless by design so it works on serverless hosts (Vercel) where a
    later request may land on a different instance than /generate did.
    """
    template_id = _check_template(request.template_id)
    profile = request.profile
    slug = re.sub(r"[^a-z0-9]+", "-", profile.name.lower()).strip("-") or "portfolio"
    return Response(
        content=build_zip(profile, template_id, request.customization),
        media_type="application/zip",
        headers={
            "Content-Disposition":
                f'attachment; filename="{slug}-portfolio.zip"'
        },
    )


@app.get("/api/portfolio/{portfolio_id}", response_model=PortfolioResponse)
def get_portfolio(portfolio_id: str) -> PortfolioResponse:
    profile, template_id, customization = _load(portfolio_id)
    return PortfolioResponse(
        id=portfolio_id,
        template_id=template_id,
        profile=profile,
        html=render_html(profile, template_id, customization),
        standalone_html=render_standalone_html(
            profile, template_id, customization),
    )


@app.get("/api/portfolio/{portfolio_id}/download")
def download_portfolio(portfolio_id: str) -> Response:
    profile, template_id, customization = _load(portfolio_id)
    slug = re.sub(r"[^a-z0-9]+", "-", profile.name.lower()).strip("-") or "portfolio"
    return Response(
        content=build_zip(profile, template_id, customization),
        media_type="application/zip",
        headers={
            "Content-Disposition":
                f'attachment; filename="{slug}-portfolio.zip"'
        },
    )
