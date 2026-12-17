# Portify — Resume to Portfolio

**Your resume deserves more than a PDF.**

🚀 **Live demo:** https://portify-resume-to-portfolio.vercel.app
(full frontend + backend — upload a resume and try all 20 templates)

📦 **Repository:** https://github.com/nishant6729/Portify-Resume-to-Portfolio

Portify is a full-stack web application that turns an uploaded resume PDF
into a polished, responsive portfolio website — automatically, with no
manual data entry and no paid APIs.

Upload a PDF → the backend extracts and organises your experience,
education, skills, projects, certifications and achievements → **choose
from 20 professionally designed templates** with live previews rendered
from your own resume data → preview the final portfolio on
desktop/tablet/mobile, open it full-screen, or download it as a
standalone ZIP website you can host anywhere.

![Portify landing page](screenshots/01-landing.png)

![Template gallery with live previews](screenshots/03-template-gallery.png)

| Live template preview | Final portfolio (Neo-Brutalist) |
| --- | --- |
| ![Terminal Developer live preview](screenshots/05-template-live-preview-terminal.png) | ![Generated portfolio](screenshots/10-portfolio-preview-brutalist.png) |

More screenshots are in [`screenshots/`](screenshots/).

---

## Features

- **Drag-and-drop PDF upload** with real upload progress, file validation
  (format, size, empty file) and remove/replace before submitting.
- **Real resume parsing** (PyMuPDF): name, headline, summary, email, phone,
  location, LinkedIn/GitHub/website, education, work experience and
  internships, technical skills, projects with technology tags,
  certifications and achievements.
- **Honest by design** — nothing is invented. Missing sections are omitted
  from the portfolio instead of being filled with placeholder content.
  Scanned/image-only, corrupted and password-protected PDFs produce clear,
  specific error messages.
- **Premium generated portfolio**: hero, about, experience timeline,
  project cards, skills, education, certifications/achievements and a
  contact section, with responsive navigation, smooth scrolling and
  scroll-reveal animations. It adapts to however much information the
  resume actually contains.
- **20 portfolio templates** — Minimal Professional, Modern Developer,
  Creative Designer, Corporate Executive, Glassmorphism, Swiss Minimal,
  Tech Startup, Terminal Developer, Elegant Dark, Gradient Modern,
  Editorial, Bento Grid, Timeline Professional, Personal Brand,
  Neo-Brutalist, Minimal Light, Creative Agency, Modern Resume,
  Developer Portfolio Pro and Premium Glass Dark. Each has its own
  layout family, typography, palette, hero, navigation and card design
  (not just a recolour).
- **Template gallery** with live thumbnails rendered from *your* resume,
  search, category filters (Minimal / Professional / Creative /
  Developer / Dark), selected state, and a full-screen live preview with
  desktop/tablet/mobile sizes and prev/next template switching — no
  re-upload needed to compare designs.
- **Portfolio builder editor** — after choosing a template, a full
  editor opens: left customization sidebar, real-time live preview
  (the actual final portfolio, re-rendered on every change), and a top
  bar with desktop/tablet/mobile preview, undo/redo, save, reset,
  change-template and download. Customization categories:
  - **Theme & Colors** — 10 preset palettes (Ocean Blue, Midnight
    Purple, Emerald Green, Sunset Orange, Rose Pink, Monochrome,
    Classic Black & White, Warm Beige, Cyber Neon, Forest Green) plus
    individual pickers for primary/secondary/accent/background/text/
    heading/card/border/button colours. Colours apply to the current
    template only; its layout identity is preserved.
  - **Typography** — curated heading/body font lists, font size,
    heading weight, line height, letter spacing.
  - **Layout** — section spacing, container width, card style
    (elevated/flat/outline/glass), border radius, shadow intensity,
    button style, project grid columns (3/2/1 responsive), alignment.
  - **Background & Effects** — solid, subtle gradient, dot/grid/
    diagonal patterns, decorative shapes, hover effects, animation
    intensity.
  - **Sections** — show/hide, reorder, rename any section (hero,
    about, experience, projects, skills, education,
    certifications/achievements, contact). Empty sections never render.
  - **Hero** — split/centered/minimal layout, alignment, heading size,
    monogram, CTA buttons and social links visibility.
  - **Navigation** — top/sidebar/hidden, style, sticky, name
    visibility, background colour.
  - **Doodles** — subtle hand-drawn SVG arrows, stars, underlines,
    circles and scribbles in the theme accent colour; minimal/subtle/
    playful styles, or off entirely.
  Customization is saved per template in `localStorage` (Save button),
  the working session survives a page refresh, Reset restores template
  defaults without touching resume data, and undo/redo cover every
  edit. Switching templates keeps each template's own saved settings.
