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
    CertificationItem,
    Contact,
    EducationItem,
    ExperienceItem,
    ExtraSection,
    Profile,
    ProjectItem,
    SkillGroup,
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
    r"(?:https?://|www\.)[^\s,;|)]+"
    r"|(?:linkedin\.com|github\.com|gitlab\.com|behance\.net|"
    r"dribbble\.com|medium\.com|kaggle\.com|leetcode\.com|"
    r"codechef\.com|hackerrank\.com|stackoverflow\.com|"
    r"instagram\.com|twitter\.com|x\.com)/[^\s,;|)]+",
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
BULLET_RE = re.compile(r"^\s*(?:[•\-\*▪◦·]|\?(?=\s+[A-Z]))\s+")

SECTION_ALIASES: dict[str, str] = {}
for _canonical, _aliases in {
    "summary": ["summary", "professional summary", "about me", "about",
                "profile", "professional profile", "objective",
                "career objective", "overview", "executive summary",
                "personal statement", "introduction"],
    "education": ["education", "academic background", "academics",
                  "educational qualifications", "qualifications",
                  "academic qualifications", "educational background",
                  "academic history"],
    "experience": ["experience", "work experience", "professional experience",
                   "employment history", "internships", "internship experience",
                   "work history", "career history", "career experience",
                   "professional background", "employment",
                   "relevant experience", "industry experience",
                   "teaching experience", "research experience"],
    "skills": ["skills", "technical skills", "core skills", "skill set",
               "technologies", "technical expertise", "tools and technologies",
               "tools & technologies", "competencies", "professional skills",
               "core competencies", "technical proficiencies",
               "areas of expertise", "key skills", "expertise",
               "technical competencies", "software skills", "tech stack"],
    "projects": ["projects", "personal projects", "featured projects",
                 "key projects", "academic projects", "selected projects",
                 "portfolio", "selected work", "side projects",
                 "notable projects", "project experience", "case studies",
                 "design projects", "creative work"],
    "certifications": ["certifications", "certificates", "certification",
                       "licenses and certifications", "licences and certifications",
                       "certifications and licenses", "professional certifications",
                       "courses", "certifications & courses", "credentials"],
    "achievements": ["achievements", "accomplishments",
                     "key achievements", "notable achievements",
                     "achievements and awards"],
    # Modelled as extra sections, rendered generically:
    "publications": ["publications", "research publications", "papers",
                     "research papers", "published work"],
    "awards": ["awards", "honors", "honours", "awards and honors",
               "honors and awards", "recognition", "awards & recognition"],
    "volunteer": ["volunteer experience", "volunteering", "community service",
                  "volunteer work", "social work", "extracurricular activities",
                  "extracurriculars", "activities"],
    "leadership": ["leadership", "leadership experience",
                   "positions of responsibility", "responsibilities",
                   "leadership and involvement"],
    "languages": ["languages", "language proficiency", "spoken languages"],
    "interests": ["interests", "hobbies", "hobbies and interests",
                  "personal interests"],
}.items():
    for _alias in _aliases:
        SECTION_ALIASES[_alias] = _canonical

EXTRA_SECTION_TITLES = {
    "publications": "Publications",
    "awards": "Awards & Honors",
    "volunteer": "Volunteer Experience",
    "leadership": "Leadership",
    "languages": "Languages",
    "interests": "Interests",
}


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
        pages_text.append(_page_text(page))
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


def _page_text(page) -> str:
    """Page text in reading order, aware of two-column layouts.

    Single-column pages keep PyMuPDF's natural order. When text blocks
    clearly form two columns (substantial blocks on both halves), the
    left column is read top-to-bottom, then the right column — so a
    sidebar resume does not interleave skills into experience.
    """
    blocks = [b for b in page.get_text("blocks") if b[4].strip()]
    if len(blocks) < 4:
        return page.get_text("text")
    mid = page.rect.width / 2
    left = [b for b in blocks if b[2] <= mid + 20]
    right = [b for b in blocks if b[0] >= mid - 20]
    spanning = [b for b in blocks if b not in left and b not in right]
    if len(left) >= 2 and len(right) >= 2 and len(spanning) <= 2:
        def column_text(column):
            ordered = sorted(column, key=lambda b: (round(b[1] / 10), b[0]))
            return "\n".join(b[4].strip() for b in ordered)
        head = column_text(spanning) if spanning else ""
        parts = [p for p in [head, column_text(left), column_text(right)] if p]
        return "\n".join(parts)
    return page.get_text("text")


