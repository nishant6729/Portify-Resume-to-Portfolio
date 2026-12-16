"""Template registry for the Portify portfolio engine.

Resume data (Profile) is fully separate from presentation: every template
below consumes the same structured profile JSON. A template is defined by
metadata (for the gallery), a structural layout family, typography, a
colour palette (CSS variables) and a block of template-specific CSS that
restyles the hero, navigation, cards and headings. Adding a template is
adding one entry here — no generator changes needed.
"""
from __future__ import annotations

from dataclasses import dataclass, field

DEFAULT_TEMPLATE_ID = "gradient-modern"
CATEGORIES = ["Minimal", "Professional", "Creative", "Developer", "Dark"]


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    description: str
    categories: tuple[str, ...]
    layout: str  # structural family, see LAYOUT_CSS in generator.py
    display_font: str
    body_font: str
    google_fonts: str  # family= query fragment
    palette: tuple[str, str, str]  # bg, accent, accent-2 (gallery swatches)
    variables: dict[str, str] = field(default_factory=dict)
    css: str = ""

    def metadata(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "categories": list(self.categories),
            "layout": self.layout,
            "palette": list(self.palette),
        }


def _t(**kwargs) -> Template:
    return Template(**kwargs)


TEMPLATES: list[Template] = [
    _t(id="minimal-professional", name="Minimal Professional",
       description="Clean, elegant and timeless — lets your work speak.",
       categories=("Minimal", "Professional"), layout="classic",
       display_font="Fraunces", body_font="Inter",
       google_fonts="Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600;700",
       palette=("#FAF7F2", "#6C4CF1", "#FF7A59"),
       variables={"--bg": "#FAF7F2", "--surface": "#FFFFFF", "--ink": "#17141F",
                  "--muted": "#6B6478", "--accent": "#6C4CF1", "--accent-2": "#FF7A59",
                  "--line": "#E8E1D5", "--radius": "20px"},
       css=".card{box-shadow:0 10px 30px rgba(23,20,31,.05)}"),
    _t(id="modern-developer", name="Modern Developer",
       description="Dark, code-flavoured and built for engineers.",
       categories=("Developer", "Dark"), layout="devpro",
       display_font="Space Grotesk", body_font="Inter",
       google_fonts="Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600",
       palette=("#0D1117", "#2F81F7", "#3FB950"),
       variables={"--bg": "#0D1117", "--surface": "#161B22", "--ink": "#E6EDF3",
                  "--muted": "#8B949E", "--accent": "#2F81F7", "--accent-2": "#3FB950",
                  "--line": "#30363D", "--radius": "12px"},
       css="body{font-family:Inter,sans-serif}.eyebrow{font-family:'JetBrains Mono',monospace}"
           ".tag,.skill{font-family:'JetBrains Mono',monospace}.skill{background:#21262D;color:#3FB950}"
           ".card{box-shadow:none}.nav{background:rgba(13,17,23,.9)}"
           ".lead,ul,.project-card p{color:#C9D1D9}"),
    _t(id="creative-designer", name="Creative Designer",
       description="Oversized type, tilted cards and playful energy.",
       categories=("Creative",), layout="creative",
       display_font="Archivo Black", body_font="Archivo",
       google_fonts="Archivo+Black&family=Archivo:wght@400;500;600;700",
       palette=("#FFF6E9", "#FF4D8D", "#FFB800"),
       variables={"--bg": "#FFF6E9", "--surface": "#FFFFFF", "--ink": "#191410",
                  "--muted": "#7A6A5F", "--accent": "#FF4D8D", "--accent-2": "#FFB800",
                  "--line": "#F0DFC8", "--radius": "24px"},
       css="h1{font-size:clamp(3.2rem,9vw,6rem);letter-spacing:-.02em;text-transform:uppercase}"
           "h2{text-transform:uppercase}.project-card:nth-child(odd){transform:rotate(-1.2deg)}"
           ".project-card:nth-child(even){transform:rotate(1.2deg)}"
           ".project-card:hover{transform:rotate(0) translateY(-5px)}"
           ".skill{background:#FF4D8D}.eyebrow{color:#FF4D8D}"),
    _t(id="corporate-executive", name="Corporate Executive",
       description="Navy, gold and gravitas for leadership roles.",
       categories=("Professional",), layout="executive",
       display_font="Playfair Display", body_font="Source Sans 3",
       google_fonts="Playfair+Display:wght@500;700&family=Source+Sans+3:wght@400;600;700",
       palette=("#F7F8FA", "#12355B", "#C6A15B"),
       variables={"--bg": "#F7F8FA", "--surface": "#FFFFFF", "--ink": "#14202E",
                  "--muted": "#5D6B7A", "--accent": "#12355B", "--accent-2": "#C6A15B",
                  "--line": "#DCE3EB", "--radius": "8px"},
       css=".nav{background:#12355B;border-bottom:3px solid #C6A15B}"
           ".nav .brand,.nav nav a{color:#fff}.brand-mark{background:#C6A15B;color:#12355B}"
           ".eyebrow{color:#C6A15B}.skill{background:#12355B}.card{box-shadow:0 8px 24px rgba(18,53,91,.08)}"
           ".hero{border-bottom:1px solid var(--line)}"),
    _t(id="glassmorphism", name="Glassmorphism",
       description="Frosted glass panels floating over a soft aurora.",
       categories=("Creative", "Minimal"), layout="glass",
       display_font="Sora", body_font="Inter",
       google_fonts="Sora:wght@500;700&family=Inter:wght@400;500;600;700",
       palette=("#E8F0FF", "#7C6CFF", "#4CC9F0"),
       variables={"--bg": "#E8F0FF", "--surface": "rgba(255,255,255,.55)", "--ink": "#1B2340",
                  "--muted": "#5A6480", "--accent": "#7C6CFF", "--accent-2": "#4CC9F0",
                  "--line": "rgba(255,255,255,.7)", "--radius": "24px"},
       css="body{background:linear-gradient(135deg,#DCE9FF,#F3E8FF 45%,#FFE8F1)}"
           ".card,.contact-row,.chip{backdrop-filter:blur(16px);box-shadow:0 18px 40px rgba(80,90,180,.15)}"
           ".nav{background:rgba(255,255,255,.45);backdrop-filter:blur(16px)}"
           ".skill{background:rgba(27,35,64,.85)}"),
    _t(id="swiss-minimal", name="Swiss Minimal",
       description="Strict grid, red accent, Helvetica discipline.",
       categories=("Minimal", "Professional"), layout="swiss",
       display_font="Inter", body_font="Inter",
       google_fonts="Inter:wght@400;500;700;800",
       palette=("#FFFFFF", "#E30613", "#111111"),
       variables={"--bg": "#FFFFFF", "--surface": "#FFFFFF", "--ink": "#111111",
                  "--muted": "#666666", "--accent": "#E30613", "--accent-2": "#111111",
                  "--line": "#111111", "--radius": "0px"},
       css="h1,h2{font-weight:800;letter-spacing:-.03em}.card{box-shadow:none;border:1px solid #111}"
           ".section{border-top:3px solid #111}.eyebrow{color:#E30613}"
           ".skill{background:#fff;color:#111;border:1px solid #111;border-radius:0}"
           ".tag{border-radius:0;background:#F2F2F2}.chip{border-radius:0;border-color:#111}"
           ".orb{display:none}.monogram{color:#E30613;text-shadow:none}"
           ".brand-mark{background:#E30613;border-radius:0}"),
    _t(id="tech-startup", name="Tech Startup",
       description="Gradient hero band and friendly rounded cards.",
       categories=("Creative", "Professional"), layout="startup",
       display_font="Sora", body_font="Inter",
       google_fonts="Sora:wght@500;700;800&family=Inter:wght@400;500;600;700",
       palette=("#F6F8FF", "#4F46E5", "#06B6D4"),
       variables={"--bg": "#F6F8FF", "--surface": "#FFFFFF", "--ink": "#111827",
                  "--muted": "#5B6478", "--accent": "#4F46E5", "--accent-2": "#06B6D4",
                  "--line": "#E2E8F5", "--radius": "22px"},
       css=".hero{background:linear-gradient(120deg,#4F46E5,#06B6D4);border-radius:32px;"
           "padding:3.2rem;color:#fff;margin-top:2rem}.hero .eyebrow{color:#BAE6FD}"
           ".hero .headline,.hero .hero-meta{color:rgba(255,255,255,.85)}"
           ".hero .chip{background:rgba(255,255,255,.15);color:#fff;border-color:rgba(255,255,255,.35)}"
           ".orb{opacity:.35}.skill{background:#4F46E5}"),
    _t(id="terminal-developer", name="Terminal Developer",
       description="Your career, rendered as a terminal session.",
       categories=("Developer", "Dark"), layout="terminal",
       display_font="JetBrains Mono", body_font="JetBrains Mono",
       google_fonts="JetBrains+Mono:wght@400;600;800",
       palette=("#0A0E0A", "#33FF66", "#FFCC00"),
       variables={"--bg": "#0A0E0A", "--surface": "#101610", "--ink": "#D6FFD6",
                  "--muted": "#7FA37F", "--accent": "#33FF66", "--accent-2": "#FFCC00",
                  "--line": "#1E331E", "--radius": "8px"},
       css="h1{font-size:clamp(2.2rem,6vw,4rem)}h1::before{content:'$ whoami  →  ';color:#33FF66;font-size:.45em}"
           "h2::before{content:'> ';color:#33FF66}.card{box-shadow:none}"
           ".skill{background:transparent;border:1px solid #33FF66;color:#33FF66}"
           ".tag{background:#162416;color:#9FE89F}.nav{background:rgba(10,14,10,.92)}"
           ".lead,ul,.project-card p{color:#B9D9B9}.orb{display:none}"
           ".monogram{color:#33FF66;text-shadow:0 0 24px rgba(51,255,102,.6)}"
           ".brand-mark{background:#33FF66;color:#0A0E0A}"),
    _t(id="elegant-dark", name="Elegant Dark",
       description="Black, champagne gold and serif elegance.",
       categories=("Dark", "Professional"), layout="classic",
       display_font="Cormorant Garamond", body_font="Inter",
       google_fonts="Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600",
       palette=("#101010", "#C9A962", "#8A6D3B"),
       variables={"--bg": "#101010", "--surface": "#1A1A1A", "--ink": "#F2EDE4",
                  "--muted": "#A79E8E", "--accent": "#C9A962", "--accent-2": "#8A6D3B",
                  "--line": "#2C2C2C", "--radius": "14px"},
       css="h1,h2{font-weight:600;letter-spacing:.01em}.card{box-shadow:none}"
           ".nav{background:rgba(16,16,16,.9)}.skill{background:#C9A962;color:#101010}"
           ".tag{background:#26221A;color:#D8C391}.lead,ul,.project-card p{color:#D9D2C4}"
           ".orb{background:radial-gradient(circle at 35% 35%,#E8CF96,#8A6D3B)}"),
    _t(id="gradient-modern", name="Gradient Modern",
       description="The original Portify look — violet to coral gradients.",
       categories=("Creative", "Professional"), layout="classic",
       display_font="Fraunces", body_font="Inter",
       google_fonts="Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600;700",
       palette=("#FAF7F2", "#6C4CF1", "#FF7A59"),
       variables={"--bg": "#FAF7F2", "--surface": "#FFFFFF", "--ink": "#17141F",
                  "--muted": "#6B6478", "--accent": "#6C4CF1", "--accent-2": "#FF7A59",
                  "--line": "#E8E1D5", "--radius": "20px"},
       css="h1{background:linear-gradient(95deg,#17141F 55%,#6C4CF1);-webkit-background-clip:text;"
           "background-clip:text;color:transparent}"),
    _t(id="editorial", name="Editorial Portfolio",
       description="Magazine typography with rules and drop caps.",
       categories=("Creative", "Minimal"), layout="editorial",
       display_font="Playfair Display", body_font="Source Serif 4",
       google_fonts="Playfair+Display:ital,wght@0,500;0,800;1,500&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600",
       palette=("#FDFBF7", "#1A1A1A", "#B33A3A"),
       variables={"--bg": "#FDFBF7", "--surface": "#FFFFFF", "--ink": "#1A1A1A",
                  "--muted": "#6E675C", "--accent": "#B33A3A", "--accent-2": "#1A1A1A",
                  "--line": "#D8D2C4", "--radius": "4px"},
       css="h1{font-size:clamp(3.4rem,9vw,6.4rem);font-weight:800}.hero{border-bottom:4px double #1A1A1A}"
           ".lead{font-size:1.3rem}.lead::first-letter{font-family:'Playfair Display',serif;"
           "font-size:3.2em;float:left;line-height:.85;padding-right:.12em;color:#B33A3A}"
           ".card{box-shadow:none;border:none;border-top:2px solid #1A1A1A;border-radius:0}"
           ".skill{background:#1A1A1A}.eyebrow{color:#B33A3A}.orb{display:none}"
           ".monogram{color:#1A1A1A;text-shadow:none;font-style:italic}"),
    _t(id="bento-grid", name="Bento Grid",
       description="Everything in playful bento boxes.",
       categories=("Creative", "Minimal"), layout="bento",
       display_font="Sora", body_font="Inter",
       google_fonts="Sora:wght@500;700;800&family=Inter:wght@400;500;600;700",
       palette=("#F4F4F6", "#111827", "#F59E0B"),
       variables={"--bg": "#F4F4F6", "--surface": "#FFFFFF", "--ink": "#111827",
                  "--muted": "#646B7A", "--accent": "#F59E0B", "--accent-2": "#111827",
                  "--line": "#E5E5EA", "--radius": "28px"},
       css=".section{background:#fff;border:1px solid var(--line);border-radius:32px;"
           "padding:2.2rem;margin:1.2rem 0}.card{background:#F8F8FA;box-shadow:none}"
           ".skill{background:#FEF3C7;color:#92400E}.eyebrow{color:#D97706}"
           ".hero{background:#111827;color:#fff;border-radius:32px;padding:3rem;margin-top:1.5rem}"
           ".hero .headline,.hero .hero-meta{color:rgba(255,255,255,.75)}"
           ".hero .chip{background:rgba(255,255,255,.12);color:#fff;border-color:transparent}"),
    _t(id="timeline-professional", name="Timeline Professional",
       description="Your journey as one elegant vertical timeline.",
       categories=("Professional", "Minimal"), layout="timeline",
       display_font="Fraunces", body_font="Inter",
       google_fonts="Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600;700",
       palette=("#FBFAF7", "#0F766E", "#F59E0B"),
       variables={"--bg": "#FBFAF7", "--surface": "#FFFFFF", "--ink": "#17201E",
                  "--muted": "#63706C", "--accent": "#0F766E", "--accent-2": "#F59E0B",
                  "--line": "#E3E7E1", "--radius": "16px"},
       css=".timeline::before{left:50%;width:3px}.timeline-item{width:calc(50% - 2.4rem);padding-left:0}"
           ".timeline-item:nth-child(even){margin-left:auto}.timeline-dot{left:auto;right:-2.9rem}"
           ".timeline-item:nth-child(even) .timeline-dot{right:auto;left:-2.9rem}"
           "@media(max-width:760px){.timeline::before{left:7px}.timeline-item{width:auto;padding-left:2.2rem}"
           ".timeline-dot{right:auto;left:0}.timeline-item:nth-child(even) .timeline-dot{left:0}}"
           ".skill{background:#0F766E}"),
    _t(id="personal-brand", name="Personal Brand",
       description="Huge name, bold colour block, unmistakably you.",
       categories=("Creative", "Professional"), layout="centered",
       display_font="Archivo Black", body_font="Archivo",
       google_fonts="Archivo+Black&family=Archivo:wght@400;500;600;700",
       palette=("#FF5C39", "#FF5C39", "#17141F"),
       variables={"--bg": "#FFFFFF", "--surface": "#FFF7F3", "--ink": "#17141F",
                  "--muted": "#6B6478", "--accent": "#FF5C39", "--accent-2": "#17141F",
                  "--line": "#F3E2D9", "--radius": "20px"},
       css=".hero{background:#FF5C39;color:#fff;border-radius:0 0 48px 48px;"
           "margin:0 calc(50% - 50vw);padding:5rem max(1.2rem,calc(50vw - 540px))}"
           ".hero h1{text-transform:uppercase;font-size:clamp(3rem,9vw,6rem)}"
           ".hero .eyebrow{color:#FFE3D9}.hero .headline,.hero .hero-meta{color:rgba(255,255,255,.9)}"
           ".hero .chip{background:#17141F;color:#fff;border-color:transparent}"
           ".orb{display:none}.monogram{color:#fff}.skill{background:#FF5C39}"),
    _t(id="neo-brutalist", name="Neo-Brutalist",
       description="Thick borders, hard shadows, zero apologies.",
       categories=("Creative", "Developer"), layout="brutalist",
       display_font="Space Grotesk", body_font="Space Grotesk",
       google_fonts="Space+Grotesk:wght@400;500;700",
       palette=("#FFF3D6", "#FF90E8", "#FFC900"),
       variables={"--bg": "#FFF3D6", "--surface": "#FFFFFF", "--ink": "#000000",
                  "--muted": "#444444", "--accent": "#FF90E8", "--accent-2": "#FFC900",
                  "--line": "#000000", "--radius": "0px"},
       css=".card,.contact-row{border:3px solid #000;box-shadow:8px 8px 0 #000}"
           ".project-card:hover{transform:translate(-3px,-3px);box-shadow:12px 12px 0 #000}"
           ".skill{background:#FFC900;color:#000;border:2px solid #000;border-radius:0;box-shadow:4px 4px 0 #000}"
           ".tag{background:#FF90E8;color:#000;border:2px solid #000;border-radius:0}"
           ".chip{border:2px solid #000;border-radius:0;box-shadow:4px 4px 0 #000}"
           "h2{display:inline-block;background:#FF90E8;border:3px solid #000;padding:.1em .4em;box-shadow:6px 6px 0 #000}"
           ".nav{background:#FFF3D6;border-bottom:3px solid #000}.brand-mark{background:#FFC900;color:#000;border:2px solid #000;border-radius:0}"
           ".orb{background:#FF90E8;border:3px solid #000;border-radius:50%}"),
    _t(id="minimal-light", name="Minimal Light",
       description="Whitespace, hairlines and quiet confidence.",
       categories=("Minimal",), layout="centered",
       display_font="Inter", body_font="Inter",
       google_fonts="Inter:wght@300;400;500;600",
       palette=("#FFFFFF", "#111111", "#AAAAAA"),
       variables={"--bg": "#FFFFFF", "--surface": "#FFFFFF", "--ink": "#222222",
                  "--muted": "#8A8A8A", "--accent": "#111111", "--accent-2": "#AAAAAA",
                  "--line": "#EEEEEE", "--radius": "12px"},
       css="h1{font-weight:300;letter-spacing:-.02em}h2{font-weight:400}"
           ".card{box-shadow:none;border:none;border-top:1px solid #eee;border-radius:0;padding:1.5rem 0}"
           ".section{padding:4.5rem 0}.skill{background:#fff;color:#222;border:1px solid #ddd;font-weight:500}"
           ".tag{background:#FAFAFA}.orb{display:none}.monogram{color:#ddd;text-shadow:none;font-weight:300}"
           ".eyebrow{color:#aaa}.brand-mark{background:#111}"),
    _t(id="creative-agency", name="Creative Agency",
       description="Agency-grade dark hero with lime highlights.",
       categories=("Creative", "Dark"), layout="agency",
       display_font="Archivo", body_font="Archivo",
       google_fonts="Archivo:wght@400;500;700;900",
       palette=("#0E0E12", "#C6F135", "#7C6CFF"),
       variables={"--bg": "#0E0E12", "--surface": "#17171F", "--ink": "#F4F4F0",
                  "--muted": "#9A9AA5", "--accent": "#C6F135", "--accent-2": "#7C6CFF",
                  "--line": "#26262F", "--radius": "18px"},
       css="h1{font-weight:900;text-transform:uppercase;letter-spacing:-.02em;font-size:clamp(3rem,9vw,6rem)}"
           "h2{text-transform:uppercase;font-weight:800}.nav{background:rgba(14,14,18,.92)}"
           ".brand-mark{background:#C6F135;color:#0E0E12}.skill{background:#C6F135;color:#0E0E12}"
           ".tag{background:#22222B;color:#C6F135}.card{box-shadow:none}"
           ".lead,ul,.project-card p{color:#C9C9D2}.orb{background:linear-gradient(140deg,#C6F135,#7C6CFF)}"),
    _t(id="modern-resume", name="Modern Resume",
       description="A structured two-column resume, beautifully web-native.",
       categories=("Professional", "Minimal"), layout="resume",
       display_font="Inter", body_font="Inter",
       google_fonts="Inter:wght@400;500;600;800",
       palette=("#F1F5F9", "#2563EB", "#0EA5E9"),
       variables={"--bg": "#F1F5F9", "--surface": "#FFFFFF", "--ink": "#0F172A",
                  "--muted": "#64748B", "--accent": "#2563EB", "--accent-2": "#0EA5E9",
                  "--line": "#E2E8F0", "--radius": "14px"},
       css="main{background:#fff;border:1px solid var(--line);border-radius:20px;"
           "margin-top:1.5rem;margin-bottom:2rem;box-shadow:0 20px 50px rgba(15,23,42,.08)}"
           ".card{box-shadow:none;background:#F8FAFC}.skill{background:#EFF6FF;color:#1D4ED8}"
           "h2{font-size:1.6rem;text-transform:uppercase;letter-spacing:.04em}"
           ".orb{display:none}.monogram{color:#2563EB;text-shadow:none}"),
    _t(id="developer-pro", name="Developer Portfolio Pro",
       description="GitHub-inspired profile layout with a sidebar.",
       categories=("Developer", "Dark"), layout="sidebar",
       display_font="Inter", body_font="Inter",
       google_fonts="Inter:wght@400;500;600;800&family=JetBrains+Mono:wght@400;600",
       palette=("#0D1117", "#3FB950", "#2F81F7"),
       variables={"--bg": "#0D1117", "--surface": "#161B22", "--ink": "#E6EDF3",
                  "--muted": "#8B949E", "--accent": "#3FB950", "--accent-2": "#2F81F7",
                  "--line": "#30363D", "--radius": "12px"},
       css=".card{box-shadow:none}.skill{background:#21262D;color:#E6EDF3;border:1px solid #30363D;"
           "font-family:'JetBrains Mono',monospace;font-size:.85rem}"
           ".tag{font-family:'JetBrains Mono',monospace;background:#1C2A1E;color:#3FB950}"
           ".eyebrow{font-family:'JetBrains Mono',monospace;color:#3FB950}"
           ".lead,ul,.project-card p{color:#C9D1D9}.project-mark{background:#1C2A1E;color:#3FB950}"),
    _t(id="premium-glass-dark", name="Premium Glass Dark",
       description="Sophisticated dark glass over a deep gradient.",
       categories=("Dark", "Creative"), layout="glass",
       display_font="Sora", body_font="Inter",
       google_fonts="Sora:wght@500;700&family=Inter:wght@400;500;600;700",
       palette=("#0B0B18", "#8B7CFF", "#38E1C6"),
       variables={"--bg": "#0B0B18", "--surface": "rgba(255,255,255,.06)", "--ink": "#F2F2FA",
                  "--muted": "#A6A6C0", "--accent": "#8B7CFF", "--accent-2": "#38E1C6",
                  "--line": "rgba(255,255,255,.14)", "--radius": "24px"},
       css="body{background:radial-gradient(900px 500px at 15% -5%,#2A1E5C,transparent),"
           "radial-gradient(800px 500px at 90% 10%,#063B36,transparent),#0B0B18}"
           ".card,.contact-row,.chip{backdrop-filter:blur(18px);box-shadow:0 24px 50px rgba(0,0,0,.35)}"
           ".nav{background:rgba(11,11,24,.55);backdrop-filter:blur(18px)}"
           ".skill{background:rgba(139,124,255,.25);color:#D9D2FF;border:1px solid rgba(139,124,255,.5)}"
           ".tag{background:rgba(255,255,255,.08);color:#CFCFE8}"
           ".lead,ul,.project-card p{color:#D8D8EA}"),
]

_BY_ID = {t.id: t for t in TEMPLATES}


def get_template(template_id: str | None) -> Template:
    """Return the template, falling back to the default for unknown ids
    only when no id was supplied; callers validate explicit ids."""
    if not template_id:
        return _BY_ID[DEFAULT_TEMPLATE_ID]
    return _BY_ID[template_id]  # KeyError -> caller turns into HTTP 400


def is_valid(template_id: str) -> bool:
    return template_id in _BY_ID