- **Technology logos in Skills** — skills are matched to real brand
  logos (Devicon / Simple Icons CDN: Java, Kotlin, Python, C++,
  JavaScript, React, Spring Boot, Firebase, PostgreSQL, MySQL, Docker,
  Git, GitHub, Android, HTML, CSS, Node.js and 100+ more), shown at a
  consistent size on light and dark themes, with a clean letter-badge
  fallback for unmapped skills. Project technology tags get logos too.
- **Every project, always** — the parser splits project entries even
  when the PDF loses blank lines (title headers with or without
  "| Tech" suffixes, numbered entries, bullet descriptions), and the
  portfolio renders the complete projects array in a responsive grid.
  The same all-entries logic applies to experience, education,
  certifications, achievements and skills.
- **Preview & export**: open the portfolio as a full page, or download
  a ZIP (`index.html`, `styles.css`, `script.js`, `profile.json`,
  `customization.json`) in the selected template **with all editor
  customizations applied**, working standalone on any static host.
- **Universal resume parsing** — built for any profession, not just
  developers: freshers, experienced professionals, designers, managers,
  business roles, students and non-technical candidates. Nothing is
  hardcoded to a person, project, company or count.
  - Every repeated entry is an independent structured object: projects
    (title, description, bullets, technologies, GitHub URL, live URL,
    dates), experience (role, company, type, duration, location,
    responsibilities), education (degree, institution, dates, grade),
    certifications (name, issuer, date, credential ID, verification
    URL), achievements and skills (with the resume's own categories
    preserved as skill groups).
  - Section headings are recognised across terminologies (Employment
    History, Career Experience, Core Competencies, Selected Work,
    Licenses & Certifications, ...). Publications, awards, volunteering,
    leadership, languages and interests render as their own sections,
    and even unknown ALL-CAPS headings are preserved as extra sections
    instead of being merged into a neighbouring one.
  - Links are classified by purpose and mapped contextually:
    `github.com/<user>` is the profile, `github.com/<user>/<repo>`
    belongs to its project, Behance/Dribbble/portfolio links become
    the website, certification verification URLs stay with their
    certification. Uncertain links are never attached to the wrong
    entry, and no URL is ever invented.
  - **Embedded hyperlink annotations are extracted independently of
    visible text**: lines carry bounding boxes, each clickable
    annotation is matched to the line it sits on by rectangle overlap,
    and its URL travels with that line into structured parsing — so a
    clickable project title yields that project's GitHub repository
    and a clickable certificate name yields its verification URL, even
    when no URL is printed in the resume.
  - Every URL is classified (GitHub profile vs repository, LinkedIn,
    live demo, certificate, professional profile, website) with page
    number, mapped entity and confidence; ambiguous links are kept
    unassigned for review instead of being guessed or discarded.
  - An **Extraction Preview** step after upload shows personal info,
    projects with their repository/live URLs, certifications with
    verification URLs, experience, education, skills and every mapped
    professional link — with lightweight inline corrections before
    template selection. Automatic extraction stays the default.
  - Certifications render as a dedicated section with issuer, date,
    credential ID and a functional **View Certificate** button;
    project cards show GitHub / Live demo buttons opening the actual
    mapped URLs.
  - Column detection finds the actual gutter (equal two-column and
    narrow-sidebar layouts alike), merges same-row fragments (title +
    right-aligned date), and lifts the name/headline from the main
    column top in sidebar resumes.
  - Project boundaries use lookahead: a title-like line followed by a
    tech-stack line starts a new project even when descriptions are
    paragraphs without bullets and titles are long — the format that
    previously merged three projects into one.
  - Project titles themselves are clickable when a repository/live
    link exists, alongside the GitHub / Live demo buttons.
  - Font weight is tracked per line: bold title lines start new
    entries (ignored when a document is set entirely in bold, where
    the `Name — Tech, Tech §` header pattern takes over instead).
  - Certificate links embedded in experience and achievement lines
    are extracted and rendered as View Certificate buttons; visible
    URLs in descriptions are linkified; the review screen has Visit
    buttons beside every mapped URL.
  - The hero monogram is now an avatar with 12 selectable styles
    (Gradient, Ring, Blob, Sunset, Ocean, Forest, Mono, Neon, Peach,
    Royal, Minimal, Classic) in the editor's Hero section.
  - **Shareable links**: the editor copies a private link carrying the
    whole portfolio (profile + template + customization) in the URL
    hash — no account, nothing stored server-side. Opening it lands
    straight in the portfolio.
  - **Single-file HTML export** alongside the ZIP, for hosting
    anywhere with one file.
  - **Content editing in the studio**: name, headline and about are
    editable in the editor sidebar with instant live preview, and
    skills, projects, experience and certifications can be added or
    removed right there (`28-editor-content-edit.png`).
  - **Light / dark theme** toggle in the top bar (landing and
    editor), persisted across visits (`27-landing-dark.png`).
  - Doodle alignment fixes (circled word, arrow direction) and more
    hand-drawn doodles — spiral, heart, check, paper plane — placed
    through the landing page (`26-cta-circle-fixed.png`,
    `29-hero-arrow.png`).
  - Landing page redesigned in an editorial style: warm paper with
    dot grid, oversized serif headline with italic accent and
    squiggle underline, sticker badges, a hand-drawn character,
    tilted yellow marquee, numbered feature rows, template mock
    cards on a dark section, offset step cards, FAQ and a circled
    final call-to-action (`23-landing-editorial.png`,
    `24-landing-why.png`, `25-landing-templates.png`).
  - **Illustrated character avatars**: eight hand-drawn SVG
    characters (Creator, Thinker, Designer, Hustler, Scholar, Coder,
    Storyteller, Listener) with different hair, skin tones, shirts
    and accessories (glasses, cap, headphones), now the default hero
    avatar; the twelve initials styles remain available below them
    in the picker (`30-character-avatar.png`).
  - Hand-drawn doodles (squiggle underlines, stars, arrows, circled
    counts) decorate the app UI — landing, extraction review and
    template gallery — as well as generated portfolios.
  - Two-column PDFs are read column-by-column; hyphenated line breaks
    are re-joined; wrapped bullet continuations merge back; duplicate
    entries are de-duplicated; no array is truncated or merged.
  - Sections are generated from the data actually present — a business
    resume with no projects gets no Projects section, a student gets
    education/certifications/languages highlighted. Empty sections
    never render and content is never fabricated.
