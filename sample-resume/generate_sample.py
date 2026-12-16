"""Generate the synthetic sample resume used for demos and tests.

Alex Sharma is a fictional person; no real personal data is included.
Run:  python generate_sample.py   (requires PyMuPDF)
"""
from pathlib import Path

import pymupdf as fitz

LINES = [
    ("Alex Sharma", 20, True),
    ("Full Stack Developer", 12, False),
    ("Bengaluru, India | alex.sharma@example.com | +91 98765 43210", 10, False),
    ("linkedin.com/in/alexsharma | github.com/alexsharma", 10, False),
    ("", 10, False),
    ("Professional Summary", 13, True),
    ("Full stack developer who builds clean, fast web products with React,", 10, False),
    ("FastAPI and PostgreSQL. I enjoy turning ambiguous problems into simple,", 10, False),
    ("reliable software and shipping it with tests.", 10, False),
    ("", 10, False),
    ("Technical Skills", 13, True),
    ("Languages: Python, TypeScript, JavaScript, SQL", 10, False),
    ("Frontend: React, Tailwind CSS, HTML, CSS", 10, False),
    ("Backend: FastAPI, Node.js, REST APIs, PostgreSQL, Redis", 10, False),
    ("Tools: Git, Docker, GitHub Actions, Figma", 10, False),
    ("", 10, False),
    ("Work Experience", 13, True),
    ("Software Engineer - BrightLabs (Jan 2024 - Present)", 11, True),
    ("- Built a customer analytics dashboard used by 40+ internal teams.", 10, False),
    ("- Cut API response time by 55% by adding Redis caching and query tuning.", 10, False),
    ("- Led migration of the billing module to FastAPI with zero downtime.", 10, False),
    ("", 10, False),
    ("Software Engineering Intern - DataNest (Jun 2023 - Dec 2023)", 11, True),
    ("- Shipped CSV import and validation for 10,000-row datasets.", 10, False),
    ("- Wrote unit and integration tests that raised coverage from 41% to 78%.", 10, False),
    ("", 10, False),
    ("Projects", 13, True),
    ("Career Platform | React, FastAPI, PostgreSQL", 11, True),
    ("A job-matching platform with resume parsing, skill-based search and", 10, False),
    ("application tracking for students and early-career engineers.", 10, False),
    ("", 10, False),
    ("Analytics Dashboard | TypeScript, D3.js, Redis", 11, True),
    ("Real-time product analytics with custom charts, saved views and", 10, False),
    ("scheduled email reports for non-technical stakeholders.", 10, False),
    ("", 10, False),
    ("Education", 13, True),
    ("B.Tech, Computer Science (2020 - 2024)", 11, True),
    ("Riverdale Institute of Technology", 10, False),
    ("- CGPA 8.7/10; final-year project on document understanding.", 10, False),
    ("", 10, False),
    ("Certifications", 13, True),
    ("- AWS Certified Cloud Practitioner (2024)", 10, False),
    ("- Meta Front-End Developer Professional Certificate (2023)", 10, False),
    ("", 10, False),
    ("Achievements", 13, True),
    ("- Winner, Smart India Hackathon 2023 (internal round)", 10, False),
    ("- Ranked in the top 5% of 12,000 participants in CodeFest 2023", 10, False),
]


def main() -> None:
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4
    y = 48
    for text, size, bold in LINES:
        if y > 800:
            page = doc.new_page(width=595, height=842)
            y = 48
        if text:
            page.insert_text(
                (56, y), text, fontsize=size,
                fontname="hebo" if bold else "helv")
        y += size + 5
    out = Path(__file__).with_name("Alex_Sharma_Sample_Resume.pdf")
    doc.save(out)
    print(f"Wrote {out} ({doc.page_count} page(s))")


if __name__ == "__main__":
    main()
