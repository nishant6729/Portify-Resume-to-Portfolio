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
    AchievementItem,
    CertificationItem,
    ExtractedLink,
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
    r"\s*(?:[-–—·]|to)\s*"
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|\d{1,2}/\d{4}|\d{4}|Present|Current|Now)",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
BULLET_RE = re.compile(r"^\s*\u0001?\s*(?:[•\-\*▪◦·]|\?(?=\s+[A-Z]))\s+")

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


BOLD_MARKER = "\u0001"  # prefixes bold lines in extracted text


@dataclass
class LinkAnnotation:
    """A clickable hyperlink embedded in the PDF (annotation), with the
    visible anchor text it is attached to and its page number."""
    url: str
    page: int
    anchor: str = ""


@dataclass
class ExtractedResume:
    text: str
    links: list[LinkAnnotation]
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
    links: list[LinkAnnotation] = []
    for page_number, page in enumerate(doc, start=1):
        text, annotations = _page_text(page, page_number)
        pages_text.append(text)
        links.extend(annotations)
    text = "\n".join(pages_text).strip()
    if len(re.sub(r"\s", "", text)) < 40:
        raise ResumeError(
            "We could not find readable text in that PDF. It looks like a "
            "scanned/image-only resume, which Portify does not support yet. "
            "Please upload a text-based PDF exported from your resume editor.",
            422)
    return ExtractedResume(text=text, links=links, pages=doc.page_count)


def _page_text(page, page_number: int) -> tuple[str, list[LinkAnnotation]]:
    """Page text in reading order with embedded hyperlinks injected.

    Lines are extracted with their bounding boxes (PyMuPDF dict mode).
    Two-column pages are read left column then right column. Every
    hyperlink annotation is matched to the line it sits on by rectangle
    overlap, and its URL is appended to that line — so a clickable
    project title or certificate name carries its repository /
    verification URL into the structured parsing that follows, even
    when the URL is not visible as text.
    """
    lines: list[dict] = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            text = "".join(span["text"] for span in line["spans"]).strip()
            if text:
                size = max((span["size"] for span in line["spans"]),
                           default=0)
                bold = any(
                    "bold" in span["font"].lower()
                    or "semibold" in span["font"].lower()
                    or "black" in span["font"].lower()
                    or span["flags"] & 16
                    for span in line["spans"] if span["text"].strip())
                lines.append({"text": text, "bbox": line["bbox"],
                              "size": size, "bold": bold})
    if not lines:
        return page.get_text("text"), []

    annotations: list[LinkAnnotation] = []
    for link in page.get_links():
        uri = link.get("uri")
        if not uri or not uri.startswith("http"):
            continue
        rect = fitz.Rect(link["from"])
        best, best_overlap = None, 0.0
        for line in lines:
            overlap = fitz.Rect(line["bbox"]) & rect
            area = abs(overlap.width * overlap.height) \
                if not overlap.is_empty else 0.0
            if area > best_overlap:
                best, best_overlap = line, area
        anchor = best["text"] if best else ""
        annotations.append(LinkAnnotation(url=uri, page=page_number,
                                          anchor=anchor))
        if best is not None and uri not in best["text"]:
            best["text"] = f'{best["text"]} {uri}'

    ordered = _reading_order(lines, page.rect.width)
    bold_ratio = (sum(1 for l in ordered if l.get("bold"))
                  / max(len(ordered), 1))
    use_bold = bold_ratio <= 0.7
    return "\n".join(
        (BOLD_MARKER + l["text"]) if use_bold and l.get("bold")
        else l["text"] for l in ordered), annotations


def _merge_rows(lines: list[dict]) -> list[dict]:
    """Merge fragments on the same visual row (e.g. a project title on
    the left and its date right-aligned) into one line, left to right."""
    merged: list[dict] = []
    for line in sorted(lines, key=lambda l: (l["bbox"][1], l["bbox"][0])):
        if merged:
            prev = merged[-1]
            overlap = min(prev["bbox"][3], line["bbox"][3]) - \
                max(prev["bbox"][1], line["bbox"][1])
            height = max(prev["bbox"][3] - prev["bbox"][1], 1)
            if overlap > height * 0.5 and line["bbox"][0] > prev["bbox"][2] - 4:
                prev["text"] = f'{prev["text"]}  {line["text"]}'
                prev["bbox"] = (prev["bbox"][0], min(prev["bbox"][1], line["bbox"][1]),
                                max(prev["bbox"][2], line["bbox"][2]),
                                max(prev["bbox"][3], line["bbox"][3]))
                continue
        merged.append(dict(line))
    return merged