- **No database, no auth, no API keys** — runs entirely locally.

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | React 18, Vite, TypeScript, Tailwind CSS, Framer Motion, Lucide icons |
| Backend | Python 3.10+, FastAPI, Pydantic v2, Uvicorn |
| PDF parsing | PyMuPDF (text + hyperlink extraction) |
| Data | JSON structured profile (Pydantic schema), local file storage |
| Tests | pytest + FastAPI TestClient |

## Architecture

```
┌─────────────────────────────┐        ┌──────────────────────────────────┐
│  React frontend (Vite)      │  REST  │  FastAPI backend                 │
│                             │ ─────► │                                  │
│  Landing + upload card      │  PDF   │  POST /api/resume/upload         │
│  Processing overlay         │ ◄───── │    └─ parser.py  (PyMuPDF +      │
│  Template gallery (20 live  │  JSON  │       deterministic rules)       │
│   thumbnails + full preview)│ ─────► │  GET  /api/templates             │
│  Builder editor (sidebar +  │ ─────► │  POST /api/portfolio/preview     │
│   live preview iframe)      │        │    └─ customization rendering   │
│                             │ ─────► │  POST /api/portfolio/generate    │
│                             │ ◄───── │    └─ generator.py + templates.py│
│  Download ZIP               │ ◄───── │  GET  /api/portfolio/{id}/download│
└─────────────────────────────┘        └──────────────────────────────────┘
```

