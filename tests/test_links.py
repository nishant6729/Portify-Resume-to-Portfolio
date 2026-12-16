"""Embedded hyperlink extraction + URL classification/mapping.

Real PDFs are generated with clickable annotations whose URLs are NOT
visible as text — the exact case that used to lose project GitHub and
certificate links.
"""
import io
import zipfile

import pymupdf as fitz

from app.generator import build_zip, render_standalone_html
from app.parser import classify_url, extract_pdf, parse_resume


def make_pdf(lines: list[str], links: dict[str, str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y, positions = 48, {}
    for line in lines:
        page.insert_text((48, y), line, fontsize=11)
        positions[line] = y
        y += 17
    for text, uri in links.items():
        top = positions[text]
        rect = fitz.Rect(48, top - 11, 48 + len(text) * 6, top + 3)
        page.insert_link({"kind": fitz.LINK_URI, "from": rect, "uri": uri})
    return doc.tobytes()


EMBEDDED = make_pdf(
    [
        "Test Candidate", "Software Developer",
        "test@example.com | github.com/testcand", "",
        "PROJECTS",
        "AlphaApp | React, Node.js",
        "A task management app with realtime sync.",
        "BetaTool | Python, FastAPI",
        "CLI tool for log analysis.", "",
        "CERTIFICATIONS",
        "AWS Certified Developer",
        "Google Data Analytics Certificate",
    ],
    {
        "AlphaApp | React, Node.js": "https://github.com/testcand/alpha-app",
        "BetaTool | Python, FastAPI": "https://github.com/testcand/beta-tool",
        "AWS Certified Developer": "https://www.credly.com/badges/abc-123",
        "Google Data Analytics Certificate": "https://coursera.org/verify/XYZ789",
    },
)


def test_embedded_hyperlinks_extracted_and_mapped():
    profile = parse_resume(extract_pdf(EMBEDDED))
    assert profile.contact.github == "https://github.com/testcand"
    by_name = {p.name: p for p in profile.projects}
    assert by_name["AlphaApp"].github_url == \
        "https://github.com/testcand/alpha-app"
    assert by_name["BetaTool"].github_url == \
        "https://github.com/testcand/beta-tool"
    certs = {c.name: c for c in profile.certifications}
    assert certs["AWS Certified Developer"].url == \
        "https://www.credly.com/badges/abc-123"
    assert certs["Google Data Analytics Certificate"].url == \
        "https://coursera.org/verify/XYZ789"
    mapped = {link.url: link for link in profile.links}
    assert mapped["https://github.com/testcand/alpha-app"].type == "github_repo"
    assert mapped["https://github.com/testcand/alpha-app"].associated == \
        "Project: AlphaApp"
    assert mapped["https://www.credly.com/badges/abc-123"].type == "certificate"
    assert all(link.confidence == "high" for link in profile.links)


def test_embedded_links_render_as_buttons_and_in_zip():
    profile = parse_resume(extract_pdf(EMBEDDED))
    html = render_standalone_html(profile, "modern-developer")
    assert 'href="https://github.com/testcand/alpha-app"' in html
    assert 'href="https://github.com/testcand/beta-tool"' in html
    assert "View Certificate" in html
    assert 'href="https://www.credly.com/badges/abc-123"' in html
    assert 'id="certifications"' in html
    archive = zipfile.ZipFile(io.BytesIO(build_zip(profile, "modern-developer")))
    index = archive.read("index.html").decode()
    assert "github.com/testcand/alpha-app" in index
    assert "credly.com/badges/abc-123" in index


def test_profile_url_never_used_as_project_repo():
    profile = parse_resume(extract_pdf(EMBEDDED))
    for project in profile.projects:
        assert project.github_url != profile.contact.github


def test_plain_text_and_embedded_mixed():
    pdf = make_pdf(
        [
            "Mixed Links", "Engineer", "mixed@example.com", "",
            "PROJECTS",
            "VisibleRepo | Go",
            "Source: https://github.com/mixed/visible-repo",
            "HiddenRepo | Rust",
            "A fast parser library.",
        ],
        {"HiddenRepo | Rust": "https://github.com/mixed/hidden-repo"},
    )
    profile = parse_resume(extract_pdf(pdf))
    by_name = {p.name: p for p in profile.projects}
    assert by_name["VisibleRepo"].github_url == \
        "https://github.com/mixed/visible-repo"
    assert by_name["HiddenRepo"].github_url == \
        "https://github.com/mixed/hidden-repo"


def test_unassigned_link_kept_for_review_not_guessed():
    pdf = make_pdf(
        [
            "Solo Person", "Analyst", "solo@example.com", "",
            "SUMMARY", "Analyst who likes charts.",
            "More work at https://random-blog.example.com/posts",
        ],
        {},
    )
    profile = parse_resume(extract_pdf(pdf))
    unassigned = [l for l in profile.links if not l.associated]
    assert any("random-blog" in l.url for l in unassigned)
    assert profile.projects == []


def test_classify_url_categories():
    assert classify_url("https://github.com/user") == "github_profile"
    assert classify_url("https://github.com/user/repo") == "github_repo"
    assert classify_url("https://linkedin.com/in/user") == "linkedin"
    assert classify_url("https://www.credly.com/badges/x") == "certificate"
    assert classify_url("https://myapp.vercel.app") == "live_demo"
    assert classify_url("https://behance.net/user") == "professional"


def test_paragraph_description_projects_split():
    """No bullets, long titles, tech line under title, no blank lines:
    three projects must stay three (real-world fresher format)."""
    doc = fitz.open()
    page = doc.new_page()
    y = 48
    for line in [
        "Candidate", "Developer", "cand@example.com", "", "PROJECTS",
        "CraveRoute Food Delivery Microservices Platform",
        "Java 21, Spring Boot, Kafka, Redis, React",
        "Built a food delivery platform with order tracking and",
        "AI powered recommendations for users.",
        "SkillSwap Peer Learning Exchange Application",
        "Kotlin, Jetpack Compose, Firebase, Spring Boot",
        "Android app where students exchange skills through sessions.",
        "Microservices Based Job Hiring Portal System",
        "Spring Boot, Docker, Kubernetes, PostgreSQL",
        "Eight microservices with JWT based role access control.",
    ]:
        page.insert_text((48, y), line, fontsize=11)
        y += 17
    profile = parse_resume(extract_pdf(doc.tobytes()))
    assert len(profile.projects) == 3
    assert profile.projects[0].technologies[1] == "Spring Boot"
    assert "order tracking" in profile.projects[0].description
    assert "Kafka" not in profile.projects[1].description


def test_sidebar_layout_reading_order():
    """Narrow sidebar + wide main column must not interleave."""
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    left = ["CONTACT", "cand@example.com", "Kota, India", "", "SKILLS",
            "Java", "Kotlin", "Spring Boot", "Docker", "", "EDUCATION",
            "B.Tech ECE", "IIIT Kota", "2023 - 2027"]
    right = ["Candidate Name", "Full-Stack Developer", "", "PROJECTS",
             "CraveRoute | Spring Boot, Kafka",
             "Food delivery platform with live tracking.",
             "SkillSwap | Kotlin, Firebase",
             "Peer learning Android application.",
             "Job Portal | Spring Boot, Docker",
             "Microservices hiring platform.", "", "CERTIFICATIONS",
             "Meta Android Certificate", "AWS Cloud Practitioner"]
    y = 48
    for line in left:
        page.insert_text((36, y), line, fontsize=10)
        y += 16
    y = 48
    for line in right:
        page.insert_text((215, y), line, fontsize=10.5)
        y += 16
    profile = parse_resume(extract_pdf(doc.tobytes()))
    assert profile.name == "Candidate Name"
    assert [p.name for p in profile.projects] == [
        "CraveRoute", "SkillSwap", "Job Portal"]
    assert profile.skills == ["Java", "Kotlin", "Spring Boot", "Docker"]
    assert len(profile.certifications) == 2


def test_all_bold_dash_tech_format():
    """Real fresher format: everything bold, 'Name — Tech, Tech §'
    project headers with the repo link on the § glyph, certificate
    links inside experience/achievements."""
    doc = fitz.open()
    page = doc.new_page()
    rows = [
        "CANDIDATE NAME",
        "cand@example.com • LinkedIn • GitHub",
        "Experience",
        "Android Intern — Zoak Tech  Jan 2026 – Mar 2026 — Certificate",
        "• Built Kotlin apps with Firebase.",
        "Projects",
        "CraveRoute — Java, Spring Boot, Kafka, Redis  §",
        "• Food delivery platform with live tracking.",
        "• Gemini powered restaurant discovery.",
        "SkillSwap — Kotlin, Firebase, PostgreSQL  §",
        "• Peer learning Android application.",
        "Job Portal — Spring Boot, Docker, Kafka  §",
        "• Microservices hiring platform.",
        "Achievements",
        "Regional Winner — Buildathon  Certificate",
        "Skills",
        "Languages: Java, Kotlin, Python",
    ]
    y, pos = 48, {}
    for line in rows:
        page.insert_text((48, y), line, fontsize=11, fontname="hebo")
        pos[line] = y
        y += 17

    def link(text, uri):
        top = pos[text]
        page.insert_link({"kind": fitz.LINK_URI,
                          "from": fitz.Rect(48, top - 11, 520, top + 3),
                          "uri": uri})

    link("Android Intern — Zoak Tech  Jan 2026 – Mar 2026 — Certificate",
         "https://drive.google.com/file/d/exp-cert/view")
    link("CraveRoute — Java, Spring Boot, Kafka, Redis  §",
         "https://github.com/cand/craveroute")
    link("SkillSwap — Kotlin, Firebase, PostgreSQL  §",
         "https://github.com/cand/skillswap")
    link("Job Portal — Spring Boot, Docker, Kafka  §",
         "https://github.com/cand/job-portal")
    link("Regional Winner — Buildathon  Certificate",
         "https://drive.google.com/file/d/win-cert/view")
    profile = parse_resume(extract_pdf(doc.tobytes()))
    assert [p.name for p in profile.projects] == [
        "CraveRoute", "SkillSwap", "Job Portal"]
    assert profile.projects[0].github_url.endswith("/craveroute")
    assert profile.projects[1].github_url.endswith("/skillswap")
    assert profile.projects[2].github_url.endswith("/job-portal")
    assert profile.projects[0].technologies == [
        "Java", "Spring Boot", "Kafka", "Redis"]
    assert len(profile.projects[0].bullets) == 2
    assert profile.experience[0].company == "Zoak Tech"
    assert "exp-cert" in profile.experience[0].certificate_url
    assert "win-cert" in profile.achievements[0].url
    assert all(link.associated for link in profile.links)
    html = render_standalone_html(profile, "gradient-modern")
    assert html.count("View Certificate") == 2
    assert html.count("GitHub ↗") >= 3
    assert "monogram avatar" in html