def _clean(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip(" \t|•·")


def _heading_key(line: str) -> str | None:
    key = re.sub(r"[^a-z& ]", "", line.lower()).strip()
    key = re.sub(r"\s+", " ", key)
    if len(key) > 40:
        return None
    return SECTION_ALIASES.get(key)


def _join_hyphenated(lines: list[str]) -> list[str]:
    """Re-join words split across lines by PDF hyphenation."""
    joined: list[str] = []
    for line in lines:
        if joined and joined[-1].rstrip().endswith("-") \
                and line.strip() and line.strip()[0].islower():
            joined[-1] = joined[-1].rstrip()[:-1] + line.strip()
        else:
            joined.append(line)
    return joined


def _unknown_heading(line: str) -> str | None:
    """Detect a section heading we do not model (e.g. 'RESEARCH WORK'),
    so its content is preserved as an extra section instead of being
    merged into the previous one. Conservative: ALL-CAPS short lines."""
    text = line.strip().rstrip(":")
    if not text or len(text) > 42 or len(text.split()) > 5:
        return None
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 3 or not all(c.isupper() for c in letters):
        return None
    if any(ch.isdigit() for ch in text) or "@" in text:
        return None
    return text.title()


def split_sections(text: str) -> tuple[list[str], dict[str, list[str]]]:
    """Return (header lines before the first heading, {section: lines}).

    Unknown ALL-CAPS headings after the first known section become
    ``extra:<slug>`` sections, titled via the heading text itself.
    """
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw in _join_hyphenated(text.splitlines()):
        line = raw.rstrip()
        key = _heading_key(line) if line.strip() else None
        if key:
            current = key
            sections.setdefault(current, [])
            continue
        if current is not None and line.strip():
            unknown = _unknown_heading(line)
            if unknown:
                slug = re.sub(r"[^a-z0-9]+", "-", unknown.lower()).strip("-")
                current = f"extra:{slug}"
                sections.setdefault(current, [])
                sections[current].append(f"__title__:{unknown}")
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
    header_text = "\n".join(header)
    header_urls = [_normalise_url(u) for u in URL_RE.findall(header_text)]
    urls = [_normalise_url(u) for u in URL_RE.findall(text)]
    urls += [_normalise_url(u) for u in links if u.startswith("http")]
    for url in dict.fromkeys(urls):  # dedupe, keep order
        low = url.lower()
        path = re.sub(r"^https?://[^/]+", "", low).strip("/")
        if "linkedin.com" in low and not contact.linkedin:
            contact.linkedin = url
        elif "github.com" in low and not contact.github \
                and "/" not in path:
            # github.com/<user> is a profile; github.com/<user>/<repo>
            # belongs to a project and is mapped there, not here.
            contact.github = url
        elif not contact.website and "mailto:" not in low \
                and "github.com" not in low and "linkedin.com" not in low \
                and (url in header_urls
                     or any(d in low for d in (
                         "behance.net", "dribbble.com", "portfolio",
                         "vercel.app", "netlify.app", "github.io"))):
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
    if len(words) == 1 and ("-" in text or "_" in text) \
            and not text.endswith("."):
        return True  # repo-style names: alert-router, ledger_lib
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
            grade = re.search(
                r"\b(CGPA|GPA|percentage|percent)\s*[:\-]?\s*"
                r"(\d+(?:\.\d+)?\s*(?:/\s*\d+(?:\.\d+)?|%)?)"
                r"|\b(\d+(?:\.\d+)?\s*%)", line, re.I)
            if grade and not item.grade:
                item.grade = _clean(grade.group(0))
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
                    parts = re.split(r"\s+[—–·?-]\s+|\s+at\s+|,\s+", line, maxsplit=1)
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
                        and not URL_RE.search(line)
                        and not line.lower().startswith(
                            ("tech", "stack", "built with", "tools",
                             "github", "link", "demo", "live")))):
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
            is_bullet = bool(BULLET_RE.match(raw))
            line = _clean(BULLET_RE.sub("", raw))
            # Classify every URL in the block by purpose; never attach a
            # link to a project it does not belong to.
            for found in URL_RE.findall(line):
                url = _normalise_url(found)
                low = url.lower()
                if "github.com" in low:
                    if not item.github_url:
                        item.github_url = url
                elif "linkedin.com" not in low and not item.live_url:
                    item.live_url = url
                line = _clean(line.replace(found, ""))
            line = re.sub(r"\b(github|live demo|live|demo|link)\s*[:\-]\s*$",
                          "", line, flags=re.I).strip(" |-")
            if not line:
                continue
            period, rest = _period_of(line)
            if period and not item.period and item.name:
                item.period = period
                line = rest.strip(" ,|()[]-–—")
                if not line:
                    continue
            if not item.name:
                line = re.sub(r"^\d+[.)]\s+", "", line)
                # "Name | React, FastAPI" or "Name — React, FastAPI"
                parts = re.split(r"\s*[|—–·]\s*", line, maxsplit=1)
                item.name = parts[0].strip()
                if len(parts) > 1 and parts[1]:
                    item.technologies = _split_skills(parts[1])
            elif re.match(r"(tech|stack|built with|tools|technologies|"
                          r"tech stack)\b", line, re.I):
                item.technologies = _split_skills(
                    re.sub(r"^[^:]+:\s*", "", line))
            elif is_bullet:
                item.bullets.append(line)
            elif item.bullets and line[:1].islower():
                # Wrapped continuation of the previous bullet.
                item.bullets[-1] = f"{item.bullets[-1]} {line}"
            else:
                description.append(line)
        item.description = " ".join(description)
        item.link = item.live_url or item.github_url
        if item.name:
            items.append(item)
    seen, unique = set(), []
    for item in items:
        key = item.name.lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def _split_skills(text: str) -> list[str]:
    parts = re.split(r"[,;|•·/]|\s{2,}", text)
    skills = []
    for part in parts:
        skill = _clean(part).strip(".")
        if skill and len(skill) <= 40:
            skills.append(skill)
    return skills