The editor preview, the full-page view and the downloaded ZIP all render
the **same generated HTML** (template + customization), so what you
customize is exactly what you download. Customization state is a typed
object (`theme`, `typography`, `layout`, `background`, `sections`,
`hero`, `nav`, `doodles`) kept separate from both the resume profile and
the template definition; unset values fall back to template defaults.

## Folder structure

```
Portify/
├── frontend/
│   ├── src/
│   │   ├── components/      Landing, UploadCard, ProcessingOverlay,
│   │   │                    TemplateGallery, TemplatePreviewModal,
│   │   │                    PortfolioEditor, Logo
│   │   ├── services/api.ts  Typed API client (XHR upload + progress)
│   │   ├── types/           profile.ts + customization.ts (editor
│   │   │                    state, palettes, font catalogues)
│   │   ├── App.tsx          Screen state machine
│   │   └── main.tsx
│   ├── index.html
│   ├── tailwind.config.js
│   └── vite.config.ts       Dev proxy: /api → 127.0.0.1:8000
├── backend/
│   ├── app/
│   │   ├── main.py          FastAPI routes
│   │   ├── parser.py        PDF extraction + resume parsing rules
│   │   ├── generator.py     Portfolio HTML/CSS/JS + ZIP packaging,
│   │   │                    customization CSS, doodles, skill logos
│   │   ├── skill_icons.py   Skill -> technology logo URL mapping
│   │   ├── templates.py     20-template registry (layout, type, palette)
│   │   ├── schemas.py       Pydantic profile schema
│   │   └── config.py        Environment-driven configuration
│   ├── requirements.txt
│   └── requirements-dev.txt (adds pytest + httpx)
├── sample-resume/           Synthetic demo resume (Alex Sharma) + generator
├── screenshots/             App and generated-portfolio screenshots
├── tests/                   Parser, API + template-engine tests
├── START_PORTIFY.bat        Windows one-click starter (see below)
├── WINDOWS_ME_KAISE_CHALAYE.txt
├── .env.example
├── START_PORTIFY.bat        One-click Windows starter
├── WINDOWS_ME_KAISE_CHALAYE.txt  Simple Windows instructions
└── README.md
```

## Windows one-click start

Extract the ZIP, open the `Portify` folder and double-click
**`START_PORTIFY.bat`**. It checks/installs Python (via winget — if it
installs, close the window and double-click the .bat again), creates the
backend virtual environment, installs backend and frontend packages,
starts both servers and opens <http://localhost:5173>. Manual setup
below works on every OS.

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer (with npm)

## Setup & running

### Windows — one click (easiest)

Extract the ZIP, open the `Portify` folder and double-click
**`START_PORTIFY.bat`**. It checks for Python (installing Python 3.12 via
`winget` if missing — close the window and run the script again after that
install), creates the backend virtual environment, installs backend and
frontend packages, starts both servers in separate windows, and opens
<http://localhost:5173>. Keep both server windows open while using the app.
Simple step-by-step instructions are in `WINDOWS_ME_KAISE_CHALAYE.txt`.

### Manual setup (any OS)

You need **two terminals**: one for the backend, one for the frontend.
Run each `cd` from the folder that contains `Portify` — if you are already
inside the `Portify` folder, use `cd backend` / `cd frontend` instead.

### 1. Backend (terminal 1)

