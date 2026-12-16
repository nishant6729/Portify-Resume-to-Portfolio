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