def parse_skill_groups(lines: list[str]) -> list[SkillGroup]:
    """Skills, preserving the resume's own categories when present
    ("Languages: Python, Java"). Uncategorised skills form one group."""
    groups: list[SkillGroup] = []
    by_category: dict[str, SkillGroup] = {}

    def add(category: str, skills: list[str]) -> None:
        if not skills:
            return
        group = by_category.get(category.lower())
        if group is None:
            group = SkillGroup(category=category)
            by_category[category.lower()] = group
            groups.append(group)
        for skill in skills:
            if skill.lower() not in {x.lower() for x in group.skills}:
                group.skills.append(skill)

    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if not line:
            continue
        match = re.match(r"^([A-Za-z][A-Za-z &/]{1,30})\s*:\s*(.+)$", line)
        if match and "," in match.group(2):
            add(_clean(match.group(1)), _split_skills(match.group(2)))
        else:
            add("", _split_skills(line))
    return groups


def parse_skills(lines: list[str]) -> list[str]:
    seen, unique = set(), []
    for group in parse_skill_groups(lines):
        for skill in group.skills:
            if skill.lower() not in seen:
                seen.add(skill.lower())
                unique.append(skill)
    return unique


def parse_list(lines: list[str]) -> list[str]:
    items = []
    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if line and not line.startswith("__title__:"):
            items.append(line)
    seen, unique = set(), []
    for item in items:
        if item.lower() not in seen:
            seen.add(item.lower())
            unique.append(item)
    return unique


