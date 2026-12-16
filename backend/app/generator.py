"""Generate a standalone portfolio website (index.html + styles.css +
script.js + profile.json) from a structured Profile.

The same HTML is used for the in-app preview, the full-page view and the
downloadable ZIP, so what the user previews is exactly what they download.
Empty sections are omitted entirely — nothing is invented.
"""
from __future__ import annotations

import html
import io
import json
import zipfile

from .schemas import Profile
from .templates import Template, get_template


def esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def _initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "P"


def _nav_links(profile: Profile) -> list[tuple[str, str]]:
    links = [("About", "#about")] if profile.summary else []
    if profile.experience:
        links.append(("Experience", "#experience"))
    if profile.projects:
        links.append(("Projects", "#projects"))
    if profile.skills:
        links.append(("Skills", "#skills"))
    if profile.education:
        links.append(("Education", "#education"))
    links.append(("Contact", "#contact"))
    return links


def render_html(profile: Profile, template_id: str | None = None) -> str:
    tpl = get_template(template_id)
    c = profile.contact
    name = profile.name or "Your Name"
    nav = "".join(
        f'<a href="{href}">{label}</a>' for label, href in _nav_links(profile))

    socials = []
    if c.linkedin:
        socials.append(f'<a class="chip" href="{esc(c.linkedin)}" target="_blank" rel="noreferrer">LinkedIn ↗</a>')
    if c.github:
        socials.append(f'<a class="chip" href="{esc(c.github)}" target="_blank" rel="noreferrer">GitHub ↗</a>')
    if c.website:
        socials.append(f'<a class="chip" href="{esc(c.website)}" target="_blank" rel="noreferrer">Website ↗</a>')
    if c.email:
        socials.append(f'<a class="chip" href="mailto:{esc(c.email)}">{esc(c.email)}</a>')

    meta_bits = [b for b in [c.location, c.phone] if b]
    hero_meta = " &nbsp;·&nbsp; ".join(esc(b) for b in meta_bits)

    sections: list[str] = []

    if profile.summary:
        sections.append(f"""
    <section id="about" class="section reveal">
      <p class="eyebrow">01 — About</p>
      <h2>About me</h2>
      <p class="lead">{esc(profile.summary)}</p>
    </section>""")

    if profile.experience:
        cards = []
        for job in profile.experience:
            bullets = "".join(f"<li>{esc(d)}</li>" for d in job.description)
            sub = " · ".join(x for x in [job.company, job.location] if x)
            cards.append(f"""
        <article class="timeline-item">
          <div class="timeline-dot"></div>
          <div class="card">
            <div class="card-head">
              <h3>{esc(job.role)}</h3>
              {f'<span class="period">{esc(job.period)}</span>' if job.period else ''}
            </div>
            {f'<p class="sub">{esc(sub)}</p>' if sub else ''}
            {f'<ul>{bullets}</ul>' if bullets else ''}
          </div>
        </article>""")
        sections.append(f"""
    <section id="experience" class="section reveal">
      <p class="eyebrow">02 — Journey</p>
      <h2>Experience</h2>
      <div class="timeline">{''.join(cards)}</div>
    </section>""")

    if profile.projects:
        cards = []
        for project in profile.projects:
            tags = "".join(
                f'<span class="tag">{esc(t)}</span>' for t in project.technologies)
            link = (f'<a class="project-link" href="{esc(project.link)}" '
                    f'target="_blank" rel="noreferrer">View project ↗</a>'
                    if project.link else "")
            cards.append(f"""
        <article class="card project-card">
          <div class="project-mark">{esc(_initials(project.name))}</div>
          <h3>{esc(project.name)}</h3>
          {f'<p>{esc(project.description)}</p>' if project.description else ''}
          {f'<div class="tags">{tags}</div>' if tags else ''}
          {link}
        </article>""")
        sections.append(f"""
    <section id="projects" class="section reveal">
      <p class="eyebrow">03 — Work</p>
      <h2>Featured projects</h2>
      <div class="grid">{''.join(cards)}</div>
    </section>""")

    if profile.skills:
        chips = "".join(
            f'<span class="skill">{esc(s)}</span>' for s in profile.skills)
        sections.append(f"""
    <section id="skills" class="section reveal">
      <p class="eyebrow">04 — Toolkit</p>
      <h2>Skills</h2>
      <div class="skills">{chips}</div>
    </section>""")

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
        sections.append(f"""
    <section id="education" class="section reveal">
      <p class="eyebrow">05 — Education</p>
      <h2>Education</h2>
      <div class="stack">{''.join(cards)}</div>
    </section>""")

    extras = []
    if profile.certifications:
        items = "".join(f"<li>{esc(x)}</li>" for x in profile.certifications)
        extras.append(f'<div class="card"><h3>Certifications</h3><ul>{items}</ul></div>')
    if profile.achievements:
        items = "".join(f"<li>{esc(x)}</li>" for x in profile.achievements)
        extras.append(f'<div class="card"><h3>Achievements</h3><ul>{items}</ul></div>')
    if extras:
        sections.append(f"""
    <section id="highlights" class="section reveal">
      <p class="eyebrow">06 — Highlights</p>
      <h2>Certifications &amp; achievements</h2>
      <div class="grid">{''.join(extras)}</div>
    </section>""")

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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(name)}{f' — {esc(profile.headline)}' if profile.headline else ''}</title>
<meta name="description" content="{esc(profile.summary[:160])}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family={tpl.google_fonts}&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="styles.css" />
</head>
<body class="layout-{tpl.layout} tpl-{tpl.id}" data-template="{tpl.id}">
<header class="nav">
  <a class="brand" href="#top"><span class="brand-mark">{esc(_initials(name))}</span>{esc(name)}</a>
  <nav>{nav}</nav>