def _reading_order(lines: list[dict], page_width: float) -> list[dict]:
    """Detect a column gutter: a vertical band almost no line crosses.
    Handles equal two-column resumes and narrow-sidebar layouts alike.
    Falls back to plain top-to-bottom order for single-column pages."""
    best = None
    for fraction in [i / 20 for i in range(4, 17)]:  # 20%..80%
        split = page_width * fraction
        crossing = [l for l in lines
                    if l["bbox"][0] < split - 6 and l["bbox"][2] > split + 6]
        left = [l for l in lines if l["bbox"][2] <= split + 6]
        right = [l for l in lines if l["bbox"][0] >= split - 6]
        if len(left) >= 3 and len(right) >= 3 and len(crossing) <= 3:
            score = (len(crossing), abs(len(left) - len(right)))
            if best is None or score < best[0]:
                best = (score, left, right, crossing)
    if best is not None:
        _, left, right, crossing = best
        # A large-font name/title at the top belongs first, whichever
        # column it sits in (sidebar layouts put it in the main column).
        top = min((l["bbox"][1] for l in lines), default=0)
        big = [l for l in lines
               if l.get("size", 0) >= 15 and l["bbox"][1] < top + 90]
        if big:
            left = [l for l in left if l not in big]
            right = [l for l in right if l not in big]
            crossing = big + [l for l in crossing if l not in big]
        # Full-width header lines (name/title) come first, then columns.
        header = [l for l in crossing
                  if l["bbox"][1] < min((x["bbox"][1] for x in left + right),
                                        default=0) + 60]
        rest = [l for l in crossing if l not in header]
        # Sidebar layouts: name/headline sit at the top of the main
        # column while the sidebar starts with a heading (CONTACT...).
        # Lift the main column's pre-heading lines to the front.
        def top_lines(column):
            ordered = sorted(column, key=lambda l: l["bbox"][1])
            lifted = []
            for line in ordered[:4]:
                text = line["text"].strip()
                if _heading_key(text) or (
                        text.isupper() and len(text.split()) <= 3
                        and len(text) >= 3):
                    break
                lifted.append(line)
            return lifted
        left_top, right_top = top_lines(left), top_lines(right)
        if right_top and not left_top:
            right = [l for l in right if l not in right_top]
            return (_merge_rows(header) + _merge_rows(right_top)
                    + _merge_rows(left) + _merge_rows(right)
                    + _merge_rows(rest))
        return (_merge_rows(header) + _merge_rows(left)
                + _merge_rows(right) + _merge_rows(rest))
    return _merge_rows(lines)


def _clean(line: str) -> str:
    line = line.replace(BOLD_MARKER, "")
    return re.sub(r"\s+", " ", line).strip(" \t|•·")


def _heading_key(line: str) -> str | None:
    line = URL_RE.sub("", line.replace(BOLD_MARKER, "")).strip()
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


def parse_contact(text: str, links: list[LinkAnnotation], header: list[str]) -> Contact:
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
    urls += [_normalise_url(a.url) for a in links]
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



def _looks_like_tech_stack(line: str) -> bool:
    """A comma list of short capitalised tokens: 'Java, Spring Boot, Kafka'."""
    text = line.strip()
    if text.count(",") < 2 or text.endswith("."):
        return False
    tokens = [t.strip() for t in text.split(",") if t.strip()]
    if len(tokens) < 3 or any(len(t.split()) > 3 for t in tokens):
        return False
    capitalised = sum(1 for t in tokens if t[0].isupper() or t[0].isdigit())
    return capitalised >= len(tokens) * 0.6


