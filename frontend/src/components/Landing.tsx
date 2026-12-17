import { motion } from "framer-motion";
import {
  ArrowRight, Briefcase, FileText, GraduationCap, LayoutTemplate,
  ShieldCheck, Sparkles, Wand2, Zap,
} from "lucide-react";
import Logo from "./Logo";
import UploadCard from "./UploadCard";
import { DoodleArrow, DoodleSparkles, DoodleStar, Squiggle } from "./Doodles";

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

export default function Landing({ onSubmit, serverError }: Props) {
  return (
    <div id="top" className="overflow-x-clip">
      <header className="sticky top-0 z-40 bg-cream/90 backdrop-blur border-b border-line">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex items-center gap-6">
          <Logo />
          <nav className="hidden md:flex gap-6 text-sm font-semibold text-muted ml-4">
            <a className="hover:text-violet" href="#how">How it works</a>
            <a className="hover:text-violet" href="#features">Features</a>
            <a className="hover:text-violet" href="#example">Example</a>
          </nav>
          <a
            href="#upload"
            className="ml-auto inline-flex items-center gap-1.5 rounded-full bg-ink text-white font-bold px-5 py-2.5 text-sm hover:bg-violet hover:shadow-lift transition"
          >
            Upload resume <ArrowRight size={16} />
          </a>
        </div>
      </header>

      {/* Hero + upload */}
      <section className="relative">
        <div aria-hidden className="absolute -top-32 -right-32 w-[480px] h-[480px] rounded-full bg-gradient-to-br from-violet/25 to-coral/25 blur-3xl" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 pt-14 pb-16 lg:pt-20 grid lg:grid-cols-2 gap-12 items-center">
          <motion.div className="min-w-0" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <p className="inline-flex items-center gap-2 rounded-full bg-white border border-line px-3.5 py-1.5 text-sm font-semibold text-muted">
              <Sparkles size={15} className="text-violet" /> Resume → Portfolio, automatically
            </p>
            <h1 className="relative font-display font-semibold text-5xl sm:text-6xl xl:text-7xl leading-[1.02] mt-6">
              Your resume deserves more than a{" "}
              <span className="relative inline-block text-transparent bg-clip-text bg-gradient-to-r from-violet to-coral">
                PDF.
                <Squiggle className="absolute -bottom-2 left-0 w-full text-coral" />
              </span>
              <DoodleStar className="absolute -top-4 right-2 w-9 text-amber-400 rotate-12 hidden sm:block" />
              <DoodleSparkles className="absolute top-16 -left-8 w-12 text-violet/50 hidden xl:block" />
            </h1>
            <p className="text-muted text-lg mt-6 max-w-xl leading-relaxed">
              Upload your resume and Portify reads it, organises your experience,
              skills and projects, and designs a polished portfolio website around
              your story — in seconds, with zero manual typing.
            </p>

            <DoodleArrow className="w-16 text-coral mt-6 ml-24 hidden lg:block rotate-6" />
            {/* Transformation visual */}
            <div className="mt-9 flex items-center gap-3 sm:gap-4 max-w-xl">
              <div className="flex-1 min-w-0 bg-white border border-line rounded-2xl shadow-card p-4 rotate-[-2deg]">
                <div className="flex items-center gap-2 text-sm font-bold">
                  <FileText size={16} className="text-coral" /> resume.pdf
                </div>
                <div className="mt-3 space-y-2">
                  <div className="h-2 rounded bg-ink/70 w-2/3" />
                  <div className="h-2 rounded bg-line w-full" />
                  <div className="h-2 rounded bg-line w-5/6" />
                  <div className="h-2 rounded bg-line w-3/4" />
                </div>
              </div>
              <span className="grid place-items-center w-11 h-11 rounded-full bg-ink text-white shrink-0 shadow-lift">
                <Wand2 size={19} />
              </span>
              <div className="flex-1 min-w-0 bg-ink text-white rounded-2xl shadow-card p-4 rotate-[2deg]">
                <div className="flex items-center gap-2 text-sm font-bold">
                  <LayoutTemplate size={16} className="text-coral" /> your.portfolio
                </div>
                <p className="font-display text-xl mt-2.5 leading-tight">Alex Sharma</p>
                <p className="text-white/60 text-xs">Full Stack Developer</p>
                <div className="flex flex-wrap gap-1.5 mt-3">
                  {["React", "FastAPI", "SQL"].map((s) => (
                    <span key={s} className="text-[11px] font-semibold bg-white/10 rounded-full px-2 py-0.5">{s}</span>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>

          <motion.div
            id="upload"
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.12 }}
            className="scroll-mt-28"
          >
            <UploadCard onSubmit={onSubmit} serverError={serverError} />
          </motion.div>
        </div>
      </section>


      {/* Marquee */}
      <section aria-hidden className="overflow-hidden border-y border-line bg-ink py-3.5 -rotate-1 scale-[1.02]">
        <div className="marquee-track flex w-max gap-8 whitespace-nowrap text-white font-display text-lg">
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

      {/* How it works */}
      <section id="how" className="max-w-7xl mx-auto px-4 sm:px-6 py-16 scroll-mt-24">
        <motion.div {...fadeUp}>
          <p className="text-violet font-bold uppercase tracking-[0.16em] text-xs">How it works</p>
          <h2 className="font-display text-4xl sm:text-5xl font-semibold mt-3">Three steps. No forms.</h2>
        </motion.div>
        <div className="grid md:grid-cols-3 gap-5 mt-10">
          {[
            [FileText, "1 · Upload your PDF", "Drop in the resume you already have. Text-based PDFs up to 5 MB, single or multi-page."],
            [Wand2, "2 · Portify reads it", "The backend extracts your details and organises them into sections — nothing is invented, missing sections are simply skipped."],
            [LayoutTemplate, "3 · Get your portfolio", "Preview it on desktop and mobile, open it full-screen, or download a standalone ZIP you can host anywhere."],
          ].map(([Icon, title, body]) => {
            const StepIcon = Icon as typeof FileText;
            return (
              <motion.article key={title as string} {...fadeUp} className="bg-white border border-line rounded-3xl p-7 shadow-card">
                <span className="grid place-items-center w-12 h-12 rounded-2xl bg-violet-soft text-violet">
                  <StepIcon size={22} />
                </span>
                <h3 className="font-bold text-lg mt-5">{title as string}</h3>
                <p className="text-muted mt-2 leading-relaxed">{body as string}</p>
              </motion.article>
            );
          })}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="bg-ink text-white scroll-mt-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
          <motion.div {...fadeUp}>
            <p className="text-coral font-bold uppercase tracking-[0.16em] text-xs">Why Portify</p>
            <h2 className="font-display text-4xl sm:text-5xl font-semibold mt-3">Built to make you look hired.</h2>
          </motion.div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mt-10">
            {[
              [Zap, "Seconds, not hours", "Deterministic parsing on the backend — no API keys, no waiting on an LLM."],
              [Briefcase, "Every section, organised", "Experience timeline, projects with tech tags, skills, education, certifications and achievements."],
              [ShieldCheck, "Honest by design", "Only what your resume says. Scanned or locked PDFs get a clear explanation, never fabricated content."],
              [GraduationCap, "Interview-ready", "Clean architecture, typed APIs and a downloadable site you can explain line by line."],
            ].map(([Icon, title, body]) => {
              const FeatureIcon = Icon as typeof Zap;
              return (
                <motion.article key={title as string} {...fadeUp} className="rounded-3xl bg-white/5 border border-white/10 p-6">
                  <FeatureIcon size={24} className="text-coral" />
                  <h3 className="font-bold mt-4">{title as string}</h3>
                  <p className="text-white/60 text-sm mt-2 leading-relaxed">{body as string}</p>
                </motion.article>
              );
            })}
          </div>
        </div>
      </section>

      {/* Example */}
      <section id="example" className="max-w-7xl mx-auto px-4 sm:px-6 py-16 scroll-mt-24">
        <div className="grid lg:grid-cols-[1fr_1.2fr] gap-10 items-center">
          <motion.div {...fadeUp}>
            <p className="text-violet font-bold uppercase tracking-[0.16em] text-xs">Example output</p>
            <h2 className="font-display text-4xl sm:text-5xl font-semibold mt-3">
              From one page of text to a personal brand.
            </h2>
            <p className="text-muted text-lg mt-5 leading-relaxed">
              This preview was generated from the synthetic sample resume included
              in the project (<span className="font-semibold text-ink">sample-resume/</span>).
              Try it yourself — upload that file and watch the same portfolio appear.
            </p>
            <a href="#upload" className="inline-flex items-center gap-2 mt-7 rounded-full bg-ink text-white font-bold px-6 py-3.5 hover:bg-violet hover:shadow-lift transition">
              Try it with your resume <ArrowRight size={18} />
            </a>
          </motion.div>
          <motion.div {...fadeUp} className="rounded-[1.6rem] border border-line bg-white shadow-card overflow-hidden">
            <div className="flex items-center gap-2 px-4 py-3 border-b border-line bg-cream/70">
              <span className="w-3 h-3 rounded-full bg-[#FF5F57]" />
              <span className="w-3 h-3 rounded-full bg-[#FEBC2E]" />
              <span className="w-3 h-3 rounded-full bg-[#28C840]" />
              <span className="ml-3 text-sm text-muted">alexsharma.portfolio</span>
            </div>
            <div className="p-7 sm:p-9 bg-cream">
              <p className="text-violet font-bold uppercase tracking-[0.16em] text-xs">Hello, I'm</p>
              <p className="font-display text-4xl sm:text-5xl font-semibold mt-2">Alex Sharma</p>
              <p className="text-muted text-lg mt-2">Full Stack Developer · Bengaluru, India</p>
              <div className="flex flex-wrap gap-2 mt-5">
                {["Python", "TypeScript", "React", "FastAPI", "PostgreSQL"].map((s) => (
                  <span key={s} className="bg-ink text-white text-sm font-semibold rounded-full px-3.5 py-1.5">{s}</span>
                ))}
              </div>
              <div className="grid sm:grid-cols-2 gap-4 mt-7">
                {[
                  ["Career Platform", "Job-matching platform with resume parsing and skill-based search."],
                  ["Analytics Dashboard", "Real-time product analytics with custom charts and saved views."],
                ].map(([name, desc]) => (
                  <div key={name} className="bg-white border border-line rounded-2xl p-5 shadow-card">
                    <p className="font-bold">{name}</p>
                    <p className="text-muted text-sm mt-1.5 leading-relaxed">{desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </motion.div>
        </div>
      </section>


      {/* Templates strip */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <motion.div {...fadeUp}>
          <p className="text-violet font-bold uppercase tracking-[0.16em] text-xs">Pick your vibe</p>
          <h2 className="font-display text-4xl sm:text-5xl font-semibold mt-3">
            Twenty looks. One upload.
          </h2>
          <p className="text-muted text-lg mt-4 max-w-2xl">
            Minimal, corporate, terminal, bento, brutalist and more — every
            template renders the same extracted data, recolours to your
            palette and hides whatever your resume does not include.
          </p>
        </motion.div>
        <div className="flex flex-wrap gap-2.5 mt-9">
          {["Minimal Professional", "Modern Developer", "Creative Designer",
            "Corporate Executive", "Glassmorphism", "Swiss Minimal",
            "Tech Startup", "Terminal Developer", "Elegant Dark",
            "Gradient Modern", "Editorial Portfolio", "Bento Grid",
            "Timeline Professional", "Personal Brand", "Neo-Brutalist",
            "Minimal Light", "Creative Agency", "Modern Resume",
            "Developer Portfolio Pro", "Premium Glass Dark"].map((name, i) => (
            <span key={name}
              className={`rounded-full border px-4 py-2 font-semibold text-sm transition hover:-translate-y-0.5 ${
                i % 5 === 0 ? "bg-ink text-white border-ink"
                : i % 5 === 1 ? "bg-violet-soft text-violet border-violet/20"
                : "bg-white border-line"}`}>
              {name}
            </span>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section className="bg-white border-y border-line">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 py-16">
          <motion.div {...fadeUp}>
            <p className="text-violet font-bold uppercase tracking-[0.16em] text-xs">Good questions</p>
            <h2 className="font-display text-4xl sm:text-5xl font-semibold mt-3">Before you ask…</h2>
          </motion.div>
          <div className="mt-10 divide-y divide-line">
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
              <details key={question} className="group py-5">
                <summary className="flex cursor-pointer items-center justify-between font-bold text-lg list-none">
                  {question}
                  <span className="text-violet transition group-open:rotate-45 text-2xl leading-none">+</span>
                </summary>
                <p className="text-muted mt-3 leading-relaxed max-w-3xl">{answer}</p>
              </details>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-20 text-center">
        <motion.div {...fadeUp}>
          <h2 className="font-display text-4xl sm:text-6xl font-semibold">
            Ready when your resume is.
          </h2>
          <p className="text-muted text-lg mt-4">
            One upload. A portfolio you would actually be proud to send.
          </p>
          <a href="#upload"
            className="inline-flex items-center gap-2 mt-8 rounded-full bg-violet text-white font-bold px-8 py-4 hover:shadow-lift transition">
            Build my portfolio <ArrowRight size={18} />
          </a>
          <p className="text-muted text-sm mt-4">
            Free, no account, nothing stored on our servers.
          </p>
        </motion.div>
      </section>

      <footer className="border-t border-line">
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
