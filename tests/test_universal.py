"""Universal parsing: different professions, formats and layouts.

Every resume here is synthetic. The parser must not assume a software
developer, a fixed section set, or a fixed number of entries.
"""
import pymupdf as fitz

from app.generator import render_standalone_html
from app.parser import ExtractedResume, extract_pdf, parse_resume


def parse(text: str, links: list[str] | None = None):
    return parse_resume(ExtractedResume(text=text, links=links or [], pages=1))


DESIGNER = """Maya Kapoor
Product Designer
maya.kapoor@example.com | +91 98111 22222 | Mumbai, India
behance.net/mayakapoor | linkedin.com/in/mayakapoor

PROFESSIONAL SUMMARY
Product designer with 6 years crafting fintech and health apps.

SELECTED WORK
FinPay Mobile App — Figma, Prototyping
Redesigned onboarding, lifting activation by 32 percent.
https://www.behance.net/gallery/finpay
HealthTrack Dashboard
• Design system with 120 components.
• Accessibility audit to WCAG AA.

CORE COMPETENCIES
UX Research, Wireframing, Figma, Design Systems, Stakeholder Management

EMPLOYMENT HISTORY
Senior Product Designer — FinServe (Mar 2021 - Present)
• Lead designer for consumer banking app.
Product Designer — Studio Nine (Jun 2018 - Feb 2021)
• Shipped 14 client websites.

EDUCATION
B.Des Communication Design (2014 - 2018)
National Institute of Design

AWARDS
Best Fintech UX, DesignIndia Awards 2023
"""

BUSINESS = """Rohan Mehta
Regional Sales Manager
rohan.mehta@example.com | Delhi, India
linkedin.com/in/rohanmehta

EXECUTIVE SUMMARY
Sales leader managing a 25-member team across North India.

CAREER EXPERIENCE
Regional Sales Manager — Acme Consumer (Apr 2020 - Present)
• Grew regional revenue 48 percent in two years.
• Opened 300 new retail accounts.
Territory Sales Executive — Beta Foods (Jul 2015 - Mar 2020)
• Consistently exceeded quarterly targets.

KEY ACHIEVEMENTS
Top Regional Manager 2022
Chairman's Club Award 2021

PROFESSIONAL SKILLS
Negotiation, Team Leadership, Forecasting, CRM, Public Speaking

CERTIFICATIONS
Certified Sales Professional | Sales Institute | 2019
Credential ID: CSP-4471

EDUCATION
MBA Marketing (2013 - 2015)
Example Business School
"""

STUDENT_NO_PROJECTS = """Sara Thomas
Final-year B.Sc Physics student
sara.thomas@example.com | Kochi, India

EDUCATION
B.Sc Physics (2023 - 2026)
Example University, CGPA: 9.1/10
Class XII Science (2021 - 2023)
Example Higher Secondary School, 94%

CERTIFICATIONS
Python for Everybody | Coursera | 2024
Data Analysis Basics | Example Institute | 2025

LANGUAGES
English, Malayalam, Hindi

VOLUNTEER EXPERIENCE
Science club mentor for school students
Beach cleanup coordinator

INTERESTS
Astronomy, Chess, Carnatic music
"""

EXPERIENCED_DEV = """Daniel Osei
Senior Backend Engineer
daniel.osei@example.com | github.com/dosei | linkedin.com/in/dosei

WORK EXPERIENCE
Senior Backend Engineer — CloudWorks (Jan 2022 - Present)
• Owns payments platform processing 2M transactions daily.
Backend Engineer — DataNest (May 2019 - Dec 2021)
• Built ETL pipelines in Python and Airflow.
Software Engineer — StartHub (Jul 2017 - Apr 2019)
• Full-stack features with Django and React.

PROJECTS
ledger-lib | Go, PostgreSQL
Open-source double-entry ledger library.
GitHub: https://github.com/dosei/ledger-lib
Live: https://ledger.example.com
alert-router
• Alert routing service for on-call teams.
• Tech: Python, Redis, Docker
https://github.com/dosei/alert-router

TECHNICAL SKILLS
Languages: Go, Python, TypeScript
Platforms: AWS, Docker, Kubernetes
Databases: PostgreSQL, Redis

CERTIFICATIONS
AWS Certified Solutions Architect | Amazon | 2023
https://www.credly.com/badges/example-123

PUBLICATIONS
Scaling Payment Ledgers, Backend Weekly 2024
"""


def test_designer_resume():
    profile = parse(DESIGNER)
    assert profile.name == "Maya Kapoor"
    assert profile.headline == "Product Designer"
    assert profile.contact.website.endswith("behance.net/mayakapoor")
    assert len(profile.projects) == 2
    assert profile.projects[0].live_url.endswith("behance.net/gallery/finpay")
    assert len(profile.projects[1].bullets) == 2
    assert len(profile.experience) == 2
    assert "Figma" in profile.skills
    assert "Stakeholder Management" in profile.skills
    awards = [s for s in profile.extra_sections if s.key == "awards"]
    assert awards and "Best Fintech UX" in awards[0].items[0]
    html = render_standalone_html(profile, "creative-designer")
    assert "FinPay Mobile App" in html and "Awards" in html


