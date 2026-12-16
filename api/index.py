"""Vercel serverless entrypoint.

Vercel routes every /api/* request to this function (see vercel.json),
and FastAPI handles the routing from there — the exact same app that
runs locally with Uvicorn.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.main import app  # noqa: E402,F401  (ASGI app Vercel serves)
