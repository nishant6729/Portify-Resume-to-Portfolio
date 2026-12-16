"""API tests using FastAPI's TestClient (no server needed)."""
import io
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
SAMPLE = (Path(__file__).resolve().parents[1]
          / "sample-resume" / "Alex_Sharma_Sample_Resume.pdf")


def upload_sample():
    return client.post(
        "/api/resume/upload",
        files={"file": ("resume.pdf", SAMPLE.read_bytes(), "application/pdf")})


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_generate_download_flow():
    upload = upload_sample()
    assert upload.status_code == 200
    profile = upload.json()["profile"]
    assert profile["name"] == "Alex Sharma"

    generated = client.post("/api/portfolio/generate", json={"profile": profile})
    assert generated.status_code == 200
    portfolio_id = generated.json()["id"]
    assert "Alex Sharma" in generated.json()["standalone_html"]

    fetched = client.get(f"/api/portfolio/{portfolio_id}")
    assert fetched.status_code == 200

    download = client.get(f"/api/portfolio/{portfolio_id}/download")
    assert download.status_code == 200
    archive = zipfile.ZipFile(io.BytesIO(download.content))
    assert set(archive.namelist()) >= {
        "index.html", "styles.css", "script.js", "profile.json"}
    assert b"Alex Sharma" in archive.read("index.html")


def test_wrong_extension_rejected():
    response = client.post(
        "/api/resume/upload",
        files={"file": ("resume.docx", b"not a pdf", "application/msword")})
    assert response.status_code == 400


def test_corrupted_pdf_rejected():
    response = client.post(
        "/api/resume/upload",
        files={"file": ("resume.pdf", b"%PDF-1.4 garbage", "application/pdf")})
    assert response.status_code in (400, 422)


def test_unknown_portfolio_404():
    assert client.get("/api/portfolio/0123456789ab").status_code == 404
