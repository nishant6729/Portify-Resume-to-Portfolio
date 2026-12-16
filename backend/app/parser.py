"""Deterministic resume parsing.

Strategy (no LLM, no API key, nothing invented):
1. Extract raw text + hyperlink targets with PyMuPDF.
2. Split the text into sections by recognising common resume headings.
3. Pull contact details out with targeted regular expressions.
4. Parse each section into structured items with small, explainable rules.

Anything that cannot be found stays empty, and the portfolio generator
simply omits empty sections instead of fabricating content.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pymupdf as fitz

from .schemas import (
    Contact,
    EducationItem,
    ExperienceItem,
    Profile,
    ProjectItem,
)


class ResumeError(Exception):
    """User-facing parsing failure with an HTTP status code."""

    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"\+?\d[\d\s()\-]{7,}\d")
URL_RE = re.compile(
    r"(?:https?://|www\.)[^\s,;|)]+|(?:linkedin\.com|github\.com)/[^\s,;|)]+",
    re.IGNORECASE,
)
DATE_RE = re.compile(
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|\d{1,2}/\d{4}|\d{4})"
    r"\s*(?:[-–—]|to)\s*"
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|\d{1,2}/\d{4}|\d{4}|Present|Current|Now)",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
BULLET_RE = re.compile(r"^\s*[•\-\*▪◦·]\s+")

SECTION_ALIASES: dict[str, str] = {}
for _canonical, _aliases in {
    "summary": ["summary", "professional summary", "about me", "about",
                "profile", "objective", "career objective", "overview"],
    "education": ["education", "academic background", "academics",
                  "educational qualifications", "qualifications"],
    "experience": ["experience", "work experience", "professional experience",
                   "employment history", "internships", "internship experience",
                   "work history", "career history"],
    "skills": ["skills", "technical skills", "core skills", "skill set",
               "technologies", "technical expertise", "tools and technologies",
               "tools & technologies", "competencies", "professional skills"],
    "projects": ["projects", "personal projects", "featured projects",
                 "key projects", "academic projects", "selected projects"],
    "certifications": ["certifications", "certificates", "certification",
                       "licenses and certifications", "courses"],
    "achievements": ["achievements", "awards", "honors", "honours",
                     "awards and achievements", "accomplishments",
                     "achievements and awards"],
}.items():
    for _alias in _aliases:
        SECTION_ALIASES[_alias] = _canonical


@dataclass
class ExtractedResume:
    text: str
    links: list[str]
    pages: int


def extract_pdf(data: bytes) -> ExtractedResume:
    """Extract text and links from raw PDF bytes, with friendly failures."""
    if not data:
        raise ResumeError("The uploaded file is empty.", 400)
    if not data.lstrip().startswith(b"%PDF"):
        raise ResumeError("That file is not a PDF. Please upload a PDF resume.", 400)
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception:
        raise ResumeError(
            "We could not open that PDF — it may be corrupted. "
            "Please try exporting it again and re-upload.", 422)
    if doc.needs_pass:
        raise ResumeError(
            "That PDF is password-protected. Please remove the password "
            "and upload it again.", 422)
    if doc.page_count == 0:
        raise ResumeError("That PDF has no pages.", 422)

    pages_text: list[str] = []
    links: list[str] = []
    for page in doc:
        pages_text.append(page.get_text("text"))
        for link in page.get_links():
            uri = link.get("uri")
            if uri:
                links.append(uri)
    text = "\n".join(pages_text).strip()
    if len(re.sub(r"\s", "", text)) < 40:
        raise ResumeError(
            "We could not find readable text in that PDF. It looks like a "
            "scanned/image-only resume, which Portify does not support yet. "
            "Please upload a text-based PDF exported from your resume editor.",
            422)
    return ExtractedResume(text=text, links=links, pages=doc.page_count)


def _clean(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip(" \t|•·")


def _heading_key(line: str) -> str | None:
    key = re.sub(r"[^a-z& ]", "", line.lower()).strip()
    key = re.sub(r"\s+", " ", key)
    if len(key) > 40:
        return None
    return SECTION_ALIASES.get(key)


def split_sections(text: str) -> tuple[list[str], dict[str, list[str]]]:
    """Return (header lines before the first heading, {section: lines})."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        key = _heading_key(line) if line.strip() else None
        if key:
            current = key
            sections.setdefault(current, [])
            continue
        if current is None:
            if line.strip():
                header.append(line.strip())
        else:
            sections[current].append(line)
    return header, sections


