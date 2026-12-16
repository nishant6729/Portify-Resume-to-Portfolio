"""Runtime configuration, driven by environment variables."""
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent

MAX_UPLOAD_MB = float(os.getenv("MAX_UPLOAD_MB", "5"))
MAX_UPLOAD_BYTES = int(MAX_UPLOAD_MB * 1024 * 1024)
_default_generated = (
    Path("/tmp/portify-generated") if os.getenv("VERCEL")
    else BACKEND_DIR / "generated"
)
GENERATED_DIR = Path(os.getenv("GENERATED_DIR", _default_generated))
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
