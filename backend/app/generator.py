"""Generate a standalone portfolio website from a structured Profile.

The same HTML is used for the editor live preview, the full-page view and
the downloadable ZIP, so what the user customizes is exactly what they
download. Empty sections are omitted entirely — nothing is invented.

Presentation = template (layout family + palette + typography) layered
with the user's Customization (colours, fonts, layout, sections, hero,
nav, doodles). Resume data stays untouched by both.
"""
from __future__ import annotations

import html
import re
import io
import json
import re
import zipfile

from .schemas import Customization, Profile
from .skill_icons import icon_url
from .templates import Template, get_template

# Curated professional fonts the editor offers: name -> Google Fonts query.
FONT_CATALOG: dict[str, str] = {
    "Fraunces": "Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700",
    "Playfair Display": "Playfair+Display:wght@500;600;700;800",
    "Cormorant Garamond": "Cormorant+Garamond:wght@500;600;700",
    "Sora": "Sora:wght@400;500;600;700;800",
    "Space Grotesk": "Space+Grotesk:wght@400;500;600;700",
    "Archivo": "Archivo:wght@400;500;600;700;800",
    "Archivo Black": "Archivo+Black",
    "Inter": "Inter:wght@300;400;500;600;700;800",
    "Source Sans 3": "Source+Sans+3:wght@400;600;700",
    "Source Serif 4": "Source+Serif+4:opsz,wght@8..60,400;8..60,600",
    "JetBrains Mono": "JetBrains+Mono:wght@400;600;800",
    "DM Sans": "DM+Sans:wght@400;500;700",
    "DM Serif Display": "DM+Serif+Display",
    "Manrope": "Manrope:wght@400;500;600;700;800",
    "Poppins": "Poppins:wght@400;500;600;700",
    "Lora": "Lora:wght@400;500;600;700",
    "Work Sans": "Work+Sans:wght@400;500;600;700",
    "IBM Plex Sans": "IBM+Plex+Sans:wght@400;500;600;700",
    "IBM Plex Mono": "IBM+Plex+Mono:wght@400;600",
    "Libre Baskerville": "Libre+Baskerville:wght@400;700",
}

_HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")


def _colour(value: str | None) -> str | None:
    return value if value and _HEX.match(value.strip()) else None


def linkify(text: str) -> str:
    """Escape text and turn any visible URL into a clickable link."""
    escaped = esc(text)
    return re.sub(
        r"https?://[^\s<]+",
        lambda m: (f'<a href="{m.group(0)}" target="_blank" '
                   f'rel="noreferrer">{m.group(0)}</a>'),
        escaped)


def esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def _initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "P"