```bash
cd Portify/backend
python -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend is now at <http://127.0.0.1:8000> — interactive API docs at
<http://127.0.0.1:8000/docs>, health check at `/api/health`.

### 2. Frontend (terminal 2)

```bash
cd Portify/frontend
npm install
npm run dev
```

Open <http://localhost:5173>, upload a resume PDF (try
`sample-resume/Alex_Sharma_Sample_Resume.pdf`), click
**Generate my portfolio**, pick one of the 20 templates in the gallery
(Preview shows it full-screen with your data), then **Use This
Template** to generate and download the final portfolio.

> In development the Vite dev server proxies `/api` to the backend, so no
> CORS or URL configuration is needed. For a production build:
> `npm run build` (output in `frontend/dist/`), and set
> `VITE_API_BASE_URL` if the API is hosted on another origin.

### Environment variables

See [`.env.example`](.env.example). All are optional:

| Variable | Default | Purpose |
| --- | --- | --- |
| `MAX_UPLOAD_MB` | `5` | Maximum resume PDF size |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins |
| `GENERATED_DIR` | `backend/generated` | Where generated portfolio JSON is stored |
| `VITE_API_BASE_URL` | *(empty)* | Frontend API base URL (empty = same origin / dev proxy) |

No API keys are required or used anywhere.

## API documentation

Base URL (local): `http://127.0.0.1:8000`. Full interactive docs at `/docs`.

### `GET /api/health`
Returns `{"status": "ok", "max_upload_mb": 5.0}`.

### `POST /api/resume/upload`
Multipart form upload, field name `file`, PDF only, max size configurable.

```bash
curl -F file=@sample-resume/Alex_Sharma_Sample_Resume.pdf \
  http://127.0.0.1:8000/api/resume/upload
```

Response `200`:
```json
{
  "profile": {
    "name": "Alex Sharma",
    "headline": "Full Stack Developer",
    "summary": "Full stack developer who builds…",
    "contact": {
      "email": "alex.sharma@example.com",
      "phone": "+91 98765 43210",
      "location": "Bengaluru, India",
      "linkedin": "https://linkedin.com/in/alexsharma",
      "github": "https://github.com/alexsharma",
      "website": ""
    },
    "education":  [{ "title": "…", "institution": "…", "period": "…", "details": [] }],
    "experience": [{ "role": "…", "company": "…", "period": "…", "location": "", "description": [] }],
    "skills": ["Python", "TypeScript", "React"],
    "projects": [{ "name": "…", "description": "…", "technologies": [], "link": "" }],
    "certifications": [],
    "achievements": []
  },
  "pages": 1,
  "characters_extracted": 1768
}
```

Errors return `{"detail": "<human-readable message>"}` with status
`400` (not a PDF / empty), `413` (too large) or `422` (corrupted,
password-protected, scanned/no-text, or unrecognisable resume).

### `GET /api/templates`
Returns the 20 template metadata objects (`id`, `name`, `description`,
`categories`, `layout`, `palette`) used by the gallery.

### `POST /api/portfolio/preview`
Body: `{"profile": { … }, "template_id": "terminal-developer"}`.
Returns `{ "template_id", "standalone_html" }` — a live render of that
template with the supplied profile, without persisting anything. The
gallery uses this for thumbnails and full-screen previews, so switching
templates never requires re-uploading.

### `POST /api/portfolio/generate`
Body: `{"profile": { …structured profile as above… },
"template_id": "neo-brutalist"}` (`template_id` optional, defaults to
`gradient-modern`; unknown ids return `400`).
Returns `{ "id", "template_id", "profile", "html", "standalone_html" }`
where `html` is the `index.html` shipped in the ZIP and
`standalone_html` is the same page with CSS/JS inlined (used for
preview and full-page view). The selected template is stored with the
portfolio, so `GET /api/portfolio/{id}` and the download ZIP always use
the chosen design.

### `GET /api/portfolio/{id}`
Returns the same payload as generate for a previously generated portfolio
(`404` if the id is unknown).

### `GET /api/portfolio/{id}/download`
Downloads `<name>-portfolio.zip` containing `index.html`, `styles.css`,
`script.js`, `profile.json` and a short `README.txt`. Unzip and open
`index.html` — no server or build step needed.

## How resume parsing works

Deterministic and explainable — no LLM, nothing hallucinated
(`backend/app/parser.py`):

1. **Extract** — PyMuPDF pulls text (all pages) and hyperlink targets.
   Empty, non-PDF, corrupted, password-protected and scanned/no-text PDFs
   are rejected with specific messages before parsing.