def _looks_like_title(line: str, max_words: int = 8) -> bool:
    """Heuristic: a short heading-like line (project/role title), not a
    sentence fragment. Used to split entries when PDFs lose blank lines."""
    text = _clean(BULLET_RE.sub("", line))
    if not text or len(text) > 90:
        return False
    if text[-1] in ".,;":
        return False
    words = text.split()
    if len(words) > max_words:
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
                    and (re.search(
                        r"\b(b\.?tech|m\.?tech|bachelor|master|b\.?e\b|"
                        r"m\.?e\b|b\.?sc|m\.?sc|class\s+(x|xii|10|12)|"
                        r"higher secondary|secondary school|diploma|ph\.?d)\b",
                        raw, re.I)
                        or re.search(
                            r"\b(institute|university|school|college|"
                            r"board of|academy)\b", raw, re.I)):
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
            is_institution = bool(re.search(
                r"\b(institute|university|school|college|board of|"
                r"academy)\b", line, re.I))
            is_degree = bool(re.search(
                r"\b(b\.?tech|m\.?tech|bachelor|master|b\.?sc|m\.?sc|"
                r"senior secondary|secondary|class\s+(x|xii|10|12)|"
                r"diploma|ph\.?d|mba|bca|mca)\b", line, re.I))
            if is_degree and not item.title:
                item.title = line
            elif is_institution and not item.institution:
                item.institution = line
            elif not item.title:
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
                for found in URL_RE.findall(line):
                    url = _normalise_url(found)
                    if not item.certificate_url:
                        item.certificate_url = url
                    line = _clean(line.replace(found, ""))
                line = re.sub(r"\s*[—–·-]\s*certificate\s*$", "",
                              line, flags=re.I).strip(" —–-")
                if not line:
                    continue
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
        for index, raw in enumerate(block):
            is_bullet = bool(BULLET_RE.match(raw))
            line = _clean(BULLET_RE.sub("", raw))
            numbered = bool(re.match(r"^\d+[.)]\s+\S", line))
            next_line = _clean(block[index + 1]) if index + 1 < len(block) else ""
            # Title-like line followed by a tech-stack line = new
            # project, even with paragraph descriptions (no bullets)
            # and long titles.
            title_before_tech = (
                bool(group) and not is_bullet
                and _looks_like_title(raw, max_words=9)
                and (_looks_like_tech_stack(next_line)
                     or bool(re.match(r"(?i)(tech|stack|built with|tools|"
                                      r"technologies)\s*[:\-]", next_line))))
            is_bold_title = (
                raw.startswith(BOLD_MARKER)
                and not _looks_like_tech_stack(line)
                and not line.lower().startswith(
                    ("tech", "stack", "built with", "tools",
                     "github", "link", "demo", "live"))
                and not URL_RE.search(line)
                and len(line.split()) <= 10
                and not line.endswith((".", ",")))
            dash_tech_header = bool(re.match(
                r"^[^—–|·]{2,60}\s+[—–·?]\s+[^,]+(?:,[^,]+){2,}$", line))
            if group and not is_bullet and len(group) >= 2 and (
                    dash_tech_header
                    or is_bold_title
                    or title_before_tech
                    or numbered
                    or ("|" in raw and _looks_like_title(raw.split("|")[0], max_words=9))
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
                    elif url != item.github_url:
                        item.additional_links.append(url)
                elif "linkedin.com" not in low and not item.live_url:
                    item.live_url = url
                elif "linkedin.com" not in low \
                        and url not in item.additional_links:
                    item.additional_links.append(url)
                line = _clean(line.replace(found, ""))
            line = re.sub(r"\b(github|live demo|live|demo|link)\s*[:\-]\s*$",
                          "", line, flags=re.I).strip(" |-§¶↗")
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
            elif re.match(r"(tech|stack|tools|technologies|"
                          r"tech stack)\s*[:\-]", line, re.I) or (
                    re.match(r"built with\b", line, re.I)
                    and len(line.split()) <= 8):
                item.technologies = _split_skills(
                    re.sub(r"^[^:]+:\s*", "", line))
            elif _looks_like_tech_stack(line) and not item.technologies \
                    and not description and not item.bullets:
                item.technologies = _split_skills(line)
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


def parse_achievements(lines: list[str]) -> list[AchievementItem]:
    items: list[AchievementItem] = []
    for raw in lines:
        line = _clean(BULLET_RE.sub("", raw))
        if not line or line.startswith("__title__:"):
            continue
        url = ""
        for found in URL_RE.findall(line):
            url = _normalise_url(found)
            line = _clean(line.replace(found, ""))
        line = re.sub(r"\s*[—–-]?\s*certificate\s*$", "", line,
                      flags=re.I).strip(" —–-")
        if line:
            items.append(AchievementItem(name=line, url=url))
    seen, unique = set(), []
    for item in items:
        if item.name.lower() not in seen:
            seen.add(item.name.lower())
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



_CERT_DOMAINS = ("credly.com", "coursera.org", "udemy.com", "edx.org",
                 "certmetrics.com", "verify", "credential", "badgr",
                 "accredible.com", "skilljar", "google.com/certification",
                 "microsoft.com/en-us/credentials", "aws.amazon.com/certification")
_PROFESSIONAL_DOMAINS = ("behance.net", "dribbble.com", "medium.com",
                         "kaggle.com", "leetcode.com", "codechef.com",
                         "hackerrank.com", "stackoverflow.com",
                         "gitlab.com", "bitbucket.org", "researchgate.net",
                         "scholar.google", "orcid.org", "figma.com")


def classify_url(url: str) -> str:
    low = url.lower()
    path = re.sub(r"^https?://[^/]+", "", low).strip("/")
    if "github.com" in low:
        return "github_profile" if "/" not in path else "github_repo"
    if "linkedin.com" in low:
        return "linkedin"
    if any(d in low for d in _CERT_DOMAINS):
        return "certificate"
    if any(d in low for d in _PROFESSIONAL_DOMAINS):
        return "professional"
    if any(d in low for d in ("vercel.app", "netlify.app", "github.io",
                              "herokuapp.com", "railway.app", "render.com",
                              "streamlit.app", "demo")):
        return "live_demo"
    return "website"


def build_link_map(extracted: ExtractedResume, profile: Profile) -> list[ExtractedLink]:
    """Classify every URL (visible text + embedded annotations) and
    record where it was mapped. Ambiguous links stay unassigned with
    low confidence for user review — never guessed onto an entity."""
    found: dict[str, ExtractedLink] = {}
    for annotation in extracted.links:
        url = _normalise_url(annotation.url)
        found.setdefault(url, ExtractedLink(
            url=url, type=classify_url(url), page=annotation.page))
    for raw in URL_RE.findall(extracted.text):
        url = _normalise_url(raw)
        found.setdefault(url, ExtractedLink(url=url, type=classify_url(url)))

    def assign(url: str, entity: str, link_type: str | None = None) -> None:
        if not url:
            return
        link = found.setdefault(url, ExtractedLink(
            url=url, type=link_type or classify_url(url)))
        link.associated = entity
        link.confidence = "high"
        if link_type:
            link.type = link_type

    assign(profile.contact.github, "GitHub profile", "github_profile")
    assign(profile.contact.linkedin, "LinkedIn profile", "linkedin")
    assign(profile.contact.website, "Personal website", "website")
    for project in profile.projects:
        assign(project.github_url, f"Project: {project.name}", "github_repo")
        assign(project.live_url, f"Project: {project.name}", "live_demo")
        for extra in project.additional_links:
            assign(extra, f"Project: {project.name}")
    for cert in profile.certifications:
        assign(cert.url, f"Certification: {cert.name}", "certificate")
    for achievement in profile.achievements:
        assign(achievement.url, f"Achievement: {achievement.name}",
               "certificate")
    for job in profile.experience:
        assign(job.certificate_url,
               f"Experience: {job.role}", "certificate")
    for link in found.values():
        if not link.associated and link.type in (
                "github_profile", "linkedin", "professional"):
            link.confidence = "medium"
    return list(found.values())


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
    profile = Profile(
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
        achievements=parse_achievements(sections.get("achievements", [])),
        extra_sections=parse_extra_sections(sections),
    )
    profile.links = build_link_map(extracted, profile)
    return profile
