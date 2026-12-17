import { motion } from "framer-motion";
import { ArrowRight, ArrowUpRight, FileText } from "lucide-react";
import Logo from "./Logo";
import UploadCard from "./UploadCard";
import { DoodleCheck, DoodleCircle, DoodleHeart, DoodlePlane, DoodleSparkles, DoodleSpiral, DoodleStar, Squiggle } from "./Doodles";
import ThemeToggle from "./ThemeToggle";

interface Props {
  onSubmit: (file: File) => void;
  serverError: string;
}

const fadeUp = {
  initial: { opacity: 0, y: 18 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: "-60px" },
  transition: { duration: 0.55 },
};

/** Little hand-drawn character: person + laptop + coffee. */
function DoodlePerson({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 200 170" fill="none" aria-hidden="true" className={className}>
      <circle cx="70" cy="42" r="24" stroke="currentColor" strokeWidth="4" />
      <path d="M52 34 q18 -16 36 0" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <circle cx="62" cy="42" r="2.6" fill="currentColor" />
      <circle cx="79" cy="42" r="2.6" fill="currentColor" />
      <path d="M62 54 q8 6 17 0" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" />
      <path d="M70 66 v44 M70 84 l-30 16 M70 84 l34 10" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M70 110 l-20 42 M70 110 l26 40" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <rect x="104" y="78" width="62" height="42" rx="6" stroke="currentColor" strokeWidth="4" />
      <path d="M98 128 h74" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M118 92 l10 8 -10 8 M138 108 h14" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M160 34 h18 v16 h-18 z M178 38 q10 4 0 10" stroke="currentColor" strokeWidth="3.5" strokeLinejoin="round" />
      <path d="M166 26 q3 -6 0 -11 M174 26 q3 -6 0 -11" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}


/** Stick-figure doodle characters in different poses. */
function StickFigure({ pose, className = "" }: { pose: string; className?: string }) {
  const head = (
    <>
      <circle cx="60" cy="34" r="20" stroke="currentColor" strokeWidth="4" />
      <path d="M45 27 q15 -13 30 0" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <circle cx="53" cy="34" r="2.4" fill="currentColor" />
      <circle cx="67" cy="34" r="2.4" fill="currentColor" />
      <path d="M53 44 q7 5 14 0" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" />
    </>
  );
  const poses: Record<string, React.ReactNode> = {
    wave: (<>
      <path d="M60 54 v42 M60 68 l-26 14 M60 68 l24 -26" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M60 96 l-18 40 M60 96 l20 38" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M92 30 q6 -8 14 -6 M94 42 q9 -4 14 2" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </>),
    point: (<>
      <path d="M60 54 v42 M60 68 l-24 16 M60 68 h38" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M60 96 l-18 40 M60 96 l20 38" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M104 58 l10 10 -10 10" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
    </>),
    celebrate: (<>
      <path d="M60 54 v42 M60 66 l-28 -24 M60 66 l28 -24" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M60 96 l-20 38 M60 96 l22 36" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M22 22 l4 8 M98 20 l-3 9 M60 4 v10" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </>),
    read: (<>
      <path d="M60 54 v42 M60 70 l-14 18 M60 70 l14 18" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M60 96 l-18 40 M60 96 l20 38" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M38 84 q11 -6 22 0 q11 -6 22 0 v22 q-11 -6 -22 0 q-11 -6 -22 0 Z" stroke="currentColor" strokeWidth="3.5" strokeLinejoin="round" />
    </>),
    thumbs: (<>
      <path d="M60 54 v42 M60 68 l-26 14 M60 68 l26 -6" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M60 96 l-18 40 M60 96 l20 38" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
      <path d="M88 62 v-12 q0 -6 6 -6 q5 0 4 7 l-1 5 h9 q4 0 3 5 l-2 12 q-1 5 -6 5 h-13 Z" stroke="currentColor" strokeWidth="3.5" strokeLinejoin="round" />
    </>),
  };
  return (
    <svg viewBox="0 0 120 145" fill="none" aria-hidden="true" className={className}>
      {head}
      {poses[pose] ?? poses.wave}
    </svg>
  );
}

function Sticker({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <span className={`inline-block rounded-full border-2 border-ink px-3.5 py-1 text-xs font-extrabold uppercase tracking-wider shadow-[3px_3px_0_#1c1917] ${className}`}>
      {children}
    </span>
  );
}

const TEMPLATES: [string, string, string][] = [
  ["Studio", "Oversized type, expanding work rows", "bg-[#f5efe4]"],
  ["Canvas", "Bright cards, pill buttons, recruiter-ready", "bg-white"],
  ["Midnight", "Terminal hero, glowing timeline", "bg-[#14121f] text-white"],
  ["Editorial", "Warm paper, towering serif masthead", "bg-[#faf3e3]"],
  ["Bento", "Every section a tile, great on mobile", "bg-[#eef4ff]"],
  ["Swiss", "Numbered sections, colour-flood hover", "bg-white"],
  ["Brutal", "Hard shadows, sticker labels, pressy buttons", "bg-[#ffe45e]"],
  ["Ledger", "Typeset paper CV, prints clean", "bg-[#f7f5ef]"],
];

export default function Landing({ onSubmit, serverError }: Props) {
  return (
    <div id="top" className="landing-root overflow-x-clip bg-[#faf6ee]">
      <header className="sticky top-0 z-40 bg-[#faf6ee]/90 backdrop-blur border-b-2 border-ink/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex items-center gap-6">
          <Logo />
          <nav className="hidden md:flex gap-6 text-sm font-semibold text-muted ml-4">
            <a className="hover:text-violet" href="#why">Why Portify</a>
            <a className="hover:text-violet" href="#templates">Templates</a>
            <a className="hover:text-violet" href="#how">How it works</a>
            <a className="hover:text-violet" href="#faq">FAQ</a>
          </nav>
          <span className="ml-auto"><ThemeToggle /></span>
          <a href="#upload"
            className="inline-flex items-center gap-1.5 rounded-full bg-ink text-white font-bold px-5 py-2.5 text-sm shadow-[3px_3px_0_#6c4cf1] hover:translate-x-0.5 hover:translate-y-0.5 hover:shadow-none transition">
            Upload resume <ArrowRight size={16} />
          </a>
        </div>
      </header>

      {/* Announcement */}
      <div className="bg-ink text-white text-center text-sm font-semibold py-2.5 px-4">
        New: 20 templates, shareable links and one-click export.{" "}
        <a href="#templates" className="underline decoration-coral decoration-2 underline-offset-4 hover:text-coral">
          See templates
        </a>
      </div>

      {/* Hero */}
      <section className="relative">
        <div aria-hidden className="absolute inset-0 opacity-[0.35]"
          style={{ backgroundImage: "radial-gradient(#d8cfc0 1.4px, transparent 1.4px)", backgroundSize: "26px 26px" }} />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 pt-16 pb-20 lg:pt-24 grid lg:grid-cols-[1.15fr_1fr] gap-14 items-center">
          <motion.div className="min-w-0" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <div className="flex flex-wrap items-center gap-3">
              <Sticker className="bg-[#ffe45e] -rotate-2">no forms</Sticker>
              <Sticker className="bg-white rotate-1">no fuss</Sticker>
              <Sticker className="bg-[#ffd6c9] -rotate-1">just your PDF</Sticker>
            </div>
            <h1 className="relative font-display font-semibold text-6xl sm:text-7xl xl:text-[5.6rem] leading-[0.98] mt-8 tracking-tight">
              Your resume,
              <br />
              but make it a{" "}
              <span className="relative inline-block italic text-violet">
                website.
                <Squiggle className="absolute -bottom-3 left-0 w-full text-coral" />
              </span>
              <DoodleStar className="absolute -top-6 right-4 w-10 text-amber-400 rotate-12 hidden sm:block" />
            </h1>
            <p className="text-muted text-xl mt-8 max-w-xl leading-relaxed">
              Drop in a PDF. Portify reads every section — bold headings,
              sidebar layouts, even the links hiding behind a § — and hands
              you a portfolio you can share in a minute.
            </p>
            <div className="mt-9 flex items-end gap-5">
              <DoodlePerson className="w-56 text-ink shrink-0" />
              <div className="pb-3">
                <p className="font-display italic text-lg leading-snug">
                  you, sipping coffee…
                  <br />
                  <span className="text-muted">while Portify does the boring bit</span>
                </p>
              </div>
            </div>
          </motion.div>

          <motion.div id="upload" className="relative scroll-mt-28"
            initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.12 }}>
            <Sticker className="absolute -top-4 -left-2 z-10 bg-coral text-white -rotate-6">
              start here ↓
            </Sticker>
            <div className="rotate-1">
              <UploadCard onSubmit={onSubmit} serverError={serverError} />
            </div>
            <p className="mt-4 text-sm text-muted flex items-center gap-2">
              <FileText size={15} className="text-violet" />
              Text-based PDFs up to 5 MB. Processed in memory, never stored.
            </p>
          </motion.div>
        </div>
      </section>

      {/* Marquee */}
      <section aria-hidden className="overflow-hidden border-y-2 border-ink bg-[#ffe45e] py-3 -rotate-1 scale-[1.02]">
        <div className="marquee-track flex w-max gap-8 whitespace-nowrap font-display text-lg font-semibold">
          {[0, 1].map((copy) => (
            <span key={copy} className="flex gap-8">
              {["Projects", "Experience", "Skills with logos", "Certifications",
                "GitHub links", "20 templates", "Live preview", "Shareable link",
                "One-click download", "Doodles"].map((word) => (
                <span key={word} className="flex items-center gap-8">
                  {word} <span className="text-coral">✦</span>
                </span>
              ))}
            </span>
          ))}
        </div>
      </section>

      {/* Why — numbered editorial rows */}
      <section id="why" className="max-w-7xl mx-auto px-4 sm:px-6 py-20 scroll-mt-24">
        <motion.div {...fadeUp} className="flex items-end justify-between gap-6">
          <div>
          <p className="font-display italic text-violet text-lg">so, why Portify? <DoodleSpiral className="inline-block w-7 text-coral align-middle ml-1" /></p>
          <h2 className="font-display text-4xl sm:text-6xl font-semibold mt-3 max-w-3xl leading-[1.05]">
            For people who would rather be doing literally anything else than
            building a website.
          </h2>
          </div>
          <div className="hidden md:block text-center shrink-0">
            <StickFigure pose="wave" className="w-28 text-ink" />
            <p className="font-display italic text-muted mt-1">hi, that's you</p>
          </div>
        </motion.div>
        <div className="mt-14 border-t-2 border-ink">
          {[
            ["01", "no more website builders", "Skip the drag-and-drop marathon.",
             "No templates to fill in, no forms to retype. Upload your resume once and every section lands where it belongs — experience, projects, skills, education, certifications, achievements, links."],
            ["02", "it actually reads it", "Reads your resume the way a recruiter would.",
             "Bold headings, two-column layouts, dates and embedded clickable links are understood. Anything that is not in your resume simply does not appear. Nothing is ever made up."],
            ["03", "twenty looks", "A look for every kind of person.",
             "Quiet and classic, loud and playful, or typeset like a printed CV. Switch between twenty templates in a click and recolour them to taste."],
            ["04", "yours to keep", "Share a link. Or take the whole website with you.",
             "Send a private share link that carries your whole portfolio, no account needed. Or download a ZIP / single HTML file and host it anywhere, for free."],
            ["05", "fix anything", "Change a word, see it instantly.",
             "Edit any field, reorder entries or hide a section, and watch the preview update on desktop, tablet and phone. What you see is exactly what you download."],
          ].map(([num, kicker, title, body]) => (
            <motion.article key={num} {...fadeUp}
              className="group grid md:grid-cols-[90px_1fr_1.2fr] gap-4 md:gap-8 items-baseline border-b-2 border-ink/10 py-9 px-2 transition hover:bg-white/70">
              <span className="font-display text-5xl font-semibold text-ink/15 group-hover:text-violet transition">{num}</span>
              <div>
                <p className="font-display italic text-coral">{kicker}</p>
                <h3 className="font-display text-2xl sm:text-3xl font-semibold mt-1">{title}</h3>
              </div>
              <p className="text-muted text-lg leading-relaxed">{body}</p>
            </motion.article>
          ))}
        </div>
      </section>

      {/* Templates */}
      <section id="templates" className="bg-ink text-white scroll-mt-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-20">
          <motion.div {...fadeUp} className="flex flex-wrap items-end justify-between gap-6">
            <div>
              <p className="font-display italic text-coral text-lg">pick your vibe <DoodleHeart className="inline-block w-6 text-coral align-middle ml-1 -rotate-6" /></p>
              <h2 className="font-display text-4xl sm:text-6xl font-semibold mt-3">Twenty looks. One upload.</h2>
            </div>
            <div className="hidden lg:block text-center shrink-0">
              <StickFigure pose="point" className="w-28 text-white" />
              <p className="font-display italic text-white/60 mt-1">pick one, any one</p>
            </div>
            <p className="text-white/60 text-lg max-w-md">
              Every template is responsive, gently animated and hides
              anything your resume does not include. A few favourites:
            </p>
          </motion.div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mt-12">
            {TEMPLATES.map(([name, desc, bg], i) => (
              <motion.article key={name} {...fadeUp}
                className={`${bg} text-ink rounded-3xl p-5 border-2 border-white/10 transition hover:-translate-y-1.5 hover:rotate-[-0.5deg] ${name === "Midnight" ? "!text-white" : ""}`}>
                <div className="rounded-2xl border-2 border-current/10 bg-white/40 p-4 min-h-[118px]">
                  <p className="font-display text-2xl font-semibold leading-none">Alex Sharma</p>
                  <p className="text-xs opacity-60 mt-1.5">Full Stack Developer</p>
                  <div className="flex gap-1.5 mt-4">
                    <span className="h-2 w-14 rounded-full bg-current opacity-70" />
                    <span className="h-2 w-9 rounded-full bg-current opacity-40" />
                    <span className="h-2 w-11 rounded-full bg-current opacity-25" />
                  </div>
                  <div className="grid grid-cols-2 gap-2 mt-3">
                    <span className="h-9 rounded-xl bg-current opacity-10" />
                    <span className="h-9 rounded-xl bg-current opacity-10" />
                  </div>
                </div>
                <div className="flex items-center gap-2 mt-4">
                  <h3 className="font-display text-xl font-semibold">{name}</h3>
                  {i === 0 && <Sticker className="bg-coral text-white !text-[10px] rotate-2">favourite</Sticker>}
                  <ArrowUpRight size={17} className="ml-auto opacity-50" />
                </div>
                <p className="text-sm opacity-70 mt-1.5 leading-relaxed">{desc}</p>
              </motion.article>
            ))}
          </div>
          <p className="text-white/50 mt-8 text-sm">
            Plus Minimal Professional, Corporate Executive, Glassmorphism,
            Tech Startup, Elegant Dark, Gradient Modern, Timeline, Personal
            Brand, Minimal Light, Creative Agency, Modern Resume and more.
          </p>
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="max-w-7xl mx-auto px-4 sm:px-6 py-20 scroll-mt-24">
        <motion.div {...fadeUp}>
          <p className="font-display italic text-violet text-lg">how it works <DoodleCheck className="inline-block w-6 text-emerald-500 align-middle ml-1" /></p>
          <h2 className="font-display text-4xl sm:text-6xl font-semibold mt-3">
            Four steps. You only do the first one.
          </h2>
          <div className="mt-6 flex items-center gap-4">
            <StickFigure pose="read" className="w-24 text-ink" />
            <p className="font-display italic text-lg text-muted">
              step one is just… uploading.<br />we handle the reading.
            </p>
          </div>
        </motion.div>
        <div className="grid md:grid-cols-4 gap-5 mt-12">
          {[
            ["1", "Drop your PDF", "Any text-based resume from Word, Google Docs, Canva or LaTeX.", "← that's you"],
            ["2", "We read it", "Sections, dates, columns, bold headings and hidden links pulled out. Nothing invented.", ""],
            ["3", "Pick a look", "Twenty templates, live preview on any device, every field editable.", ""],
            ["4", "Share it", "Copy a private link or download the website to host anywhere.", ""],
          ].map(([num, title, body, note], i) => (
            <motion.article key={num} {...fadeUp}
              className={`relative rounded-3xl border-2 border-ink bg-white p-6 shadow-[5px_5px_0_#1c1917] ${i % 2 ? "md:translate-y-4 rotate-[0.6deg]" : "-rotate-[0.6deg]"}`}>
              <span className="font-display text-5xl font-semibold text-violet">{num}</span>
              <h3 className="font-bold text-lg mt-3">{title}</h3>
              <p className="text-muted mt-2 leading-relaxed">{body}</p>
              {note && <p className="font-display italic text-coral mt-3">{note}</p>}
            </motion.article>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="bg-white border-y-2 border-ink/10 scroll-mt-24">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 py-20">
          <motion.div {...fadeUp}>
            <p className="font-display italic text-violet text-lg">good questions <DoodleSparkles className="inline-block w-9 text-violet/60 align-middle ml-1" /></p>
            <h2 className="font-display text-4xl sm:text-6xl font-semibold mt-3">Before you ask…</h2>
            <div className="mt-6 flex items-center gap-4">
              <StickFigure pose="thumbs" className="w-24 text-ink" />
              <p className="font-display italic text-lg text-muted">
                short answers, honest ones.
              </p>
            </div>
          </motion.div>
          <div className="mt-12 divide-y-2 divide-ink/10 border-y-2 border-ink/10">
            {[
              ["What kind of resume works best?",
               "Any text-based PDF from Word, Google Docs, Canva or LaTeX. Single-column, two-column and sidebar layouts all work, bold headings and hidden clickable links included. Scanned images get a clear message instead of made-up content."],
              ["Is my resume stored anywhere?",
               "No. The PDF is processed in memory and discarded. Your portfolio lives in your browser, and share links carry the data inside the link itself — no account, no server copy."],
              ["What if something was parsed incorrectly?",
               "The extraction preview shows every project, link and certificate before you choose a template, and the editor lets you fix fields, hide sections and reorder them with a live preview."],
              ["Can I host it myself?",
               "Yes — download the standalone ZIP or a single HTML file and drop it on any static host, then point your domain at it."],
              ["Does it use AI?",
               "No. Portify uses a deterministic parser, so the same resume always produces the same portfolio, and nothing is ever invented."],
            ].map(([question, answer]) => (
              <details key={question} className="group py-6">
                <summary className="flex cursor-pointer items-center justify-between font-display font-semibold text-xl list-none">
                  {question}
                  <span className="text-violet transition group-open:rotate-45 text-3xl leading-none">+</span>
                </summary>
                <p className="text-muted mt-3 leading-relaxed max-w-3xl text-lg">{answer}</p>
              </details>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="relative max-w-7xl mx-auto px-4 sm:px-6 py-24 text-center overflow-hidden">
        <DoodleSparkles className="absolute left-[12%] top-10 w-16 text-violet/40 hidden md:block" />
        <DoodleStar className="absolute right-[14%] top-16 w-10 text-amber-400 rotate-12 hidden md:block" />
        <DoodlePlane className="absolute right-[10%] bottom-14 w-16 text-coral/70 hidden md:block" />
        <motion.div {...fadeUp}>
          <p className="font-display italic text-coral text-xl">let's gooo</p>
          <h2 className="relative inline-block font-display text-5xl sm:text-7xl font-semibold mt-3">
            Ready when your{" "}
            <span className="relative inline-block px-2">
              resume
              <DoodleCircle className="absolute -inset-x-2 -inset-y-3 w-[calc(100%+16px)] h-[calc(100%+24px)] text-violet/70" />
            </span>{" "}
            is.
          </h2>
          <p className="text-muted text-xl mt-6">
            One upload. A portfolio you would actually be proud to send.
          </p>
          <a href="#upload"
            className="inline-flex items-center gap-2 mt-9 rounded-full bg-violet text-white font-bold px-9 py-4 text-lg shadow-[4px_4px_0_#1c1917] hover:translate-x-0.5 hover:translate-y-0.5 hover:shadow-none transition">
            Build my portfolio <ArrowRight size={19} />
          </a>
          <p className="text-muted text-sm mt-5">
            Free, no account, nothing stored on our servers.
          </p>
          <div className="mt-10 flex flex-col items-center">
            <StickFigure pose="celebrate" className="w-32 text-ink" />
            <p className="font-display italic text-muted mt-1">future you, portfolio live</p>
          </div>
        </motion.div>
      </section>

      <footer className="border-t-2 border-ink/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 flex flex-wrap items-center gap-4">
          <Logo />
          <p className="text-muted text-sm">
            Turn a resume PDF into a portfolio website — automatically.
          </p>
          <p className="text-muted text-sm ml-auto">Built with React, FastAPI &amp; PyMuPDF.</p>
        </div>
      </footer>
    </div>
  );
}
