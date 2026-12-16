"""Template engine tests: registry, rendering, preview/generate/download."""
import io
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from fastapi.testclient import TestClient  # noqa: E402

from app.generator import build_zip, render_standalone_html  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas import Profile  # noqa: E402
from app.templates import CATEGORIES, TEMPLATES  # noqa: E402

client = TestClient(app)
SAMPLE = (Path(__file__).resolve().parents[1]
          / "sample-resume" / "Alex_Sharma_Sample_Resume.pdf")

PROFILE = Profile(
    name="Alex Sharma", headline="Full Stack Developer",
    summary="Builds web products.", skills=["React", "FastAPI"],
)


def test_registry_has_20_unique_templates():
    assert len(TEMPLATES) == 20
    assert len({t.id for t in TEMPLATES}) == 20
    for template in TEMPLATES:
        assert template.name and template.description
        assert set(template.categories) <= set(CATEGORIES)
        assert len(template.palette) == 3


def test_every_template_renders_same_data_and_hides_missing_sections():
    for template in TEMPLATES:
        html = render_standalone_html(PROFILE, template.id)
        assert "Alex Sharma" in html
        assert "React" in html
        assert f'data-template="{template.id}"' in html
        # PROFILE has no projects/education/certifications:
        assert "Featured projects" not in html
        assert "Certifications &amp; achievements" not in html


def test_templates_are_visually_distinct():
    styles = {render_standalone_html(PROFILE, t.id) for t in TEMPLATES}
    assert len(styles) == 20  # no two templates produce identical output
    layouts = {t.layout for t in TEMPLATES}
    assert len(layouts) >= 8  # genuinely different structural families


def test_templates_endpoint():
    response = client.get("/api/templates")
    assert response.status_code == 200
    assert len(response.json()) == 20


def test_preview_generate_download_with_selected_template():
    upload = client.post(
        "/api/resume/upload",
        files={"file": ("resume.pdf", SAMPLE.read_bytes(), "application/pdf")})
    profile = upload.json()["profile"]

    for template_id in ("terminal-developer", "neo-brutalist", "swiss-minimal"):
        preview = client.post("/api/portfolio/preview", json={
            "profile": profile, "template_id": template_id})
        assert preview.status_code == 200
        assert "Alex Sharma" in preview.json()["standalone_html"]

    generated = client.post("/api/portfolio/generate", json={
        "profile": profile, "template_id": "terminal-developer"})
    assert generated.status_code == 200
    assert generated.json()["template_id"] == "terminal-developer"
    portfolio_id = generated.json()["id"]

    download = client.get(f"/api/portfolio/{portfolio_id}/download")
    archive = zipfile.ZipFile(io.BytesIO(download.content))
    index = archive.read("index.html").decode()
    assert 'data-template="terminal-developer"' in index
    assert "Alex Sharma" in index
    assert b"JetBrains Mono" in archive.read("styles.css")


def test_unknown_template_rejected():
    response = client.post("/api/portfolio/generate", json={
        "profile": PROFILE.model_dump(), "template_id": "no-such-template"})
    assert response.status_code == 400


def test_default_template_backward_compatible():
    response = client.post("/api/portfolio/generate",
                           json={"profile": PROFILE.model_dump()})
    assert response.status_code == 200
    assert response.json()["template_id"] == "gradient-modern"
    archive = zipfile.ZipFile(io.BytesIO(build_zip(PROFILE)))
    assert b'data-template="gradient-modern"' in archive.read("index.html")


def test_stateless_download_for_serverless():
    response = client.post("/api/portfolio/download", json={
        "profile": PROFILE.model_dump(), "template_id": "swiss-minimal"})
    assert response.status_code == 200
    archive = zipfile.ZipFile(io.BytesIO(response.content))
    assert b'data-template="swiss-minimal"' in archive.read("index.html")