2. **Segment** — lines are split into sections by recognising common
   headings and their aliases ("Work Experience", "Internships",
   "Technical Skills", "Featured Projects", "Awards", …). Everything
   before the first heading is the header block.
3. **Contact & identity** — email/phone/URLs via targeted regexes plus
   PDF hyperlink annotations (so a "LinkedIn" label linking to a profile
   still resolves); name and headline come from the header block.
4. **Sections** — skills are split on commas/pipes with category labels
   ("Languages: …") stripped; experience/education/projects are grouped
   into entries, date ranges are extracted, bullets become descriptions,
   and `Project | React, FastAPI` headers yield technology tags. The
   parser also copes with PDFs that lose blank lines between entries.
5. **Validate** — the result is a Pydantic `Profile`; absent information
   stays empty and the generator omits those sections entirely.

## How portfolio generation works

Resume data and presentation are fully separate: the same structured
profile JSON feeds every template. `backend/app/templates.py` is the
template registry — each of the 20 templates declares its metadata,
structural layout family (classic, sidebar, terminal, editorial, bento,
brutalist, glass, Swiss grid, two-column resume, centred, agency, …),
typography, colour palette and template-specific CSS.
`backend/app/generator.py` renders the profile into a designed,
responsive single-page site (cream/ink/violet-coral palette, Fraunces +
Inter typography, sticky nav, hero with monogram artwork, experience
timeline, project cards, skill chips, contact rows, scroll-reveal via
IntersectionObserver, `prefers-reduced-motion` respected). All resume
text is HTML-escaped. The same renderer produces the preview HTML and
the downloadable ZIP.

## Error handling

| Situation | Behaviour |
| --- | --- |
| Wrong file type | Inline message in the upload card; API `400` |
| Empty / oversized file (> 5 MB) | Inline message; API `400` / `413` |
| Corrupted PDF | API `422` with re-export guidance |
| Password-protected PDF | API `422` asking to remove the password |
| Scanned / image-only PDF | API `422` explaining text-based PDFs are required |
| Missing sections (no projects, etc.) | Those sections simply don't appear |
| Backend unreachable | Friendly "is the backend running?" message, retry by re-submitting |

Upload progress is real (bytes sent via XHR); later stages show an honest
spinner until the backend responds — no fake percentages.

## Testing

```bash
cd Portify/backend
pip install -r requirements-dev.txt
cd ..
backend/.venv/bin/python -m pytest tests/ -v   # or: python -m pytest tests/ -v
```

43 tests cover: end-to-end parsing of the sample resume, missing-section
resumes staying empty (nothing invented), non-PDF/empty/scanned/
password-protected rejection, the full upload → generate → download API
flow (including ZIP contents), wrong-extension and corrupted uploads,
unknown-portfolio `404`, and the template engine — 20 unique templates,
every template rendering the same data while hiding missing sections,
no two templates producing identical output, preview/generate/download
honouring the selected template, unknown-template `400`, and the
builder editor — all 8 projects rendering, skill-logo mapping with
letter fallback, customization (colours, fonts, card style, hidden/
reordered/renamed sections, hero/nav/doodle settings) applying to the
preview **and** the downloaded ZIP, doodle styles, and multi-project /
multi-role parsing without blank lines, and universal parsing across
synthetic resumes — designer (selected work, Behance link, awards),
business professional (no projects, structured certification with
credential ID), student (no projects/experience, languages/volunteer/
interests), experienced developer (3 jobs, GitHub vs live project
links, skill categories, certification verification URL, publications),
unknown-heading preservation, hyphenated line breaks, a two-column
PDF reading-order test, and 12 projects + 6 certifications with no
fixed-count assumptions, and embedded-hyperlink extraction — real
generated PDFs with clickable project titles and certificate names
(URLs absent from visible text) verifying repository/certificate
mapping, profile-vs-repo separation, plain-text + embedded mixing,
unassigned-link retention, URL classification, and the mapped links
rendering as buttons in the portfolio and downloaded ZIP, plus
realistic-format regressions: paragraph-description projects with
long titles and tech lines (3 projects stay 3) and a narrow-sidebar
layout (name, skills, projects, certifications all separated).
Verified end-to-end in the UI with such a resume: review screen
shows 3 projects with all repository links mapped, portfolio shows
3 project cards with working GitHub links and 2 View Certificate
buttons (`19-landing-doodles.png`, `20-editor-realistic-resume.png`).
- Verified against a real all-bold fresher resume format
  (`Name — Tech §` headers, certificate links in experience and
  achievements): 3 projects separated with correct repositories,
  3 View Certificate buttons, zero unassigned links, avatar picker
  in the editor (`21-avatar-picker.png`).