</header>
<main id="top">
  <section class="hero">
    <div class="window-bar" aria-hidden="true"><span></span><span></span><span></span></div>
    <div class="hero-copy reveal">
      <p class="eyebrow">Hello, I'm</p>
      <h1>{esc(name)}</h1>
      {f'<p class="headline">{esc(profile.headline)}</p>' if profile.headline else ''}
      {f'<p class="hero-meta">{hero_meta}</p>' if hero_meta else ''}
      <div class="chips">{''.join(socials)}</div>
    </div>
    <div class="hero-art reveal" aria-hidden="true">
      <div class="orb"></div>
      <div class="monogram">{esc(_initials(name))}</div>
    </div>
  </section>
  {''.join(sections)}
  <section id="contact" class="section reveal">
    <p class="eyebrow">Contact</p>
    <h2>Let's build something together</h2>
    <div class="stack">{''.join(contact_rows) or '<p>Contact details were not present in the resume.</p>'}</div>
  </section>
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
"""


def styles_css(tpl: Template) -> str:
    """Full stylesheet for a template: variables + base + layout + theme."""
    variables = dict(tpl.variables)
    variables["--font-display"] = f"'{tpl.display_font}'"
    variables["--font-body"] = f"'{tpl.body_font}'"
    root = ":root{" + "".join(f"{k}:{v};" for k, v in variables.items()) + "}\n"
    # Template variables come after BASE_CSS so they override its defaults.
    return BASE_CSS + root + _EXTRA_BASE + LAYOUT_CSS.get(tpl.layout, "") + tpl.css


def render_standalone_html(profile: Profile, template_id: str | None = None) -> str:
    """Single-file version (CSS/JS inlined) for preview + full-page view."""
    tpl = get_template(template_id)
    page = render_html(profile, tpl.id)
    page = page.replace(
        '<link rel="stylesheet" href="styles.css" />',
        f"<style>\n{styles_css(tpl)}\n</style>")
    page = page.replace(
        '<script src="script.js"></script>',
        f"<script>\n{SCRIPT_JS}\n</script>")
    return page


def build_zip(profile: Profile, template_id: str | None = None) -> bytes:
    """Package the standalone portfolio site as ZIP bytes."""
    tpl = get_template(template_id)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("index.html", render_html(profile, tpl.id))
        archive.writestr("styles.css", styles_css(tpl))
        archive.writestr("script.js", SCRIPT_JS)
        archive.writestr(
            "profile.json",
            json.dumps(profile.model_dump(), indent=2, ensure_ascii=False))
        archive.writestr(
            "README.txt",
            f"Your Portify portfolio (template: {tpl.name})\n"
            "======================\n"
            "Open index.html in any browser — no build step or server needed.\n"
            "To publish it, upload these files to any static host "
            "(GitHub Pages, Netlify, Vercel, ...).\n")
    return buffer.getvalue()