def test_business_resume_no_projects():
    profile = parse(BUSINESS)
    assert profile.projects == []
    assert len(profile.experience) == 2
    assert len(profile.achievements) == 2
    assert profile.certifications[0].name == "Certified Sales Professional"
    assert profile.certifications[0].issuer == "Sales Institute"
    assert profile.certifications[0].date == "2019"
    assert profile.certifications[0].credential_id == "CSP-4471"
    html = render_standalone_html(profile, "corporate-executive")
    assert 'id="projects"' not in html  # no empty section forced
    assert "Regional Sales Manager" in html


def test_student_no_projects_no_experience():
    profile = parse(STUDENT_NO_PROJECTS)
    assert profile.projects == [] and profile.experience == []
    assert len(profile.education) == 2
    assert profile.education[0].grade  # CGPA captured
    assert len(profile.certifications) == 2
    keys = {s.key for s in profile.extra_sections}
    assert {"languages", "volunteer", "interests"} <= keys
    html = render_standalone_html(profile, "minimal-professional")
    assert "Languages" in html and "Volunteer" in html
    assert 'id="projects"' not in html


def test_experienced_dev_links_and_groups():
    profile = parse(EXPERIENCED_DEV)
    assert profile.contact.github == "https://github.com/dosei"
    assert len(profile.experience) == 3
    assert len(profile.projects) == 2
    first, second = profile.projects
    assert first.github_url == "https://github.com/dosei/ledger-lib"
    assert first.live_url == "https://ledger.example.com"
    assert second.github_url == "https://github.com/dosei/alert-router"
    assert second.live_url == ""
    assert "Python" in second.technologies
    categories = {g.category for g in profile.skill_groups}
    assert {"Languages", "Platforms", "Databases"} <= categories
    cert = profile.certifications[0]
    assert cert.issuer == "Amazon" and cert.date == "2023"
    assert "credly.com" in cert.url
    pubs = [s for s in profile.extra_sections if s.key == "publications"]
    assert pubs and "Scaling Payment Ledgers" in pubs[0].items[0]
    html = render_standalone_html(profile, "modern-developer")
    assert "GitHub ↗" in html and "Live demo ↗" in html
    assert "Languages" in html and "Publications" in html


def test_unknown_heading_preserved_not_merged():
    profile = parse("""Test Person
Researcher
test@example.com

EDUCATION
M.Sc Chemistry (2020 - 2022)
Example University

RESEARCH WORK
Synthesis of novel catalysts for green hydrogen
Conference poster at ChemConf 2024

SKILLS
Spectroscopy, Chromatography
""")
    extras = {s.key: s for s in profile.extra_sections}
    assert any("research" in k for k in extras)
    research = next(s for k, s in extras.items() if "research" in k)
    assert len(research.items) == 2
    assert profile.skills == ["Spectroscopy", "Chromatography"]


def test_unusual_line_breaks_and_hyphenation():
    profile = parse("""Jane Doe
Software Developer
jane@example.com

PROJECTS
Chat App | React, WebSockets
Real-time messaging with end-to-end encryp-
tion and offline sync support.
• Handles 5k concurrent connec-
tions per node.

SKILLS
React,
TypeScript, Node.js
""")
    assert len(profile.projects) == 1
    assert "encryption" in profile.projects[0].description
    assert "connections" in profile.projects[0].bullets[0]
    assert "TypeScript" in profile.skills


def test_two_column_pdf_reading_order():
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    left = ("Priya Nair\nData Analyst\npriya@example.com\n\n"
            "SKILLS\nPython, SQL, Tableau\nExcel, Statistics\n\n"
            "EDUCATION\nM.Sc Statistics (2019 - 2021)\nExample University\n")
    right = ("EXPERIENCE\nData Analyst — RetailCo (Jan 2022 - Present)\n"
             "• Built sales dashboards for 40 stores.\n"
             "Junior Analyst — DataWorks (Jun 2021 - Dec 2021)\n"
             "• Automated weekly reporting.\n\n"
             "PROJECTS\nSales Forecaster | Python, Prophet\n"
             "Forecasting model for store inventory.\n")
    page.insert_textbox(fitz.Rect(40, 40, 260, 800), left, fontsize=10)
    page.insert_textbox(fitz.Rect(300, 40, 555, 800), right, fontsize=10)
    profile = parse_resume(extract_pdf(doc.tobytes()))
    assert profile.name == "Priya Nair"
    assert "Python" in profile.skills and "Tableau" in profile.skills
    assert len(profile.experience) == 2
    assert len(profile.projects) == 1
    assert profile.projects[0].name == "Sales Forecaster"


def test_no_hardcoded_counts_many_entries():
    projects = "\n".join(
        f"Project Number {i}\n• Description for project {i}."
        for i in range(12))
    certs = "\n".join(f"Certificate {i} | Issuer {i} | 202{i % 5}"
                      for i in range(6))
    profile = parse(f"""Many Entries
Engineer
many@example.com

PROJECTS
{projects}

CERTIFICATIONS
{certs}
""")
    assert len(profile.projects) == 12
    assert len(profile.certifications) == 6
    html = render_standalone_html(profile, "bento-grid")
    assert html.count('<article class="card project-card">') == 12