- Brush-up verified end-to-end: new landing sections, content edit
  reflecting live in preview, and a share link copied from the
  editor reopening the same portfolio (3 projects) in a fresh page
  (`22-landing-brushed.png`).

The frontend is type-checked and production-built with:

```bash
cd frontend && npm run build
```

### Verified manually (16 Dec 2026)

- Backend started with Uvicorn; frontend with Vite; sample resume uploaded
  **through the real UI** and via `curl` through the Vite proxy.
- Extracted profile verified field-by-field (2 experience, 2 projects,
  17 skills, 1 education, 2 certifications, 2 achievements).
- Template gallery verified in the browser: 20 live-thumbnail cards,
  search ("terminal" → 1 result), Dark filter (6 templates), full-screen
  live preview with prev/next switching and mobile size, select +
  "Use This Template", and Change-template after generating without
  re-uploading.
- All 20 template previews verified via the API to contain the same
  resume data (name, company, project, skill, education).
- Portfolio preview (desktop + mobile toggle), full-page open and ZIP
  download verified in a selected template (Neo-Brutalist); the unzipped
  site opened from disk and every section checked.
- Invalid extension (`400`), corrupted PDF (`422`) and oversized PDF
  (`413`) verified against the live API.
- Responsive landing page checked at 390 px width; screenshots in
  `screenshots/` are from these live runs.

### Verified manually (17 Dec 2026, builder editor)

- Playwright end-to-end against the real UI with a synthetic
  5-project / 17-skill resume: upload → gallery → editor showed
  **5 project cards and 17 skills with 17 technology logos**.
- Ocean Blue palette recoloured the live preview instantly; hiding the
  Projects section removed it live; undo/redo restored and re-hid it;
  reordering moved Projects above Experience; doodles toggled off/on;
  mobile preview width checked.
- Save + page refresh restored the editor with the same customization;
  Download produced a ZIP containing the customized colours, all
  5 projects and the skill logos; Reset restored template defaults.
- Screenshots `14-editor-live-preview.png`,
  `15-editor-mobile-preview.png` and `16-editor-after-refresh.png`
  are from this run.
- Universal parsing verified the same night with designer, business
  and student resume PDFs through the live API and the real UI
  (designer: 2 projects + Awards section in the editor,
  `17-editor-designer-resume.png`).
- Embedded-links flow verified end-to-end in the UI: upload →
  Extraction Preview showing both repository links and both
  certificate links mapped to their entries
  (`18-extraction-review.png`) → gallery → editor, with GitHub and
  View Certificate buttons present in the live portfolio.

## Sample resume

`sample-resume/Alex_Sharma_Sample_Resume.pdf` is fully synthetic (fictional
person, `example.com` email). Regenerate it any time with
`python sample-resume/generate_sample.py` (requires PyMuPDF).

## Deployment (Vercel)

The live site runs on Vercel from this repository: the React frontend is
built as a static site and the FastAPI backend runs as a Python
serverless function (`api/index.py`), wired together by `vercel.json`
(`/api/*` rewrites to the function). Portfolio ZIP download is stateless
(`POST /api/portfolio/download`), so it works across serverless
instances. Every push to `main` redeploys automatically.

## Known limitations

- Scanned/image-only PDFs are not OCR-processed; they are detected and
  reported clearly instead.
- Parsing is rule-based: very unconventional layouts (multi-column
  sidebars, tables for skills) may extract imperfectly. Standard
  single-column resumes with clear headings work best.
- Generated portfolios are stored locally (memory + JSON files); there is
  no account system or hosted publishing — download the ZIP and host it
  anywhere static.