def _normalise_url(url: str) -> str:
    url = url.strip().rstrip(".,)")
    if url.startswith("www."):
        url = "https://" + url
    elif not url.startswith("http"):
        url = "https://" + url
    return url


def parse_contact(text: str, links: list[str], header: list[str]) -> Contact:
    contact = Contact()
    email = EMAIL_RE.search(text)
    if email:
        contact.email = email.group(0)
    # Phone: search header first so dates/years in the body are not mistaken.
    for source in ["\n".join(header), text]:
        for match in PHONE_RE.finditer(source):
            candidate = match.group(0).strip()
            digits = re.sub(r"\D", "", candidate)
            if 10 <= len(digits) <= 13 and not YEAR_RE.fullmatch(candidate):
                contact.phone = candidate
                break
        if contact.phone:
            break
    urls = [_normalise_url(u) for u in URL_RE.findall(text)]
    urls += [_normalise_url(u) for u in links if u.startswith("http")]
    for url in dict.fromkeys(urls):  # dedupe, keep order
        low = url.lower()
        if "linkedin.com" in low and not contact.linkedin:
            contact.linkedin = url
        elif "github.com" in low and not contact.github:
            contact.github = url
        elif not contact.website and "mailto:" not in low:
            contact.website = url
    # Location: an explicit label wins; otherwise a "City, Region" header line.
    labelled = re.search(r"(?:location|address)\s*[:\-]\s*(.+)", text, re.I)
    if labelled:
        contact.location = _clean(labelled.group(1))[:80]
    else:
        for line in header:
            for part in re.split(r"[|•·]", line):
                part = _clean(part)
                if "@" in part or URL_RE.search(part):
                    continue
                if re.fullmatch(r"[A-Za-z .'-]+,\s*[A-Za-z .'-]+", part) \
                        and len(part) <= 50 and not PHONE_RE.search(part):
                    contact.location = part
                    break
            if contact.location:
                break
    return contact


def parse_identity(header: list[str], contact: Contact) -> tuple[str, str]:
    """Name = first plausible name line; headline = the line after it."""
    name, headline = "", ""
    name_idx = -1
    for i, line in enumerate(header[:6]):
        cleaned = _clean(line)
        if "@" in cleaned or URL_RE.search(cleaned) or PHONE_RE.search(cleaned):
            continue
        words = cleaned.split()
        if 2 <= len(words) <= 4 and all(
            re.fullmatch(r"[A-Za-z.'-]+", w) for w in words
        ):
            name, name_idx = cleaned.title() if cleaned.isupper() else cleaned, i
            break
    if name_idx >= 0:
        for line in header[name_idx + 1: name_idx + 4]:
            cleaned = _clean(re.split(r"[|•·]", line)[0])
            if not cleaned or "@" in cleaned or URL_RE.search(cleaned):
                continue
            if cleaned == contact.location or PHONE_RE.search(cleaned):
                continue
            if len(cleaned) <= 70:
                headline = cleaned
                break
    return name, headline


def _blocks(lines: list[str]) -> list[list[str]]:
    """Group section lines into blocks separated by blank lines."""
    blocks, current = [], []
    for line in lines:
        if line.strip():
            current.append(line.strip())
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    return blocks