# --- Hand-drawn doodles (inline SVG, stroke = currentColor -> theme accent)
_DOODLE_ARROW = (
    '<svg class="doodle doodle-arrow" viewBox="0 0 90 60" fill="none" '
    'aria-hidden="true"><path d="M6 8 C 34 30, 58 38, 78 34" '
    'stroke="currentColor" stroke-width="3" stroke-linecap="round"/>'
    '<path d="M66 24 L79 34 L64 42" stroke="currentColor" '
    'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
_DOODLE_STAR = (
    '<svg class="doodle doodle-star" viewBox="0 0 40 40" fill="none" '
    'aria-hidden="true"><path d="M20 3 L23 16 L37 20 L23 24 L20 37 '
    'L17 24 L3 20 L17 16 Z" stroke="currentColor" stroke-width="2.4" '
    'stroke-linejoin="round"/></svg>'
)
_DOODLE_UNDERLINE = (
    '<svg class="doodle doodle-underline" viewBox="0 0 220 14" '
    'preserveAspectRatio="none" fill="none" aria-hidden="true">'
    '<path d="M3 10 C 60 3, 150 3, 217 8" stroke="currentColor" '
    'stroke-width="4" stroke-linecap="round"/></svg>'
)
_DOODLE_CIRCLE = (
    '<svg class="doodle doodle-circle" viewBox="0 0 120 60" fill="none" '
    'aria-hidden="true"><path d="M60 6 C 95 4, 114 14, 112 30 '
    'C 110 48, 82 56, 52 54 C 24 52, 6 44, 8 29 C 10 13, 38 5, 72 7" '
    'stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'
)
_DOODLE_SCRIBBLE = (
    '<svg class="doodle doodle-scribble" viewBox="0 0 120 24" fill="none" '
    'aria-hidden="true"><path d="M3 14 q10-12 20 0 t20 0 t20 0 t20 0 '
    't20 0" stroke="currentColor" stroke-width="3" '
    'stroke-linecap="round"/></svg>'
)


def _skill_chip(skill: str) -> str:
    url = icon_url(skill)
    if url:
        icon = (f'<span class="skill-icon"><img src="{esc(url)}" alt="" '
                f'loading="lazy" onerror="this.parentNode.remove()" /></span>')
    else:
        icon = (f'<span class="skill-icon skill-letter">'
                f'{esc(skill.strip()[:1].upper())}</span>')
    return f'<span class="skill">{icon}{esc(skill)}</span>'


def _tag(tech: str) -> str:
    url = icon_url(tech)
    icon = (f'<img class="tag-icon" src="{esc(url)}" alt="" loading="lazy" '
            f'onerror="this.remove()" />') if url else ""
    return f'<span class="tag">{icon}{esc(tech)}</span>'


def _heading(cust: Customization, key: str, eyebrow: str, default: str) -> str:
    title = cust.sections.titles.get(key) or default
    underline = _DOODLE_UNDERLINE if cust.doodles.enabled else ""
    return (f'<p class="eyebrow">{esc(eyebrow)}</p>'
            f'<h2 class="section-title">{esc(title)}{underline}</h2>')




AVATAR_STYLES = {
    "gradient": ("linear-gradient(135deg,#7c3aed,#f97316)", "#fff", "28%"),
    "ring": ("transparent", "var(--accent)", "50%"),
    "blob": ("linear-gradient(135deg,#06b6d4,#3b82f6)", "#fff", "58% 42% 55% 45% / 55% 58% 42% 45%"),
    "sunset": ("linear-gradient(160deg,#f59e0b,#ef4444,#ec4899)", "#fff", "50%"),
    "ocean": ("linear-gradient(160deg,#0ea5e9,#2563eb)", "#fff", "24%"),
    "forest": ("linear-gradient(160deg,#22c55e,#166534)", "#fff", "50% 50% 50% 12%"),
    "mono": ("#111827", "#f9fafb", "16%"),
    "neon": ("#0f172a", "#22d3ee", "50%"),
    "peach": ("linear-gradient(160deg,#fda4af,#fb923c)", "#7c2d12", "42%"),
    "royal": ("linear-gradient(160deg,#4338ca,#7c3aed)", "#fde68a", "50% 12% 50% 12%"),
    "minimal": ("var(--surface)", "var(--heading)", "50%"),
}


# Illustrated character avatars: (bg, skin, hair, shirt, hair_style, accessory)
CHARACTER_AVATARS = {
    "char-1": ("#ffe8d6", "#f2c29b", "#2b2118", "#6c4cf1", "short", "none"),
    "char-2": ("#dbeafe", "#c68642", "#171310", "#0ea5e9", "curly", "glasses"),
    "char-3": ("#fce7f3", "#f6d7b8", "#5b3a1e", "#ec4899", "long", "none"),
    "char-4": ("#dcfce7", "#8d5524", "#0f0d0b", "#16a34a", "short", "cap"),
    "char-5": ("#ede9fe", "#f2c29b", "#3b2f2f", "#f59e0b", "bun", "glasses"),
    "char-6": ("#fee2e2", "#e0ac69", "#1f2937", "#ef4444", "spiky", "headphones"),
    "char-7": ("#fef9c3", "#c68642", "#402a12", "#0891b2", "long", "none"),
    "char-8": ("#e0e7ff", "#f6d7b8", "#111827", "#111827", "curly", "headphones"),
}


def _character_svg(style: str) -> str:
    bg, skin, hair, shirt, hair_style, accessory = CHARACTER_AVATARS[style]
    hair_svg = {
        "short": f'<path d="M32 50 a18 18 0 0 1 36 0 Z" fill="{hair}"/>',
        "curly": "".join(
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="{hair}"/>'
            for cx, cy in [(36, 36), (46, 30), (57, 30), (66, 37), (40, 42), (62, 42)]),
        "long": (f'<path d="M30 78 V46 a20 20 0 0 1 40 0 V78 h-9 V48 a11 11 0 0 0 -22 0 V78 Z" fill="{hair}"/>'),
        "bun": (f'<circle cx="50" cy="24" r="8" fill="{hair}"/>'
                f'<path d="M32 50 a18 18 0 0 1 36 0 Z" fill="{hair}"/>'),
        "spiky": f'<path d="M33 44 l4 -14 l6 9 l5 -13 l6 11 l6 -10 l4 12 l4 -6 l0 11 a18 14 0 0 0 -35 0 Z" fill="{hair}"/>',
    }[hair_style]
    accessory_svg = {
        "none": "",
        "glasses": ('<g fill="none" stroke="#1f2937" stroke-width="2.4">'
                    '<circle cx="42" cy="52" r="6.5"/><circle cx="58" cy="52" r="6.5"/>'
                    '<path d="M48.5 52 h3"/></g>'),
        "cap": (f'<path d="M31 40 a19 15 0 0 1 38 0 Z" fill="{shirt}"/>'
                f'<path d="M28 42 h44 a3 3 0 0 1 -3 4 H31 a3 3 0 0 1 -3 -4 Z" fill="{shirt}"/>'),
        "headphones": ('<path d="M31 54 a19 19 0 0 1 38 0" fill="none" stroke="#1f2937" stroke-width="4"/>'
                       '<rect x="27" y="50" width="8" height="14" rx="3.5" fill="#1f2937"/>'
                       '<rect x="65" y="50" width="8" height="14" rx="3.5" fill="#1f2937"/>'),
    }[accessory]
    return (
        '<svg viewBox="0 0 100 100" width="100%" height="100%" aria-hidden="true">'
        f'<rect width="100" height="100" fill="{bg}"/>'
        f'<circle cx="82" cy="18" r="3" fill="{shirt}" opacity=".5"/>'
        f'<circle cx="16" cy="28" r="2.4" fill="{shirt}" opacity=".5"/>'
        f'<path d="M22 100 a28 24 0 0 1 56 0 Z" fill="{shirt}"/>'
        f'<path d="M42 82 h16 l-8 9 Z" fill="{skin}"/>'
        f'<rect x="45" y="66" width="10" height="12" rx="4" fill="{skin}"/>'
        f'<circle cx="50" cy="52" r="18" fill="{skin}"/>'
        f'{hair_svg}'
        '<circle cx="43" cy="53" r="2" fill="#26221f"/>'
        '<circle cx="57" cy="53" r="2" fill="#26221f"/>'
        '<path d="M44 61 q6 5 12 0" fill="none" stroke="#26221f" '
        'stroke-width="2.4" stroke-linecap="round"/>'
        '<circle cx="37" cy="59" r="3" fill="#f9a8a8" opacity=".65"/>'
        '<circle cx="63" cy="59" r="3" fill="#f9a8a8" opacity=".65"/>'
        f'{accessory_svg}</svg>')



def _avatar_html(profile: Profile, cust: Customization) -> str:
    if not cust.hero.show_monogram:
        return ""
    style = cust.hero.avatar_style or "gradient"
    initials = esc(_initials(profile.name))
    if style in CHARACTER_AVATARS:
        return (f'<div class="monogram avatar character" aria-hidden="true" '
                f'style="border-radius:28%;overflow:hidden;padding:0;'
                f'width:250px;height:250px;max-width:60vw">'
                f'{_character_svg(style)}</div>')
    if style == "monogram" or style not in AVATAR_STYLES:
        return f'<div class="monogram" aria-hidden="true">{initials}</div>'
    background, color, radius = AVATAR_STYLES[style]
    border = ("border:3px solid var(--accent);"
              if style in ("ring", "minimal") else "")
    glow = ("box-shadow:0 0 0 4px rgba(34,211,238,.25),"
            "0 18px 40px rgba(34,211,238,.35);"
            if style == "neon" else "")
    return (f'<div class="monogram avatar" aria-hidden="true" '
            f'style="background:{background};color:{color};'
            f'border-radius:{radius};{border}{glow}">{initials}</div>')


def render_html(profile: Profile, template_id: str | None = None,
                customization: Customization | None = None) -> str:
    tpl = get_template(template_id)
    cust = customization or Customization()
    c = profile.contact
    name = profile.name or "Your Name"
    hidden = set(cust.sections.hidden)

    nav_items = []
    for key, label, present in [
        ("about", "About", bool(profile.summary)),
        ("experience", "Experience", bool(profile.experience)),
        ("projects", "Projects", bool(profile.projects)),
        ("skills", "Skills", bool(profile.skills)),
        ("education", "Education", bool(profile.education)),
        ("contact", "Contact", True),
    ]:
        if present and key not in hidden:
            title = cust.sections.titles.get(key) or label
            nav_items.append(f'<a href="#{key}">{esc(title)}</a>')
    nav = "".join(nav_items)

    socials = []
    if cust.hero.show_socials:
        if c.linkedin:
            socials.append(f'<a class="chip" href="{esc(c.linkedin)}" target="_blank" rel="noreferrer">LinkedIn ↗</a>')
        if c.github:
            socials.append(f'<a class="chip" href="{esc(c.github)}" target="_blank" rel="noreferrer">GitHub ↗</a>')
        if c.website:
            socials.append(f'<a class="chip" href="{esc(c.website)}" target="_blank" rel="noreferrer">Website ↗</a>')
        if c.email:
            socials.append(f'<a class="chip" href="mailto:{esc(c.email)}">{esc(c.email)}</a>')

    ctas = ""
    if cust.hero.show_cta:
        buttons = []
        if profile.projects and "projects" not in hidden:
            buttons.append('<a class="cta cta-primary" href="#projects">View my work</a>')
        if c.email:
            buttons.append(f'<a class="cta cta-ghost" href="mailto:{esc(c.email)}">Get in touch</a>')
        if buttons:
            ctas = f'<div class="cta-row">{"".join(buttons)}</div>'

    meta_bits = [b for b in [c.location, c.phone] if b]
    hero_meta = " &nbsp;·&nbsp; ".join(esc(b) for b in meta_bits)

    doodles = ""
    if cust.doodles.enabled and cust.doodles.style != "minimal":
        doodles = _DOODLE_ARROW + _DOODLE_STAR
        if cust.doodles.style == "playful":
            doodles += _DOODLE_CIRCLE + _DOODLE_SCRIBBLE

    sections: dict[str, str] = {}

    if profile.summary:
        sections["about"] = f"""
    <section id="about" class="section reveal">
      {_heading(cust, "about", "01 — About", "About me")}
      <div class="about-grid">
        <p class="lead">{esc(profile.summary)}</p>
        <aside class="about-side">
          {f'<p><span>Based in</span>{esc(c.location)}</p>' if c.location else ''}
          {f'<p><span>Focus</span>{esc(profile.headline)}</p>' if profile.headline else ''}
          {f'<p><span>Projects</span>{len(profile.projects)} featured below</p>' if profile.projects else ''}
        </aside>
      </div>
    </section>"""

    if profile.experience:
        cards = []
        for job in profile.experience:
            bullets = "".join(f"<li>{linkify(d)}</li>" for d in job.description)
            sub = " · ".join(x for x in [job.company, job.location] if x)
            cards.append(f"""
        <article class="timeline-item">
          <div class="timeline-dot"></div>
          <div class="card">
            <div class="card-head">
              <h3>{esc(job.role)}</h3>
              {f'<span class="period">{esc(job.period)}</span>' if job.period else ''}
            </div>
            {f'<p class="sub">{esc(sub)}'
             f'{" · " + esc(job.employment_type) if job.employment_type and job.employment_type.lower() not in sub.lower() else ""}</p>' if sub else ''}
            {f'<ul>{bullets}</ul>' if bullets else ''}
            {f'<p style="margin-top:.6rem"><a class="project-link" href="{esc(job.certificate_url)}" target="_blank" rel="noreferrer">View Certificate ↗</a></p>' if job.certificate_url else ''}
          </div>
        </article>""")
        sections["experience"] = f"""
    <section id="experience" class="section reveal">
      {_heading(cust, "experience", "02 — Journey", "Experience")}
      <div class="timeline">{''.join(cards)}</div>
    </section>"""

    if profile.projects:
        cards = []
        for project in profile.projects:
            tags = "".join(_tag(t) for t in project.technologies)
            bullets = "".join(f"<li>{esc(b)}</li>" for b in project.bullets)
            buttons = []
            if project.github_url:
                buttons.append(
                    f'<a class="project-link" href="{esc(project.github_url)}" '
                    f'target="_blank" rel="noreferrer">GitHub ↗</a>')
            if project.live_url:
                buttons.append(
                    f'<a class="project-link" href="{esc(project.live_url)}" '
                    f'target="_blank" rel="noreferrer">Live demo ↗</a>')
            for extra in project.additional_links:
                buttons.append(
                    f'<a class="project-link" href="{esc(extra)}" '
                    f'target="_blank" rel="noreferrer">Link ↗</a>')
            if not buttons and project.link:
                buttons.append(
                    f'<a class="project-link" href="{esc(project.link)}" '
                    f'target="_blank" rel="noreferrer">View project ↗</a>')
            title_url = project.github_url or project.live_url or project.link
            title_html = (
                f'<a class="project-title-link" href="{esc(title_url)}" '
                f'target="_blank" rel="noreferrer">{esc(project.name)} ↗</a>'
                if title_url else esc(project.name))
            cards.append(f"""
        <article class="card project-card">
          <div class="project-mark">{esc(_initials(project.name))}</div>
          <div class="card-head"><h3>{title_html}</h3>
          {f'<span class="period">{esc(project.period)}</span>' if project.period else ''}</div>
          {f'<p>{linkify(project.description)}</p>' if project.description else ''}
          {f'<ul>{bullets}</ul>' if bullets else ''}
          {f'<div class="tags">{tags}</div>' if tags else ''}
          {f'<div class="project-links">{"".join(buttons)}</div>' if buttons else ''}
        </article>""")
        sections["projects"] = f"""
    <section id="projects" class="section reveal">
      {_heading(cust, "projects", "03 — Work", "Featured projects")}
      <div class="grid project-grid">{''.join(cards)}</div>
    </section>"""

    if profile.skills:
        groups = [g for g in profile.skill_groups if g.skills]
        if len(groups) > 1 or (groups and groups[0].category):
            body = "".join(
                f'<div class="skill-group">'
                f'{f"<h3>{esc(g.category)}</h3>" if g.category else ""}'
                f'<div class="skills">'
                f'{"".join(_skill_chip(s) for s in g.skills)}</div></div>'
                for g in groups)
        else:
            chips = "".join(_skill_chip(s) for s in profile.skills)
            body = f'<div class="skills">{chips}</div>'
        sections["skills"] = f"""
    <section id="skills" class="section reveal">
      {_heading(cust, "skills", "04 — Toolkit", "Skills")}
      {body}
    </section>"""

    if profile.education:
        cards = []
        for edu in profile.education:
            details = "".join(f"<li>{esc(d)}</li>" for d in edu.details)
            cards.append(f"""
        <article class="card">
          <div class="card-head">
            <h3>{esc(edu.title)}</h3>
            {f'<span class="period">{esc(edu.period)}</span>' if edu.period else ''}
          </div>
          {f'<p class="sub">{esc(edu.institution)}</p>' if edu.institution else ''}
          {f'<ul>{details}</ul>' if details else ''}
        </article>""")
        sections["education"] = f"""
    <section id="education" class="section reveal">
      {_heading(cust, "education", "05 — Education", "Education")}
      <div class="stack">{''.join(cards)}</div>
    </section>"""

    if profile.certifications and "certifications" not in hidden:
        award_icon = (
            '<svg class="cert-icon" viewBox="0 0 24 24" fill="none" '
            'aria-hidden="true"><circle cx="12" cy="9" r="6" '
            'stroke="currentColor" stroke-width="2"/>'
            '<path d="M8.5 14 L7 22 L12 19 L17 22 L15.5 14" '
            'stroke="currentColor" stroke-width="2" '
            'stroke-linejoin="round"/></svg>')
        cards = []
        for cert in profile.certifications:
            meta = " · ".join(x for x in [cert.issuer, cert.date] if x)
            button = (f'<a class="cta cta-primary cert-button" '
                      f'href="{esc(cert.url)}" target="_blank" '
                      f'rel="noreferrer">View Certificate ↗</a>'
                      if cert.url else "")
            cred = (f'<p class="sub">Credential ID: '
                    f'{esc(cert.credential_id)}</p>'
                    if cert.credential_id else "")
            cards.append(f"""
        <article class="card cert-card">
          {award_icon}
          <h3>{esc(cert.name)}</h3>
          {f'<p class="sub">{esc(meta)}</p>' if meta else ''}
          {cred}
          {button}
        </article>""")
        sections["certifications"] = f"""
    <section id="certifications" class="section reveal">
      {_heading(cust, "certifications", "Credentials", "Certifications")}
      <div class="grid cert-grid">{''.join(cards)}</div>
    </section>"""

    extras = []
    if profile.achievements and "achievements" not in hidden:
        rows = []
        for achievement in profile.achievements:
            button = (f' <a class="project-link" href="{esc(achievement.url)}" '
                      f'target="_blank" rel="noreferrer">View Certificate ↗</a>'
                      if achievement.url else "")
            rows.append(f"<li>{linkify(achievement.name)}{button}</li>")
        extras.append(f'<div class="card"><h3>{esc(cust.sections.titles.get("achievements") or "Achievements")}</h3><ul>{"".join(rows)}</ul></div>')
    if extras:
        sections["highlights"] = f"""
    <section id="highlights" class="section reveal">
      {_heading(cust, "highlights", "06 — Highlights", "Achievements")}
      <div class="grid">{''.join(extras)}</div>
    </section>"""

    for extra in profile.extra_sections:
        if not extra.items:
            continue
        rows = "".join(f"<li>{esc(x)}</li>" for x in extra.items)
        sections[extra.key] = f"""
    <section id="{esc(extra.key)}" class="section reveal">
      {_heading(cust, extra.key, extra.title, extra.title)}
      <div class="card"><ul>{rows}</ul></div>
    </section>"""

    contact_rows = []
    if c.email:
        contact_rows.append(
            f'<a class="contact-row" href="mailto:{esc(c.email)}">'
            f'<span>Email</span><strong>{esc(c.email)}</strong></a>')
    if c.phone:
        contact_rows.append(
            f'<a class="contact-row" href="tel:{esc(c.phone)}">'
            f'<span>Phone</span><strong>{esc(c.phone)}</strong></a>')
    if c.location:
        contact_rows.append(
            f'<div class="contact-row"><span>Location</span>'
            f'<strong>{esc(c.location)}</strong></div>')
    if c.linkedin:
        contact_rows.append(
            f'<a class="contact-row" href="{esc(c.linkedin)}" target="_blank" '
            f'rel="noreferrer"><span>LinkedIn</span><strong>Connect ↗</strong></a>')
    if c.github:
        contact_rows.append(
            f'<a class="contact-row" href="{esc(c.github)}" target="_blank" '
            f'rel="noreferrer"><span>GitHub</span><strong>View code ↗</strong></a>')
    if c.website:
        contact_rows.append(
            f'<a class="contact-row" href="{esc(c.website)}" target="_blank" '
            f'rel="noreferrer"><span>Website</span><strong>Visit ↗</strong></a>')
    sections["contact"] = f"""
    <section id="contact" class="section reveal">
      {_heading(cust, "contact", "Contact", "Let's build something together")}
      <div class="stack">{''.join(contact_rows) or '<p>Contact details were not present in the resume.</p>'}</div>
    </section>"""

    from .schemas import DEFAULT_SECTION_ORDER
    ordered_keys = [k for k in cust.sections.order if k in sections]
    for key in sections:
        if key in ordered_keys:
            continue
        default_index = (DEFAULT_SECTION_ORDER.index(key)
                         if key in DEFAULT_SECTION_ORDER
                         else len(DEFAULT_SECTION_ORDER))
        insert_at = len(ordered_keys)
        for position, existing in enumerate(ordered_keys):
            existing_index = (DEFAULT_SECTION_ORDER.index(existing)
                              if existing in DEFAULT_SECTION_ORDER
                              else len(DEFAULT_SECTION_ORDER))
            if existing_index > default_index:
                insert_at = position
                break
        ordered_keys.insert(insert_at, key)
    body_sections = "".join(
        sections[k] for k in ordered_keys if k not in hidden)

    font_families = [tpl.google_fonts]
    for chosen in (cust.typography.heading_font, cust.typography.body_font):
        if chosen in FONT_CATALOG:
            font_families.append(FONT_CATALOG[chosen])
    fonts_query = "&family=".join(dict.fromkeys(font_families))

    hero_html = ""
    if "hero" not in hidden:
        art = ""
        if cust.hero.show_monogram:
            art = f"""
    <div class="hero-art reveal" aria-hidden="true">
      <div class="orb"></div>
      {_avatar_html(profile, cust)}
    </div>"""
        hero_html = f"""
  <section class="hero">
    <div class="window-bar" aria-hidden="true"><span></span><span></span><span></span></div>
    {doodles}
    <div class="hero-copy reveal">
      <p class="eyebrow">Hello, I'm</p>
      <h1>{esc(name)}</h1>
      {f'<p class="headline">{esc(profile.headline)}</p>' if profile.headline else ''}
      {f'<p class="hero-meta">{hero_meta}</p>' if hero_meta else ''}
      {ctas}
      <div class="chips">{''.join(socials)}</div>
    </div>{art}
  </section>"""

    brand = (f'<span class="brand-mark">{esc(_initials(name))}</span>'
             + (f'<span class="brand-name">{esc(name)}</span>'
                if cust.nav.show_name else ""))
    nav_html = ""
    if cust.nav.position != "hidden":
        nav_html = f"""
<header class="nav">
  <a class="brand" href="#top">{brand}</a>
  <nav>{nav}</nav>
</header>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(name)}{f' — {esc(profile.headline)}' if profile.headline else ''}</title>
<meta name="description" content="{esc(profile.summary[:160])}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family={fonts_query}&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="styles.css" />
</head>
<body class="layout-{tpl.layout} tpl-{tpl.id}" data-template="{tpl.id}">
{nav_html}
<main id="top">
  {hero_html}
  {body_sections}
</main>
<footer>
  <p>© <span id="year"></span> {esc(name)} · Portfolio generated with Portify from a resume PDF.</p>
</footer>
<script src="script.js"></script>
</body>
</html>
"""


BASE_CSS = """:root{
  --bg:#faf7f2; --surface:#ffffff; --ink:#17141f; --muted:#6b6478;
  --accent:#6c4cf1; --accent-2:#ff7a59; --line:#e8e1d5;
  --radius:20px; --shadow:0 18px 45px rgba(23,20,31,.08);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:var(--font-body),system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.65}
h1,h2{font-family:var(--font-display),Georgia,serif;font-weight:600;line-height:1.05;margin:0}
h2{font-size:clamp(1.9rem,4vw,2.7rem);margin-bottom:1.4rem}
h3{margin:0 0 .35rem;font-size:1.12rem}
p{margin:0}
a{color:inherit}
.nav{position:sticky;top:0;z-index:10;display:flex;justify-content:space-between;
  align-items:center;gap:1rem;padding:.9rem clamp(1.1rem,5vw,3.5rem);
  background:rgba(250,247,242,.88);backdrop-filter:blur(12px);
  border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:.6rem;font-weight:700;text-decoration:none}
.brand-mark{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;
  background:linear-gradient(135deg,var(--accent),var(--accent-2));color:#fff;font-size:.8rem}
.nav nav{display:flex;gap:1.4rem;flex-wrap:wrap}
.nav nav a{text-decoration:none;color:var(--muted);font-weight:500;font-size:.95rem}
.nav nav a:hover{color:var(--accent)}
main{max-width:1080px;margin:0 auto;padding:0 clamp(1.1rem,5vw,2rem)}
.hero{display:grid;grid-template-columns:1.35fr .85fr;gap:2.5rem;align-items:center;
  padding:clamp(3rem,9vw,6rem) 0 3.5rem}
.eyebrow{text-transform:uppercase;letter-spacing:.16em;font-size:.78rem;
  font-weight:700;color:var(--accent);margin-bottom:.8rem}
.hero h1{font-size:clamp(2.8rem,7vw,4.8rem)}
.headline{font-size:clamp(1.15rem,2.6vw,1.5rem);color:var(--muted);margin-top:.9rem}
.hero-meta{color:var(--muted);margin-top:.6rem}
.chips{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.6rem}
.chip{padding:.55rem 1rem;border:1px solid var(--line);border-radius:999px;
  background:var(--surface);text-decoration:none;font-weight:600;font-size:.9rem;
  transition:transform .2s,border-color .2s}
.chip:hover{transform:translateY(-2px);border-color:var(--accent);color:var(--accent)}
.hero-art{position:relative;min-height:300px;display:grid;place-items:center}
.orb{position:absolute;width:min(320px,80%);aspect-ratio:1;border-radius:38% 62% 55% 45%/48% 42% 58% 52%;
  background:linear-gradient(140deg,#8b6cff,#ff7a59 70%,#ffb25e);opacity:.92;
  animation:drift 9s ease-in-out infinite alternate}
@keyframes drift{from{transform:rotate(-3deg) scale(1)}to{transform:rotate(4deg) scale(1.05)}}
.monogram{position:relative;font-family:var(--font-display),Georgia,serif;font-size:5.5rem;
  color:#fff;font-weight:600;text-shadow:0 10px 30px rgba(0,0,0,.25)}
.section{padding:2.8rem 0;border-top:1px solid var(--line)}
.lead{font-size:1.12rem;color:#3d3750;max-width:46rem}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:1.5rem;box-shadow:var(--shadow)}
.card-head{display:flex;justify-content:space-between;gap:1rem;align-items:baseline;flex-wrap:wrap}
.period{color:var(--accent);font-weight:600;font-size:.88rem;white-space:nowrap}
.sub{color:var(--muted);font-weight:500;margin-bottom:.5rem}
ul{margin:.4rem 0 0;padding-left:1.15rem;color:#3d3750}
li{margin:.3rem 0}
.timeline{position:relative;display:grid;gap:1.2rem}
.timeline::before{content:"";position:absolute;left:7px;top:8px;bottom:8px;
  width:2px;background:linear-gradient(var(--accent),var(--accent-2));opacity:.35}
.timeline-item{position:relative;padding-left:2.2rem}
.timeline-dot{position:absolute;left:0;top:26px;width:16px;height:16px;border-radius:50%;
  background:var(--surface);border:4px solid var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.2rem}
.stack{display:grid;gap:1rem}
.project-title-link{color:inherit;text-decoration:none}
.project-title-link:hover{color:var(--accent);text-decoration:underline}
.project-card{display:flex;flex-direction:column;gap:.55rem;transition:transform .25s}
.project-card:hover{transform:translateY(-5px)}
.project-card p{color:#3d3750}
.project-mark{display:grid;place-items:center;width:46px;height:46px;border-radius:14px;
  background:#efeaff;color:var(--accent);font-weight:700}
.tags{display:flex;flex-wrap:wrap;gap:.45rem;margin-top:auto}
.tag{font-size:.8rem;font-weight:600;padding:.28rem .65rem;border-radius:999px;
  background:#f3efe7;color:#5b5470}
.project-link{font-weight:700;color:var(--accent);text-decoration:none}
.skills{display:flex;flex-wrap:wrap;gap:.6rem}
.skill{padding:.55rem 1rem;border-radius:999px;background:var(--ink);color:#fff;
  font-weight:600;font-size:.92rem}
.contact-row{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;
  padding:1.05rem 1.3rem;background:var(--surface);border:1px solid var(--line);
  border-radius:16px;text-decoration:none}
.contact-row span{color:var(--muted);font-weight:600}
a.contact-row:hover{border-color:var(--accent)}
footer{padding:2.2rem;text-align:center;color:var(--muted);
  border-top:1px solid var(--line);margin-top:2rem}
.reveal{opacity:0;transform:translateY(18px);transition:opacity .7s ease,transform .7s ease}
.reveal.visible{opacity:1;transform:none}
@media (max-width:760px){
  .hero{grid-template-columns:1fr;padding-top:2.4rem}
  .hero-art{min-height:220px}
  .nav nav{display:none}
}
@media (prefers-reduced-motion:reduce){
  .reveal{opacity:1;transform:none;transition:none}
  .orb{animation:none}
  html{scroll-behavior:auto}
}
"""

SCRIPT_JS = """// Reveal sections on scroll + keep the footer year current.
document.getElementById("year").textContent = new Date().getFullYear();
const observer = new IntersectionObserver(
  (entries) => entries.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("visible"); observer.unobserve(e.target); }
  }),
  { threshold: 0.12 }
);
document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));
"""


# Structural layout families. Templates pick a family plus their own
# palette/typography/CSS, so designs differ in structure, not just colour.
LAYOUT_CSS: dict[str, str] = {
    "classic": "",
    "centered": """
.hero{grid-template-columns:1fr;text-align:center;justify-items:center}
.hero .chips{justify-content:center}.hero-art{min-height:150px}
.section{text-align:left}#about .lead{margin:0 auto;text-align:center}
""",
    "sidebar": """
@media(min-width:900px){
  .nav{position:fixed;left:0;top:0;bottom:0;width:250px;flex-direction:column;
    align-items:flex-start;justify-content:flex-start;gap:2rem;padding:2rem 1.6rem;
    border-right:1px solid var(--line);border-bottom:none;background:var(--surface)}
  .nav nav{flex-direction:column;gap:1rem}
  main,footer{margin-left:250px}
  .hero{grid-template-columns:1fr;padding-top:3.5rem}.hero-art{display:none}
}
""",
    "terminal": """
.hero{border:1px solid var(--line);border-radius:12px;padding:3rem;margin-top:2rem;
  background:var(--surface);position:relative}
.window-bar{display:flex;gap:.5rem;position:absolute;top:1rem;left:1.2rem}
.window-bar span{width:12px;height:12px;border-radius:50%;background:#FF5F57}
.window-bar span:nth-child(2){background:#FEBC2E}.window-bar span:nth-child(3){background:#28C840}
.hero-art{min-height:180px}
""",
    "editorial": """
main{max-width:880px}.hero{grid-template-columns:1fr;text-align:left}
.hero-art{display:none}.grid{grid-template-columns:1fr}
""",
    "bento": """
.grid{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.project-card:first-child{grid-column:span 2}
@media(max-width:760px){.project-card:first-child{grid-column:span 1}}
""",
    "brutalist": """
.hero{border:3px solid #000;box-shadow:10px 10px 0 #000;background:var(--surface);
  padding:3rem;margin-top:2rem}
""",
    "glass": """
.card,.contact-row{border:1px solid var(--line)}
.hero-art .orb{filter:blur(2px);opacity:.75}
""",
    "swiss": """
main{max-width:1180px}.hero{grid-template-columns:1.6fr .4fr}
.section{display:grid;grid-template-columns:220px 1fr;column-gap:3rem}
.section .eyebrow{grid-row:span 2;padding-top:.6rem}
@media(max-width:760px){.section{display:block}}
""",
    "resume": """
@media(min-width:900px){
  main{display:grid;grid-template-columns:300px 1fr;column-gap:2.5rem;padding:0 2.2rem}
  .hero{grid-column:1/-1;grid-template-columns:1fr;padding:2.8rem 0 1.5rem}
  #about{grid-column:1/-1}
  #skills,#education,#contact{grid-column:1}
  #experience,#projects,#highlights{grid-column:2}
  #experience{grid-row:3}#projects{grid-row:4}#highlights{grid-row:5}
  #skills{grid-row:3}#education{grid-row:4}#contact{grid-row:5}
}
""",
    "timeline": "",
    "executive": """
.hero{grid-template-columns:1fr;text-align:center;justify-items:center;padding-top:4rem}
.hero .chips{justify-content:center}.hero-art{display:none}
""",
    "startup": "",
    "creative": "",
    "agency": """
.hero{grid-template-columns:1fr}.hero-art{min-height:200px;justify-items:start}
""",
    "devpro": """
.hero{border:1px solid var(--line);border-radius:12px;padding:2.6rem;margin-top:2rem;
  background:var(--surface)}
""",
}

_EXTRA_BASE = """
.window-bar{display:none}

/* --- Editor features: skill logos, doodles, CTA, about composition --- */
.skill{display:inline-flex;align-items:center;gap:.5rem}
.skill-icon{display:inline-grid;place-items:center;width:22px;height:22px;
  border-radius:6px;background:rgba(255,255,255,.92);overflow:hidden;flex:none}
.skill-icon img{width:17px;height:17px;object-fit:contain}
.skill-letter{font-size:.72rem;font-weight:800;color:var(--accent)}
.tag{display:inline-flex;align-items:center;gap:.35rem}
.tag-icon{width:14px;height:14px;object-fit:contain}
.cta-row{display:flex;flex-wrap:wrap;gap:.7rem;margin-top:1.6rem}
.cta{display:inline-flex;align-items:center;padding:.8rem 1.5rem;font-weight:700;
  text-decoration:none;border-radius:999px;transition:transform .2s,opacity .2s}
.cta:hover{transform:translateY(-2px)}
.cta-primary{background:var(--button,var(--accent));color:#fff}
.cta-ghost{border:1.5px solid var(--line);color:var(--ink);background:transparent}
.about-grid{display:grid;grid-template-columns:1.7fr .8fr;gap:2.5rem;align-items:start}
.about-side{border-left:2px solid var(--line);padding-left:1.4rem;display:grid;gap:1rem}
.about-side p{font-weight:600}
.about-side span{display:block;font-size:.75rem;text-transform:uppercase;
  letter-spacing:.14em;color:var(--muted);font-weight:700;margin-bottom:.2rem}
@media(max-width:760px){.about-grid{grid-template-columns:1fr}
  .about-side{border-left:none;padding-left:0}}
.section-title{position:relative;display:inline-block}
.doodle{color:var(--accent);pointer-events:none}
.doodle-underline{position:absolute;left:0;bottom:-.28em;width:100%;height:.32em}
.hero{position:relative}
.doodle-arrow{position:absolute;width:84px;right:6%;top:1.2rem;transform:rotate(8deg)}
.doodle-star{position:absolute;width:34px;left:2%;top:2.2rem}
.doodle-circle{position:absolute;width:130px;right:16%;bottom:1rem;opacity:.75}
.doodle-scribble{position:absolute;width:110px;left:4%;bottom:1.4rem;opacity:.8}
@media(max-width:760px){.doodle-arrow,.doodle-circle{display:none}}
.project-grid{align-items:stretch}
.project-links{display:flex;flex-wrap:wrap;gap:1rem;margin-top:.9rem}
.skill-group{margin-bottom:1.6rem}
.cert-card{display:flex;flex-direction:column;gap:.35rem}
.cert-icon{width:34px;height:34px;color:var(--accent)}
.cert-button{margin-top:auto;align-self:flex-start;padding:.55rem 1.1rem;font-size:.9rem}
.skill-group h3{font-size:.85rem;text-transform:uppercase;letter-spacing:.12em;
  color:var(--muted);margin-bottom:.7rem}
.project-card{height:100%}
"""



def _custom_css(cust: Customization) -> str:
    """User customization as CSS, appended last so it wins over the theme."""
    t, ty, lay, bg = cust.theme, cust.typography, cust.layout, cust.background
    rules: list[str] = []
    variables: dict[str, str] = {}
    for value, var in [
        (t.primary, "--accent"), (t.secondary, "--secondary"),
        (t.accent, "--accent-2"), (t.background, "--bg"),
        (t.text, "--ink"), (t.heading, "--heading"),
        (t.card, "--surface"), (t.border, "--line"),
        (t.button, "--button"),
    ]:
        colour = _colour(value)
        if colour:
            variables[var] = colour
    if ty.heading_font in FONT_CATALOG:
        variables["--font-display"] = f"'{ty.heading_font}'"
    if ty.body_font in FONT_CATALOG:
        variables["--font-body"] = f"'{ty.body_font}'"
    if lay.radius is not None:
        variables["--radius"] = f"{max(0, min(48, lay.radius))}px"
    if variables:
        rules.append(":root{" + "".join(
            f"{k}:{v};" for k, v in variables.items()) + "}")

    scale = max(0.8, min(1.3, ty.font_scale))
    rules.append(f"body{{font-size:{scale}rem;line-height:{ty.line_height}}}")
    rules.append(
        f"h1,h2,h3{{font-weight:{ty.heading_weight};"
        f"letter-spacing:{ty.letter_spacing}em}}")
    if _colour(t.heading):
        rules.append("h1,h2,h3{color:var(--heading)}")
    if _colour(t.text):
        rules.append(".lead,ul,.project-card p{color:var(--ink)}")
    if _colour(t.card):
        rules.append(".card,.contact-row{background:var(--surface)}")

    spacing = max(0.8, min(6.0, lay.section_spacing))
    rules.append(f".section{{padding:{spacing}rem 0}}")
    rules.append(f"main{{max-width:{max(640, min(1400, lay.container_width))}px}}")
    cols = max(1, min(4, lay.grid_columns))
    rules.append(
        f"@media(min-width:1024px){{.project-grid{{"
        f"grid-template-columns:repeat({cols},1fr)}}}}"
        "@media(min-width:641px) and (max-width:1023px){.project-grid{"
        "grid-template-columns:repeat(2,1fr)}}"
        "@media(max-width:640px){.project-grid{grid-template-columns:1fr}}")
    alpha = round(max(0.0, min(1.0, lay.shadow)) * 0.22, 3)
    if lay.card_style == "flat":
        rules.append(".card{box-shadow:none}")
    elif lay.card_style == "outline":
        rules.append(".card{box-shadow:none;border:2px solid var(--line)}")
    elif lay.card_style == "glass":
        rules.append(".card,.contact-row{background:color-mix(in srgb,"
                     "var(--surface) 55%,transparent);backdrop-filter:blur(14px)}")
    else:
        rules.append(f".card{{box-shadow:0 18px 45px rgba(0,0,0,{alpha})}}")
    button_radius = {"pill": "999px", "rounded": "14px", "square": "4px"}.get(
        lay.button_style, "999px")
    rules.append(f".cta,.chip{{border-radius:{button_radius}}}")
    if lay.alignment == "center":
        rules.append(".section{text-align:center}.skills,.chips,.cta-row{"
                     "justify-content:center}.about-grid{text-align:left}")

    if bg.type == "gradient":
        rules.append("body{background:linear-gradient(150deg,var(--bg),"
                     "color-mix(in srgb,var(--accent-2) 22%,var(--bg)))}")
    elif bg.type == "dots":
        rules.append("body{background-image:radial-gradient("
                     "color-mix(in srgb,var(--ink) 14%,transparent) 1.4px,"
                     "transparent 1.4px);background-size:22px 22px}")
    elif bg.type == "grid":
        rules.append("body{background-image:linear-gradient("
                     "color-mix(in srgb,var(--ink) 7%,transparent) 1px,"
                     "transparent 1px),linear-gradient(90deg,"
                     "color-mix(in srgb,var(--ink) 7%,transparent) 1px,"
                     "transparent 1px);background-size:34px 34px}")
    elif bg.type == "diagonal":
        rules.append("body{background-image:repeating-linear-gradient(45deg,"
                     "color-mix(in srgb,var(--ink) 5%,transparent) 0 2px,"
                     "transparent 2px 16px)}")
    if not bg.shapes:
        rules.append(".orb{display:none}")
    if not bg.hover:
        rules.append(".project-card:hover,.chip:hover,.cta:hover{transform:none}")
    if bg.animation == "none":
        rules.append(".reveal{opacity:1;transform:none;transition:none}"
                     ".orb{animation:none}")
    elif bg.animation == "full":
        rules.append(".reveal{transition:opacity .9s ease,transform .9s ease}"
                     ".project-card:hover{transform:translateY(-8px) scale(1.01)}")

    hero = cust.hero
    if hero.layout == "centered":
        rules.append(".hero{grid-template-columns:1fr;text-align:center;"
                     "justify-items:center}.hero .chips,.hero .cta-row{"
                     "justify-content:center}")
    elif hero.layout == "minimal":
        rules.append(".hero{grid-template-columns:1fr;padding-top:3rem}"
                     ".hero-art{display:none}")
    if hero.alignment == "center" and hero.layout == "split":
        rules.append(".hero-copy{text-align:center}.hero .chips,.hero .cta-row{"
                     "justify-content:center}")
    hscale = max(0.7, min(1.6, hero.heading_scale))
    rules.append(f".hero h1{{font-size:calc(clamp(2.8rem,7vw,4.8rem) * {hscale})}}")

    nav = cust.nav
    if nav.position == "sidebar":
        rules.append(
            "@media(min-width:900px){.nav{position:fixed;left:0;top:0;bottom:0;"
            "width:250px;flex-direction:column;align-items:flex-start;"
            "justify-content:flex-start;gap:2rem;padding:2rem 1.6rem;"
            "border-right:1px solid var(--line);border-bottom:none}"
            ".nav nav{flex-direction:column;gap:1rem}"
            "main,footer{margin-left:250px}}")
    if not nav.sticky:
        rules.append(".nav{position:static}")
    if nav.style == "minimal":
        rules.append(".nav{border-bottom:none;background:transparent;"
                     "backdrop-filter:none}")
    elif nav.style == "pill":
        rules.append(".nav nav a{border:1.5px solid var(--line);"
                     "border-radius:999px;padding:.35rem .9rem}")
    if _colour(nav.background):
        rules.append(f".nav{{background:{_colour(nav.background)}}}")

    if not cust.doodles.enabled:
        rules.append(".doodle{display:none}")
    elif cust.doodles.style == "playful":
        rules.append(".doodle-arrow{width:110px}.doodle-star{width:46px}")
    elif cust.doodles.style == "minimal":
        rules.append(".doodle-arrow,.doodle-star,.doodle-circle,"
                     ".doodle-scribble{display:none}")
    return "\n".join(rules)


def styles_css(tpl: Template,
               customization: Customization | None = None) -> str:
    """Full stylesheet: base + template variables/layout/theme + user CSS."""
    cust = customization or Customization()
    variables = dict(tpl.variables)
    variables["--font-display"] = f"'{tpl.display_font}'"
    variables["--font-body"] = f"'{tpl.body_font}'"
    root = ":root{" + "".join(f"{k}:{v};" for k, v in variables.items()) + "}\n"
    return (BASE_CSS + root + _EXTRA_BASE + LAYOUT_CSS.get(tpl.layout, "")
            + tpl.css + _custom_css(cust))


def render_standalone_html(profile: Profile, template_id: str | None = None,
                           customization: Customization | None = None) -> str:
    """Single-file version (CSS/JS inlined) for preview + full-page view."""
    tpl = get_template(template_id)
    page = render_html(profile, tpl.id, customization)
    page = page.replace(
        '<link rel="stylesheet" href="styles.css" />',
        f"<style>\n{styles_css(tpl, customization)}\n</style>")
    page = page.replace(
        '<script src="script.js"></script>',
        f"<script>\n{SCRIPT_JS}\n</script>")
    return page


def build_zip(profile: Profile, template_id: str | None = None,
              customization: Customization | None = None) -> bytes:
    """Package the standalone portfolio site as ZIP bytes."""
    tpl = get_template(template_id)
    cust = customization or Customization()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("index.html", render_html(profile, tpl.id, cust))
        archive.writestr("styles.css", styles_css(tpl, cust))
        archive.writestr("script.js", SCRIPT_JS)
        archive.writestr(
            "profile.json",
            json.dumps(profile.model_dump(), indent=2, ensure_ascii=False))
        archive.writestr(
            "customization.json",
            json.dumps({"template_id": tpl.id,
                        "customization": cust.model_dump()},
                       indent=2, ensure_ascii=False))
        archive.writestr(
            "README.txt",
            f"Your Portify portfolio (template: {tpl.name})\n"
            "======================\n"
            "Open index.html in any browser — no build step or server needed.\n"
            "To publish it, upload these files to any static host "
            "(GitHub Pages, Netlify, Vercel, ...).\n")
    return buffer.getvalue()
