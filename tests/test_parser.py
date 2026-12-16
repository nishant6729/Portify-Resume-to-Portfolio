"""Parser tests — run from the Portify root:  pytest tests/ -v
(backend dependencies must be installed; see README)."""
import sys
from pathlib import Path

import pymupdf as fitz
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.parser import ResumeError, extract_pdf, parse_resume  # noqa: E402

SAMPLE = (Path(__file__).resolve().parents[1]
          / "sample-resume" / "Alex_Sharma_Sample_Resume.pdf")


def make_pdf(lines: list[str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 60
    for line in lines:
        if line:
            page.insert_text((56, y), line, fontsize=11)
        y += 18
    return doc.tobytes()


def test_sample_resume_parses_end_to_end():
    profile = parse_resume(extract_pdf(SAMPLE.read_bytes()))
    assert profile.name == "Alex Sharma"
    assert profile.headline == "Full Stack Developer"
    assert profile.contact.email == "alex.sharma@example.com"
    assert "98765" in profile.contact.phone
    assert profile.contact.location == "Bengaluru, India"
    assert "linkedin.com/in/alexsharma" in profile.contact.linkedin
    assert "github.com/alexsharma" in profile.contact.github
    assert "React" in profile.skills and "FastAPI" in profile.skills
    assert len(profile.experience) == 2
    assert profile.experience[0].company == "BrightLabs"
    assert profile.experience[0].description  # bullets captured
    assert len(profile.projects) == 2
    assert "React" in profile.projects[0].technologies
    assert profile.education and "Computer Science" in profile.education[0].title
    assert len(profile.certifications) == 2
    assert len(profile.achievements) == 2
    assert profile.summary


def test_missing_sections_stay_empty_not_invented():
    pdf = make_pdf([
        "Priya Nair", "Android Developer", "priya@example.com", "",
        "Skills", "Kotlin, Jetpack Compose, Firebase",
    ])
    profile = parse_resume(extract_pdf(pdf))
    assert profile.name == "Priya Nair"
    assert profile.skills == ["Kotlin", "Jetpack Compose", "Firebase"]
    assert profile.education == []
    assert profile.projects == []
    assert profile.certifications == []


def test_non_pdf_rejected():
    with pytest.raises(ResumeError):
        extract_pdf(b"this is not a pdf at all, just some text padding.....")


def test_empty_file_rejected():
    with pytest.raises(ResumeError):
        extract_pdf(b"")


def test_scanned_pdf_without_text_rejected():
    doc = fitz.open()
    doc.new_page()  # blank page = no extractable text, like a scan
    with pytest.raises(ResumeError, match="scanned"):
        extract_pdf(doc.tobytes())


def test_password_protected_pdf_rejected():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((56, 60), "Secret Resume Content Here", fontsize=11)
    data = doc.tobytes(
        encryption=fitz.PDF_ENCRYPT_AES_256,
        owner_pw="owner", user_pw="user")
    with pytest.raises(ResumeError, match="password"):
        extract_pdf(data)
