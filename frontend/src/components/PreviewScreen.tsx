import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  BadgeCheck, Download, ExternalLink, LayoutTemplate, Monitor, RotateCcw, Smartphone,
} from "lucide-react";
import type { Portfolio } from "../types/profile";
import { downloadPortfolio } from "../services/api";
import Logo from "./Logo";

interface Props {
  portfolio: Portfolio;
  onStartOver: () => void;
  onChangeTemplate: () => void;
}

export default function PreviewScreen({ portfolio, onStartOver, onChangeTemplate }: Props) {
  const [device, setDevice] = useState<"desktop" | "mobile">("desktop");
  const { profile } = portfolio;

  const found = useMemo(() => {
    const items: string[] = [];
    if (profile.experience.length) items.push(`${profile.experience.length} experience`);
    if (profile.projects.length) items.push(`${profile.projects.length} projects`);
    if (profile.skills.length) items.push(`${profile.skills.length} skills`);
    if (profile.education.length) items.push(`${profile.education.length} education`);
    if (profile.certifications.length) items.push(`${profile.certifications.length} certifications`);
    if (profile.achievements.length) items.push(`${profile.achievements.length} achievements`);
    return items;
  }, [profile]);

  const openFull = () => {
    const blob = new Blob([portfolio.standalone_html], { type: "text/html" });
    window.open(URL.createObjectURL(blob), "_blank", "noreferrer");
  };

  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-40 bg-cream/90 backdrop-blur border-b border-line">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex flex-wrap items-center gap-3">
          <Logo />
          <span className="hidden md:inline-flex items-center gap-1.5 text-sm font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-full px-3 py-1">
            <BadgeCheck size={15} /> Portfolio ready
          </span>
          <div className="ml-auto flex flex-wrap items-center gap-2">
            <div className="flex bg-white border border-line rounded-full p-1">
              {(
                [
                  ["desktop", Monitor, "Desktop preview"],
                  ["mobile", Smartphone, "Mobile preview"],
                ] as const
              ).map(([value, Icon, label]) => (
                <button
                  key={value}
                  aria-label={label}
                  onClick={() => setDevice(value)}
                  className={`p-2 rounded-full transition ${
                    device === value ? "bg-ink text-white" : "text-muted hover:text-ink"
                  }`}
                >
                  <Icon size={17} />
                </button>
              ))}
            </div>
            <button
              onClick={onChangeTemplate}
              className="inline-flex items-center gap-1.5 rounded-full border border-line bg-white font-semibold px-4 py-2.5 text-sm hover:border-violet hover:text-violet transition"
            >
              <LayoutTemplate size={16} /> Change template
            </button>
            <button
              onClick={onStartOver}
              className="inline-flex items-center gap-1.5 rounded-full border border-line bg-white font-semibold px-4 py-2.5 text-sm hover:border-violet hover:text-violet transition"
            >
              <RotateCcw size={16} /> Start over
            </button>
            <button
              onClick={openFull}
              className="inline-flex items-center gap-1.5 rounded-full border border-line bg-white font-semibold px-4 py-2.5 text-sm hover:border-violet hover:text-violet transition"
            >
              <ExternalLink size={16} /> Open full portfolio
            </button>
            <button
              onClick={() => downloadPortfolio(profile, portfolio.template_id)}
              className="inline-flex items-center gap-1.5 rounded-full bg-ink text-white font-bold px-5 py-2.5 text-sm hover:bg-violet hover:shadow-lift transition"
            >
              <Download size={16} /> Download ZIP
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 py-7">
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="font-display text-3xl sm:text-4xl font-semibold">
            {profile.name ? `${profile.name.split(" ")[0]}, your portfolio is live.` : "Your portfolio is live."}
          </h1>
          <p className="text-muted mt-2">
            Extracted from your resume: {found.length ? found.join(" · ") : "your profile details"}.
            Download the ZIP to publish it anywhere — it works as a standalone website.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="mt-6 mx-auto transition-all duration-500"
          style={{ maxWidth: device === "mobile" ? 400 : 1180 }}
        >
          <div className="rounded-[1.6rem] border border-line bg-white shadow-card overflow-hidden">
            <div className="flex items-center gap-2 px-4 py-3 border-b border-line bg-cream/70">
              <span className="w-3 h-3 rounded-full bg-[#FF5F57]" />
              <span className="w-3 h-3 rounded-full bg-[#FEBC2E]" />
              <span className="w-3 h-3 rounded-full bg-[#28C840]" />
              <span className="ml-3 text-sm text-muted truncate">
                {profile.name ? `${profile.name.toLowerCase().replace(/\s+/g, "")}.portfolio` : "your.portfolio"}
              </span>
            </div>
            <iframe
              title="Generated portfolio preview"
              srcDoc={portfolio.standalone_html}
              className="w-full block bg-cream"
              style={{ height: "72vh", border: 0 }}
            />
          </div>
        </motion.div>
      </main>
    </div>
  );
}