def parse_certifications(lines: list[str]) -> list[CertificationItem]:
    """Each certification independently: name, issuer, date,
    credential ID and verification URL when present. A new line starts
    a new certification unless it is clearly a continuation (issuer,
    date or credential line)."""
    items: list[CertificationItem] = []
    current: CertificationItem | None = None
    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if not line:
            continue
        is_continuation = bool(re.match(
            r"(issued by|issuer|credential|certificate id|valid|expires|"
            r"verify|verification)\b", line, re.I)) or line[:1].islower()
        if current is None or not is_continuation:
            current = CertificationItem()
            items.append(current)
            first_line = True
        else:
            first_line = False
        for found in URL_RE.findall(line):
            if not current.url:
                current.url = _normalise_url(found)
            line = _clean(line.replace(found, ""))
        cred = re.search(
            r"(?:credential\s*id|certificate\s*id|id)\s*[:#]\s*"
            r"([A-Za-z0-9\-]+)", line, re.I)
        if cred and not current.credential_id:
            current.credential_id = cred.group(1)
            line = _clean(line.replace(cred.group(0), ""))
        period, rest = _period_of(line)
        if period and not current.date:
            current.date = period
            line = rest
        year = re.search(r"\(?\b((?:19|20)\d{2})\)?", line)
        if year and not current.date:
            current.date = year.group(1)
            line = _clean(line.replace(year.group(0), ""))
        line = line.strip(" ,|()[]-–—")
        line = re.sub(r"^(issued by|issuer)\s*[:\-]\s*", "", line, flags=re.I)
        if not line:
            continue
        if first_line and not current.name:
            parts = re.split(r"\s*[|—–·]\s*", line, maxsplit=1)
            current.name = parts[0].strip()
            if len(parts) > 1 and parts[1]:
                current.issuer = parts[1].strip(" ,")
        elif not current.issuer:
            current.issuer = line
    items = [i for i in items if i.name]
    seen, unique = set(), []
    for item in items:
        key = (item.name.lower(), item.issuer.lower())
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def parse_extra_sections(sections: dict[str, list[str]]) -> list[ExtraSection]:
    """Publications/awards/volunteer/leadership/languages/interests and
    any unknown heading — preserved, never merged or dropped."""
    extras: list[ExtraSection] = []
    for key, lines in sections.items():
        if key in EXTRA_SECTION_TITLES:
            items = parse_list(lines)
            if items:
                extras.append(ExtraSection(
                    key=key, title=EXTRA_SECTION_TITLES[key], items=items))
        elif key.startswith("extra:"):
            title = key[6:].replace("-", " ").title()
            body = []
            for line in lines:
                if line.startswith("__title__:"):
                    title = line.split(":", 1)[1]
                else:
                    body.append(line)
            items = parse_list(body)
            if items:
                extras.append(ExtraSection(key=key, title=title, items=items))
    return extras


def parse_resume(extracted: ExtractedResume) -> Profile:
    header, sections = split_sections(extracted.text)
    contact = parse_contact(extracted.text, extracted.links, header)
    name, headline = parse_identity(header, contact)
    summary_lines = [
        _clean(BULLET_RE.sub("", line))
        for line in sections.get("summary", []) if line.strip()
    ]
    skill_groups = parse_skill_groups(sections.get("skills", []))
    skills: list[str] = []
    for group in skill_groups:
        for skill in group.skills:
            if skill.lower() not in {x.lower() for x in skills}:
                skills.append(skill)
    return Profile(
        name=name,
        headline=headline,
        summary=" ".join(summary_lines),
        contact=contact,
        education=parse_education(sections.get("education", [])),
        experience=parse_experience(sections.get("experience", [])),
        skills=skills,
        skill_groups=skill_groups,
        projects=parse_projects(sections.get("projects", [])),
        certifications=parse_certifications(sections.get("certifications", [])),
        achievements=parse_list(sections.get("achievements", [])),
        extra_sections=parse_extra_sections(sections),
    )