def _period_of(line: str) -> tuple[str, str]:
    """Extract a date range from a line; return (period, line without it)."""
    match = DATE_RE.search(line)
    if match:
        period = f"{match.group(1)} – {match.group(2)}"
        rest = _clean(line[:match.start()] + " " + line[match.end():])
        return period, rest.strip(" ,|()[]-–—")
    return "", line



def _looks_like_title(line: str) -> bool:
    """Heuristic: a short heading-like line (project/role title), not a
    sentence fragment. Used to split entries when PDFs lose blank lines."""
    text = _clean(BULLET_RE.sub("", line))
    if not text or len(text) > 60:
        return False
    if text[-1] in ".,;":
        return False
    words = text.split()
    if len(words) > 8:
        return False
    if not (text[0].isupper() or text[0].isdigit()):
        return False
    if "|" in text or " — " in text or " – " in text:
        return True
    capitalised = sum(1 for w in words if w[:1].isupper() or w.isupper())
    # Titles are mostly capitalised words; description sentences are not.
    return capitalised >= max(1, (len(words) + 1) // 2)


def parse_education(lines: list[str]) -> list[EducationItem]:
    items: list[EducationItem] = []
    split_blocks: list[list[str]] = []
    for block in _blocks(lines):
        group: list[str] = []
        for raw in block:
            if group and len(group) >= 2 and not BULLET_RE.match(raw) \
                    and re.search(
                        r"\b(b\.?tech|m\.?tech|bachelor|master|b\.?e\b|"
                        r"m\.?e\b|b\.?sc|m\.?sc|class\s+(x|xii|10|12)|"
                        r"higher secondary|secondary school|diploma|ph\.?d)\b",
                        raw, re.I):
                split_blocks.append(group)
                group = []
            group.append(raw)
        if group:
            split_blocks.append(group)
    for block in split_blocks:
        item = EducationItem()
        for raw in block:
            line = _clean(BULLET_RE.sub("", raw))
            period, rest = _period_of(line)
            if period and not item.period:
                item.period = period
                line = rest
            if not line:
                continue
            if not item.title:
                item.title = line
            elif not item.institution and not BULLET_RE.match(raw):
                item.institution = line
            else:
                item.details.append(line)
        if item.title or item.institution:
            items.append(item)
    return items


def parse_experience(lines: list[str]) -> list[ExperienceItem]:
    items: list[ExperienceItem] = []
    for block in _blocks(lines):
        # A block may contain several roles when the PDF has no blank lines;
        # split it whenever a fresh "Role — Company (dates)" header appears
        # after bullet points have started.
        groups: list[list[str]] = [[]]
        seen_bullet = False
        for raw in block:
            is_bullet = bool(BULLET_RE.match(raw))
            if not is_bullet and seen_bullet and (
                    DATE_RE.search(raw)
                    or (_looks_like_title(raw) and re.search(
                        r"\b(intern|engineer|developer|analyst|designer|"
                        r"manager|architect|consultant|trainee|associate)\b",
                        raw, re.I))):
                groups.append([])
                seen_bullet = False
            if is_bullet:
                seen_bullet = True
            groups[-1].append(raw)
        for group in groups:
            item = ExperienceItem()
            for raw in group:
                line = _clean(BULLET_RE.sub("", raw))
                if BULLET_RE.match(raw):
                    if line:
                        item.description.append(line)
                    continue
                period, rest = _period_of(line)
                if period and not item.period:
                    item.period = period
                    line = rest
                if not line:
                    continue
                if not item.role:
                    # "Role — Company" / "Role at Company" / "Role, Company"
                    parts = re.split(r"\s+[—–·-]\s+|\s+at\s+|,\s+", line, maxsplit=1)
                    item.role = parts[0].strip()
                    if len(parts) > 1:
                        item.company = parts[1].strip()
                elif not item.company:
                    item.company = line
                elif not item.location and len(line) <= 40:
                    item.location = line
                else:
                    item.description.append(line)
            if item.role or item.company:
                items.append(item)
    return items


def parse_projects(lines: list[str]) -> list[ProjectItem]:
    items: list[ProjectItem] = []
    # PDFs often lose blank lines, so also split a block when a new
    # "Name | Tech, Tech" header appears after description text.
    blocks: list[list[str]] = []
    for block in _blocks(lines):
        group: list[str] = []
        seen_bullet = False
        for raw in block:
            is_bullet = bool(BULLET_RE.match(raw))
            line = _clean(BULLET_RE.sub("", raw))
            numbered = bool(re.match(r"^\d+[.)]\s+\S", line))
            # A new project starts when, after we already have content,
            # a fresh title-like header appears — with or without a
            # "| Tech" suffix, numbered or not. This is what keeps ALL
            # projects when the PDF has no blank lines between them.
            if group and not is_bullet and len(group) >= 2 and (
                    numbered
                    or ("|" in raw)
                    or ((seen_bullet or len(line.split()) <= 4)
                        and _looks_like_title(raw)
                        and not line.lower().startswith(
                            ("tech", "stack", "built with", "tools",
                             "github", "link", "demo")))):
                blocks.append(group)
                group = []
                seen_bullet = False
            if is_bullet:
                seen_bullet = True
            group.append(raw)
        if group:
            blocks.append(group)
    for block in blocks:
        item = ProjectItem()
        description: list[str] = []
        for raw in block:
            line = _clean(BULLET_RE.sub("", raw))
            url = URL_RE.search(line)
            if url and not item.link:
                item.link = _normalise_url(url.group(0))
                line = _clean(line.replace(url.group(0), ""))
            if not line:
                continue
            if not item.name:
                line = re.sub(r"^\d+[.)]\s+", "", line)
                # "Name | React, FastAPI" or "Name — React, FastAPI"
                parts = re.split(r"\s*[|—–·]\s*", line, maxsplit=1)
                item.name = parts[0].strip()
                if len(parts) > 1 and parts[1]:
                    item.technologies = _split_skills(parts[1])
            elif line.lower().startswith(("tech", "stack", "built with", "tools")):
                item.technologies = _split_skills(
                    re.sub(r"^[^:]+:\s*", "", line))
            else:
                description.append(line)
        item.description = " ".join(description)
        if item.name:
            items.append(item)
    return items


def _split_skills(text: str) -> list[str]:
    parts = re.split(r"[,;|•·/]|\s{2,}", text)
    skills = []
    for part in parts:
        skill = _clean(part).strip(".")
        if skill and len(skill) <= 40:
            skills.append(skill)
    return skills


def parse_skills(lines: list[str]) -> list[str]:
    skills: list[str] = []
    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if not line:
            continue
        # "Languages: Python, Java" -> keep the items, drop the category.
        if ":" in line and len(line.split(":", 1)[0]) <= 30:
            line = line.split(":", 1)[1]
        skills.extend(_split_skills(line))
    seen, unique = set(), []
    for skill in skills:
        if skill.lower() not in seen:
            seen.add(skill.lower())
            unique.append(skill)
    return unique[:80]


def parse_list(lines: list[str]) -> list[str]:
    items = []
    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if line:
            items.append(line)
    return items


def parse_resume(extracted: ExtractedResume) -> Profile:
    header, sections = split_sections(extracted.text)
    contact = parse_contact(extracted.text, extracted.links, header)
    name, headline = parse_identity(header, contact)
    summary_lines = [
        _clean(BULLET_RE.sub("", line))
        for line in sections.get("summary", []) if line.strip()
    ]
    return Profile(
        name=name,
        headline=headline,
        summary=" ".join(summary_lines),
        contact=contact,
        education=parse_education(sections.get("education", [])),
        experience=parse_experience(sections.get("experience", [])),
        skills=parse_skills(sections.get("skills", [])),
        projects=parse_projects(sections.get("projects", [])),
        certifications=parse_list(sections.get("certifications", [])),
        achievements=parse_list(sections.get("achievements", [])),
    )
