"""Editor customization, skill logos and multi-project parsing tests."""
import io
import zipfile

from fastapi.testclient import TestClient

from app.generator import build_zip, render_standalone_html
from app.main import app
from app.parser import parse_experience, parse_projects
from app.schemas import Customization, Profile
from app.skill_icons import icon_url

client = TestClient(app)

PROFILE = Profile(
    name="Alex Sharma", headline="Full Stack Developer",
    summary="Builds web platforms.",
    skills=["Java", "Kotlin", "Python", "C++", "JavaScript", "React",
            "Spring Boot", "Firebase", "PostgreSQL", "MySQL", "Docker",
            "Git", "GitHub", "Android", "HTML", "CSS", "Node.js",
            "Underwater Basket Weaving"],
    projects=[{"name": f"Project {i}", "description": f"Description {i}",
               "technologies": ["React", "Docker"],
               "link": "https://github.com/example/x"} for i in range(8)],
    experience=[{"role": "Intern", "company": "Acme", "description": ["Did things"]}],
    education=[{"title": "B.Tech", "institution": "Example Institute"}],
    certifications=["AWS Cloud Practitioner"],
    achievements=["Hackathon winner"],
    contact={"email": "alex@example.com", "github": "https://github.com/alex"},
)


def test_all_projects_render():
    html = render_standalone_html(PROFILE, "modern-developer")
    assert html.count('<article class="card project-card">') == 8
    for i in range(8):
        assert f"Project {i}" in html


def test_skill_logos_and_fallback():
    for skill in ["Java", "Kotlin", "Python", "C++", "JavaScript", "React",
                  "Spring Boot", "Firebase", "PostgreSQL", "MySQL", "Docker",
                  "Git", "GitHub", "Android", "HTML", "CSS", "Node.js"]:
        assert icon_url(skill), skill
    html = render_standalone_html(PROFILE, "gradient-modern")
    assert "devicon" in html
    assert "skill-letter" in html  # graceful fallback, no emoji
    assert "Underwater Basket Weaving" in html


def test_customization_applies_everywhere():
    cust = Customization(
        theme={"primary": "#ff0000", "background": "#101010"},
        typography={"heading_font": "Fraunces", "body_font": "Inter"},
        layout={"card_style": "outline", "radius": 4, "grid_columns": 2},
        background={"type": "dots"},
        sections={"hidden": ["skills"], "titles": {"projects": "My Work"},
                  "order": ["projects", "about", "experience", "skills",
                            "education", "highlights", "contact"]},
        hero={"layout": "centered", "show_cta": False},
        nav={"position": "hidden"},
        doodles={"enabled": False},
    )
    html = render_standalone_html(PROFILE, "modern-developer", cust)
    assert "--accent:#ff0000" in html
    assert "Fraunces" in html
    assert 'id="skills"' not in html
    assert "My Work" in html
    assert html.index('id="projects"') < html.index('id="about"')
    assert 'class="nav"' not in html
    assert ".doodle{display:none}" in html
    assert "radial-gradient" in html
    # Downloaded ZIP carries the same customization
    archive = zipfile.ZipFile(io.BytesIO(build_zip(PROFILE, "modern-developer", cust)))
    assert "customization.json" in archive.namelist()
    assert "--accent:#ff0000" in archive.read("styles.css").decode()
    assert "My Work" in archive.read("index.html").decode()


def test_doodles_on_by_default_and_playful():
    html = render_standalone_html(PROFILE, "minimal-professional")
    assert "doodle-arrow" in html and "doodle-underline" in html
    playful = render_standalone_html(
        PROFILE, "minimal-professional",
        Customization(doodles={"enabled": True, "style": "playful"}))
    assert "doodle-circle" in playful


def test_parser_keeps_all_projects_without_blank_lines():
    lines = [
        "CraveRoute | Java, Spring Boot, Kafka",
        "Food delivery platform with live tracking and payments.",
        "Built order service handling 10k requests daily.",
        "SkillSwap",
        "• Peer learning platform matching students by skills.",
        "• Android app with 15 screens in Kotlin.",
        "Job Portal — React, Node.js",
        "Hiring portal with role based access control.",
        "RoadFlow",
        "• RFI workflow system for road construction teams.",
        "Portify",
        "• Resume to portfolio builder with 20 templates.",
    ]
    items = parse_projects(lines)
    assert [i.name for i in items] == [
        "CraveRoute", "SkillSwap", "Job Portal", "RoadFlow", "Portify"]


def test_parser_keeps_all_experience_entries():
    items = parse_experience([
        "Android Intern — Zoak Tech", "• Built Compose screens.",
        "Java Intern — Qubixo", "• Built Spring MVC modules.",
    ])
    assert [(i.role, i.company) for i in items] == [
        ("Android Intern", "Zoak Tech"), ("Java Intern", "Qubixo")]


def test_preview_api_accepts_customization():
    response = client.post("/api/portfolio/preview", json={
        "profile": PROFILE.model_dump(),
        "template_id": "terminal-developer",
        "customization": {"theme": {"primary": "#00aa55"},
                          "sections": {"hidden": ["projects"]}},
    })
    assert response.status_code == 200
    html = response.json()["standalone_html"]
    assert "--accent:#00aa55" in html
    assert 'id="projects"' not in html
