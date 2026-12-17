import { useCallback, useEffect, useRef, useState } from "react";
import {
  ArrowDown, ArrowUp, Check, Download, ExternalLink, Eye, EyeOff,
  LayoutTemplate, Monitor, Redo2, RotateCcw, Save, Smartphone,
  Tablet, Undo2, X,
} from "lucide-react";
import Logo from "./Logo";
import { downloadPortfolio, fetchTemplates, previewTemplate } from "../services/api";
import { buildShareUrl } from "../services/share";
import ThemeToggle from "./ThemeToggle";
import {
  BODY_FONTS, HEADING_FONTS, PALETTES, AVATAR_STYLES, CHARACTER_AVATARS, SECTION_LABELS,
  defaultCustomization, type Customization,
} from "../types/customization";
import type { Profile, TemplateMeta } from "../types/profile";

interface Props {
  profile: Profile;
  onProfileChange?: (profile: Profile) => void;
  templateId: string;
  onChangeTemplate: () => void;
  onStartOver: () => void;
}

type Device = "desktop" | "tablet" | "mobile";
const DEVICE_WIDTH: Record<Device, string> = {
  desktop: "100%", tablet: "768px", mobile: "390px",
};

const storageKey = (templateId: string) => `portify-customization-${templateId}`;

function loadSaved(templateId: string): Customization {
  try {
    const raw = localStorage.getItem(storageKey(templateId));
    if (raw) {
      const parsed = JSON.parse(raw);
      const base = defaultCustomization();
      return {
        ...base, ...parsed,
        theme: { ...base.theme, ...parsed.theme },
        typography: { ...base.typography, ...parsed.typography },
        layout: { ...base.layout, ...parsed.layout },
        background: { ...base.background, ...parsed.background },
        sections: { ...base.sections, ...parsed.sections },
        hero: { ...base.hero, ...parsed.hero },
        nav: { ...base.nav, ...parsed.nav },
        doodles: { ...base.doodles, ...parsed.doodles },
      };
    }
  } catch { /* corrupted save -> defaults */ }
  return defaultCustomization();
}

/* ---------- small controls ---------- */

function Category({ title, children, defaultOpen = false }: {
  title: string; children: React.ReactNode; defaultOpen?: boolean;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border-b border-stone-200">
      <button type="button" onClick={() => setOpen(!open)}
        className="flex w-full items-center justify-between px-4 py-3 text-left text-[13px] font-bold uppercase tracking-wider text-stone-700 hover:bg-stone-50">
        {title}
        <span className={`text-stone-400 transition-transform ${open ? "rotate-180" : ""}`}>▾</span>
      </button>
      {open && <div className="space-y-3 px-4 pb-4">{children}</div>}
    </div>
  );
}

function ColorRow({ label, value, fallback, onChange }: {
  label: string; value: string | null; fallback: string;
  onChange: (v: string) => void;
}) {
  const shown = value ?? fallback;
  return (
    <label className="flex items-center justify-between gap-3 text-sm text-stone-700">
      <span>{label}</span>
      <span className="flex items-center gap-2">
        <span className="font-mono text-[11px] uppercase text-stone-400">{shown}</span>
        <input type="color" value={shown} onChange={(e) => onChange(e.target.value)}
          className="h-8 w-10 cursor-pointer rounded-md border border-stone-300 bg-white p-0.5"
          aria-label={label} />
      </span>
    </label>
  );
}

function SliderRow({ label, value, min, max, step, format, onChange }: {
  label: string; value: number; min: number; max: number; step: number;
  format?: (v: number) => string; onChange: (v: number) => void;
}) {
  return (
    <label className="block text-sm text-stone-700">
      <span className="mb-1 flex justify-between">
        <span>{label}</span>
        <span className="font-mono text-[11px] text-stone-400">
          {format ? format(value) : value}
        </span>
      </span>
      <input type="range" min={min} max={max} step={step} value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full accent-violet-600" aria-label={label} />
    </label>
  );
}

function SelectRow({ label, value, options, onChange }: {
  label: string; value: string;
  options: { value: string; label: string }[];
  onChange: (v: string) => void;
}) {
  return (
    <label className="flex items-center justify-between gap-3 text-sm text-stone-700">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}
        className="max-w-[170px] rounded-lg border border-stone-300 bg-white px-2 py-1.5 text-sm"
        aria-label={label}>
        {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    </label>
  );
}

function ToggleRow({ label, value, onChange }: {
  label: string; value: boolean; onChange: (v: boolean) => void;
}) {
  return (
    <label className="flex cursor-pointer items-center justify-between text-sm text-stone-700">
      <span>{label}</span>
      <button type="button" role="switch" aria-checked={value} aria-label={label}
        onClick={() => onChange(!value)}
        className={`relative h-6 w-11 rounded-full transition-colors ${value ? "bg-violet-600" : "bg-stone-300"}`}>
        <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-all ${value ? "left-[22px]" : "left-0.5"}`} />
      </button>
    </label>
  );
}

const opts = (...pairs: [string, string][]) =>
  pairs.map(([value, label]) => ({ value, label }));

/* ---------- editor ---------- */

export default function PortfolioEditor({ profile, onProfileChange, templateId, onChangeTemplate, onStartOver }: Props) {
  const [cust, setCust] = useState<Customization>(() => loadSaved(templateId));
  const [html, setHtml] = useState("");
  const [device, setDevice] = useState<Device>("desktop");
  const [template, setTemplate] = useState<TemplateMeta | null>(null);
  const [saved, setSaved] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const undoStack = useRef<Customization[]>([]);
  const redoStack = useRef<Customization[]>([]);
  const [, setHistoryTick] = useState(0);
  const lastEdit = useRef<{ key: string; at: number }>({ key: "", at: 0 });
  const requestSeq = useRef(0);

  useEffect(() => {
    fetchTemplates()
      .then((all) => setTemplate(all.find((t) => t.id === templateId) ?? null))
      .catch(() => undefined);
  }, [templateId]);

  // Real-time preview: every change re-renders the actual final portfolio
  // through the backend (debounced), so preview == download.
  useEffect(() => {
    const seq = ++requestSeq.current;
    const timer = setTimeout(() => {
      previewTemplate(profile, templateId, cust)
        .then((rendered) => { if (requestSeq.current === seq) setHtml(rendered); })
        .catch((err) => setError(err instanceof Error ? err.message : "Preview failed."));
    }, 280);
    return () => clearTimeout(timer);
  }, [cust, profile, templateId]);

  const update = useCallback((key: string, next: Customization) => {
    const now = Date.now();
    if (!(lastEdit.current.key === key && now - lastEdit.current.at < 700)) {
      undoStack.current = [...undoStack.current.slice(-59), cust];
      redoStack.current = [];
      setHistoryTick((t) => t + 1);
    }
    lastEdit.current = { key, at: now };
    setSaved(false);
    setCust(next);
  }, [cust]);

  const patch = <K extends keyof Customization>(key: string, section: K,
    values: Partial<Customization[K]>) =>
    update(key, { ...cust, [section]: { ...cust[section], ...values } });

  const undo = () => {
    const prev = undoStack.current.pop();
    if (!prev) return;
    redoStack.current.push(cust);
    setCust(prev);
    setHistoryTick((t) => t + 1);
  };
  const redo = () => {
    const next = redoStack.current.pop();
    if (!next) return;
    undoStack.current.push(cust);
    setCust(next);
    setHistoryTick((t) => t + 1);
  };

  const save = () => {
    localStorage.setItem(storageKey(templateId), JSON.stringify(cust));
    setSaved(true);
  };
  const reset = () => {
    undoStack.current.push(cust);
    redoStack.current = [];
    setCust(defaultCustomization());
    localStorage.removeItem(storageKey(templateId));
    setSaved(false);
    setHistoryTick((t) => t + 1);
  };

  const [shared, setShared] = useState(false);
  const copyShareLink = async () => {
    const url = buildShareUrl({ profile, templateId, customization: cust });
    try {
      await navigator.clipboard.writeText(url);
      setShared(true);
      setTimeout(() => setShared(false), 2500);
    } catch {
      window.prompt("Copy your share link:", url);
    }
  };
  const downloadHtml = async () => {
    try {
      const html = await previewTemplate(profile, templateId, cust);
      const blob = new Blob([html], { type: "text/html" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "portfolio.html";
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Download failed.");
    }
  };
  const download = async () => {
    setDownloading(true);
    setError("");
    try {
      await downloadPortfolio(profile, templateId, cust);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Download failed.");
    } finally {
      setDownloading(false);
    }
  };

  const openFull = () => {
    const url = URL.createObjectURL(new Blob([html], { type: "text/html" }));
    window.open(url, "_blank");
  };

  const palette = template?.palette ?? ["#faf7f2", "#6c4cf1", "#ff7a59"];
  const themeFallback: Record<string, string> = {
    primary: palette[1] ?? "#6c4cf1", secondary: "#1e293b",
    accent: palette[2] ?? "#ff7a59", background: palette[0] ?? "#ffffff",
    text: "#1f2937", heading: "#111827", card: "#ffffff",
    border: "#e5e7eb", button: palette[1] ?? "#6c4cf1",
  };

  const presentSections: string[] = [];
  if (profile.summary) presentSections.push("about");
  if (profile.experience.length) presentSections.push("experience");
  if (profile.projects.length) presentSections.push("projects");
  if (profile.skills.length) presentSections.push("skills");
  if (profile.education.length) presentSections.push("education");
  if (profile.achievements.length) presentSections.push("highlights");
  if (profile.certifications.length) presentSections.push("certifications");
  for (const extra of profile.extra_sections ?? []) {
    if (extra.items.length) presentSections.push(extra.key);
  }
  presentSections.push("contact");
  const orderedSections = [
    ...cust.sections.order.filter((k) => presentSections.includes(k)),
    ...presentSections.filter((k) => !cust.sections.order.includes(k)),
  ];

  const moveSection = (key: string, dir: -1 | 1) => {
    const order = [...orderedSections];
    const i = order.indexOf(key);
    const j = i + dir;
    if (j < 0 || j >= order.length) return;
    [order[i], order[j]] = [order[j], order[i]];
    patch(`order-${key}`, "sections", { order });
  };
  const toggleSection = (key: string) => {
    const hidden = cust.sections.hidden.includes(key)
      ? cust.sections.hidden.filter((k) => k !== key)
      : [...cust.sections.hidden, key];
    patch(`hide-${key}`, "sections", { hidden });
  };

  const themeRows: [keyof Customization["theme"], string][] = [
    ["primary", "Primary"], ["secondary", "Secondary"], ["accent", "Accent"],
    ["background", "Background"], ["text", "Text"], ["heading", "Heading"],
    ["card", "Card background"], ["border", "Border"], ["button", "Button"],
  ];

  const iconBtn = "grid h-9 w-9 place-items-center rounded-lg border border-stone-300 bg-white text-stone-600 transition hover:border-violet-400 hover:text-violet-700 disabled:opacity-35 disabled:hover:border-stone-300 disabled:hover:text-stone-600";

  return (
    <div className="flex h-screen flex-col bg-stone-100">
      {/* Top bar */}
      <header className="z-20 flex flex-wrap items-center gap-2 border-b border-stone-200 bg-white px-3 py-2 sm:px-4">
        <Logo />
        <div className="min-w-0">
          <p className="truncate text-sm font-bold text-stone-900">
            {template?.name ?? "Portfolio"} editor
          </p>
          <p className="truncate text-xs text-stone-500">
            {profile.name} · {profile.projects.length} projects · {profile.skills.length} skills
          </p>
        </div>
        <div className="mx-auto flex items-center gap-1 rounded-xl border border-stone-200 bg-stone-50 p-1">
          {([["desktop", Monitor], ["tablet", Tablet], ["mobile", Smartphone]] as const).map(
            ([d, Icon]) => (
              <button key={d} type="button" aria-label={`${d} preview`}
                onClick={() => setDevice(d)}
                className={`grid h-8 w-9 place-items-center rounded-lg ${device === d ? "bg-white text-violet-700 shadow-sm" : "text-stone-500"}`}>
                <Icon size={17} />
              </button>
            ))}
        </div>
        <button type="button" className={iconBtn} onClick={undo}
          disabled={undoStack.current.length === 0} aria-label="Undo"><Undo2 size={16} /></button>
        <button type="button" className={iconBtn} onClick={redo}
          disabled={redoStack.current.length === 0} aria-label="Redo"><Redo2 size={16} /></button>
        <button type="button" onClick={reset}
          className="flex h-9 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 text-sm font-semibold text-stone-600 hover:border-red-300 hover:text-red-600">
          <RotateCcw size={15} /> Reset
        </button>
        <button type="button" onClick={save}
          className="flex h-9 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 text-sm font-semibold text-stone-700 hover:border-violet-400">
          {saved ? <Check size={15} className="text-emerald-600" /> : <Save size={15} />}
          {saved ? "Saved" : "Save"}
        </button>
        <button type="button" onClick={onChangeTemplate}
          className="flex h-9 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 text-sm font-semibold text-stone-700 hover:border-violet-400">
          <LayoutTemplate size={15} /> Templates
        </button>
        <button type="button" onClick={openFull} className={iconBtn} aria-label="Open full page">
          <ExternalLink size={16} />
        </button>
        <ThemeToggle />
        <button type="button" onClick={copyShareLink}
          className="flex h-9 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 text-sm font-semibold text-stone-700 hover:border-violet-400">
          {shared ? <Check size={15} className="text-emerald-600" /> : <ExternalLink size={15} />}
          {shared ? "Link copied" : "Share link"}
        </button>
        <button type="button" onClick={downloadHtml}
          className="flex h-9 items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 text-sm font-semibold text-stone-700 hover:border-violet-400">
          <Download size={15} /> HTML
        </button>
        <button type="button" onClick={download} disabled={downloading}
          className="flex h-9 items-center gap-1.5 rounded-lg bg-violet-600 px-4 text-sm font-bold text-white shadow-sm transition hover:bg-violet-700 disabled:opacity-50">
          <Download size={15} /> {downloading ? "Preparing…" : "Download"}
        </button>
        <button type="button" onClick={onStartOver} className={iconBtn} aria-label="Start over">
          <X size={16} />
        </button>
      </header>

      {error && (
        <p className="bg-red-50 px-4 py-2 text-sm font-medium text-red-700">{error}</p>
      )}

      <div className="flex min-h-0 flex-1">
        {/* Left customization sidebar */}
        <aside className={`${sidebarOpen ? "flex" : "hidden"} w-[300px] shrink-0 flex-col overflow-y-auto border-r border-stone-200 bg-white max-md:absolute max-md:z-30 max-md:h-full max-md:shadow-2xl`}>
          <Category title="Content" defaultOpen>
            <div className="space-y-3">
              <div>
                <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-stone-500">Name</label>
                <input className="w-full rounded-lg border border-stone-300 px-3 py-2 text-sm focus:border-violet-500 focus:outline-none"
                  value={profile.name}
                  onChange={(e) => onProfileChange?.({ ...profile, name: e.target.value })} />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-stone-500">Headline</label>
                <input className="w-full rounded-lg border border-stone-300 px-3 py-2 text-sm focus:border-violet-500 focus:outline-none"
                  value={profile.headline}
                  placeholder="e.g. Full-Stack Developer"
                  onChange={(e) => onProfileChange?.({ ...profile, headline: e.target.value })} />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-stone-500">About</label>
                <textarea rows={4}
                  className="w-full rounded-lg border border-stone-300 px-3 py-2 text-sm focus:border-violet-500 focus:outline-none"
                  value={profile.summary}
                  placeholder="A short summary about you"
                  onChange={(e) => onProfileChange?.({ ...profile, summary: e.target.value })} />
              </div>
              <div className="border-t border-stone-200 pt-3">
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Skills ({profile.skills.length})
                </label>
                <div className="flex flex-wrap gap-1.5">
                  {profile.skills.map((skill) => (
                    <span key={skill} className="inline-flex items-center gap-1 rounded-full bg-violet-50 px-2.5 py-1 text-xs font-semibold text-violet-700">
                      {skill}
                      <button type="button" aria-label={`Remove ${skill}`}
                        className="text-violet-400 hover:text-red-600"
                        onClick={() => onProfileChange?.({
                          ...profile,
                          skills: profile.skills.filter((x) => x !== skill),
                          skill_groups: profile.skill_groups.map((g) => ({
                            ...g, skills: g.skills.filter((x) => x !== skill) })),
                        })}>×</button>
                    </span>
                  ))}
                </div>
                <div className="mt-2 flex gap-2">
                  <input id="new-skill" placeholder="Add a skill, e.g. Docker"
                    className="min-w-0 flex-1 rounded-lg border border-stone-300 px-3 py-2 text-sm focus:border-violet-500 focus:outline-none"
                    onKeyDown={(e) => {
                      if (e.key !== "Enter") return;
                      const value = (e.target as HTMLInputElement).value.trim();
                      if (!value || profile.skills.includes(value)) return;
                      (e.target as HTMLInputElement).value = "";
                      const groups = profile.skill_groups.length
                        ? profile.skill_groups.map((g, i) => i === 0
                            ? { ...g, skills: [...g.skills, value] } : g)
                        : [{ category: "Skills", skills: [value] }];
                      onProfileChange?.({ ...profile,
                        skills: [...profile.skills, value], skill_groups: groups });
                    }} />
                </div>
                <p className="mt-1 text-xs text-stone-500">Press Enter to add. × removes.</p>
              </div>

              <div className="border-t border-stone-200 pt-3">
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Projects ({profile.projects.length})
                </label>
                <div className="space-y-2">
                  {profile.projects.map((project, i) => (
                    <div key={i} className="flex items-center gap-2">
                      <input value={project.name} aria-label="Project name"
                        className="min-w-0 flex-1 rounded-lg border border-stone-300 px-3 py-2 text-sm focus:border-violet-500 focus:outline-none"
                        onChange={(e) => onProfileChange?.({ ...profile,
                          projects: profile.projects.map((x, j) => j === i
                            ? { ...x, name: e.target.value } : x) })} />
                      <button type="button" aria-label={`Remove ${project.name}`}
                        className="shrink-0 rounded-lg border border-stone-300 px-2.5 py-2 text-sm text-stone-500 hover:border-red-300 hover:text-red-600"
                        onClick={() => onProfileChange?.({ ...profile,
                          projects: profile.projects.filter((_, j) => j !== i) })}>
                        Remove
                      </button>
                    </div>
                  ))}
                  <button type="button"
                    className="w-full rounded-lg border border-dashed border-violet-300 px-3 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50"
                    onClick={() => onProfileChange?.({ ...profile,
                      projects: [...profile.projects, {
                        name: "New Project", description: "", bullets: [],
                        technologies: [], link: "", github_url: "",
                        live_url: "", additional_links: [], period: "",
                      }] })}>
                    + Add project
                  </button>
                </div>
              </div>

              <div className="border-t border-stone-200 pt-3">
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Experience ({profile.experience.length})
                </label>
                <div className="space-y-2">
                  {profile.experience.map((job, i) => (
                    <div key={i} className="flex items-center gap-2">
                      <span className="min-w-0 flex-1 truncate rounded-lg bg-stone-50 px-3 py-2 text-sm">
                        {job.role}{job.company ? ` · ${job.company}` : ""}
                      </span>
                      <button type="button" aria-label={`Remove ${job.role}`}
                        className="shrink-0 rounded-lg border border-stone-300 px-2.5 py-2 text-sm text-stone-500 hover:border-red-300 hover:text-red-600"
                        onClick={() => onProfileChange?.({ ...profile,
                          experience: profile.experience.filter((_, j) => j !== i) })}>
                        Remove
                      </button>
                    </div>
                  ))}
                  <button type="button"
                    className="w-full rounded-lg border border-dashed border-violet-300 px-3 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50"
                    onClick={() => onProfileChange?.({ ...profile,
                      experience: [...profile.experience, {
                        role: "New Role", company: "", period: "",
                        location: "", employment_type: "",
                        certificate_url: "", description: [],
                      }] })}>
                    + Add experience
                  </button>
                </div>
              </div>

              <div className="border-t border-stone-200 pt-3">
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Certifications ({profile.certifications.length})
                </label>
                <div className="space-y-2">
                  {profile.certifications.map((cert, i) => (
                    <div key={i} className="flex items-center gap-2">
                      <span className="min-w-0 flex-1 truncate rounded-lg bg-stone-50 px-3 py-2 text-sm">
                        {cert.name}
                      </span>
                      <button type="button" aria-label={`Remove ${cert.name}`}
                        className="shrink-0 rounded-lg border border-stone-300 px-2.5 py-2 text-sm text-stone-500 hover:border-red-300 hover:text-red-600"
                        onClick={() => onProfileChange?.({ ...profile,
                          certifications: profile.certifications.filter((_, j) => j !== i) })}>
                        Remove
                      </button>
                    </div>
                  ))}
                  <button type="button"
                    className="w-full rounded-lg border border-dashed border-violet-300 px-3 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50"
                    onClick={() => onProfileChange?.({ ...profile,
                      certifications: [...profile.certifications, {
                        name: "New Certification", issuer: "", date: "",
                        credential_id: "", url: "",
                      }] })}>
                    + Add certification
                  </button>
                </div>
              </div>
              <p className="text-xs text-stone-500">
                Edits update the preview instantly. Links can be corrected
                on the extraction preview screen.
              </p>
            </div>
          </Category>
          <Category title="Theme & Colors">
            <div className="grid grid-cols-2 gap-2">
              {PALETTES.map((p) => (
                <button key={p.name} type="button"
                  onClick={() => patch("palette", "theme", { ...p.theme })}
                  className="rounded-xl border border-stone-200 p-2 text-left transition hover:border-violet-400">
                  <span className="mb-1.5 flex gap-1">
                    {[p.theme.background, p.theme.primary, p.theme.accent, p.theme.card].map((c, i) => (
                      <span key={i} className="h-4 w-4 rounded-full border border-black/10"
                        style={{ background: c ?? "#fff" }} />
                    ))}
                  </span>
                  <span className="text-[11px] font-semibold text-stone-700">{p.name}</span>
                </button>
              ))}
            </div>
            {themeRows.map(([key, label]) => (
              <ColorRow key={key} label={label} value={cust.theme[key]}
                fallback={themeFallback[key]}
                onChange={(v) => patch(`theme-${key}`, "theme", { [key]: v })} />
            ))}
          </Category>

          <Category title="Typography">
            <SelectRow label="Heading font"
              value={cust.typography.heading_font ?? ""}
              options={[{ value: "", label: "Template default" },
                ...HEADING_FONTS.map((f) => ({ value: f, label: f }))]}
              onChange={(v) => patch("hfont", "typography", { heading_font: v || null })} />
            <SelectRow label="Body font"
              value={cust.typography.body_font ?? ""}
              options={[{ value: "", label: "Template default" },
                ...BODY_FONTS.map((f) => ({ value: f, label: f }))]}
              onChange={(v) => patch("bfont", "typography", { body_font: v || null })} />
            <SliderRow label="Font size" value={cust.typography.font_scale}
              min={0.85} max={1.25} step={0.01} format={(v) => `${Math.round(v * 100)}%`}
              onChange={(v) => patch("fscale", "typography", { font_scale: v })} />
            <SliderRow label="Heading weight" value={cust.typography.heading_weight}
              min={400} max={900} step={100}
              onChange={(v) => patch("hweight", "typography", { heading_weight: v })} />
            <SliderRow label="Line height" value={cust.typography.line_height}
              min={1.3} max={2.1} step={0.05} format={(v) => v.toFixed(2)}
              onChange={(v) => patch("lheight", "typography", { line_height: v })} />
            <SliderRow label="Letter spacing" value={cust.typography.letter_spacing}
              min={-0.03} max={0.08} step={0.005} format={(v) => `${v.toFixed(3)}em`}
              onChange={(v) => patch("lspacing", "typography", { letter_spacing: v })} />
          </Category>

          <Category title="Layout">
            <SliderRow label="Section spacing" value={cust.layout.section_spacing}
              min={1.2} max={5} step={0.2} format={(v) => `${v.toFixed(1)}rem`}
              onChange={(v) => patch("spacing", "layout", { section_spacing: v })} />
            <SliderRow label="Container width" value={cust.layout.container_width}
              min={760} max={1320} step={20} format={(v) => `${v}px`}
              onChange={(v) => patch("width", "layout", { container_width: v })} />
            <SelectRow label="Card style" value={cust.layout.card_style}
              options={opts(["elevated", "Elevated"], ["flat", "Flat"],
                ["outline", "Outline"], ["glass", "Glass"])}
              onChange={(v) => patch("cardstyle", "layout", { card_style: v })} />
            <SliderRow label="Border radius" value={cust.layout.radius ?? 20}
              min={0} max={40} step={2} format={(v) => `${v}px`}
              onChange={(v) => patch("radius", "layout", { radius: v })} />
            <SliderRow label="Shadow intensity" value={cust.layout.shadow}
              min={0} max={1} step={0.05} format={(v) => `${Math.round(v * 100)}%`}
              onChange={(v) => patch("shadow", "layout", { shadow: v })} />
            <SelectRow label="Button style" value={cust.layout.button_style}
              options={opts(["pill", "Pill"], ["rounded", "Rounded"], ["square", "Square"])}
              onChange={(v) => patch("btnstyle", "layout", { button_style: v })} />
            <SelectRow label="Project columns" value={String(cust.layout.grid_columns)}
              options={opts(["2", "2 columns"], ["3", "3 columns"], ["4", "4 columns"])}
              onChange={(v) => patch("cols", "layout", { grid_columns: Number(v) })} />
            <SelectRow label="Section alignment" value={cust.layout.alignment}
              options={opts(["left", "Left"], ["center", "Center"])}
              onChange={(v) => patch("align", "layout", { alignment: v })} />
          </Category>

          <Category title="Background & Effects">
            <SelectRow label="Background" value={cust.background.type}
              options={opts(["solid", "Solid"], ["gradient", "Subtle gradient"],
                ["dots", "Dot pattern"], ["grid", "Grid pattern"],
                ["diagonal", "Diagonal lines"])}
              onChange={(v) => patch("bgtype", "background", { type: v })} />
            <ToggleRow label="Decorative shapes" value={cust.background.shapes}
              onChange={(v) => patch("shapes", "background", { shapes: v })} />
            <ToggleRow label="Hover effects" value={cust.background.hover}
              onChange={(v) => patch("hover", "background", { hover: v })} />
            <SelectRow label="Animation" value={cust.background.animation}
              options={opts(["none", "None"], ["subtle", "Subtle"], ["full", "Full"])}
              onChange={(v) => patch("anim", "background", { animation: v })} />
          </Category>

          <Category title="Sections">
            <div className="space-y-2">
              <div className="flex items-center gap-2 rounded-lg bg-stone-50 px-2 py-1.5">
                <span className="flex-1 text-sm font-medium text-stone-700">Hero</span>
                <button type="button" aria-label="Toggle hero"
                  onClick={() => toggleSection("hero")}
                  className="text-stone-500 hover:text-violet-700">
                  {cust.sections.hidden.includes("hero") ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {orderedSections.map((key, i) => {
                const isHidden = cust.sections.hidden.includes(key);
                return (
                  <div key={key} className={`rounded-lg px-2 py-1.5 ${isHidden ? "bg-stone-50 opacity-55" : "bg-stone-50"}`}>
                    <div className="flex items-center gap-1.5">
                      <span className="flex-1 truncate text-sm font-medium text-stone-700">
                        {SECTION_LABELS[key]
                          ?? profile.extra_sections?.find((e) => e.key === key)?.title
                          ?? key}
                      </span>
                      <button type="button" aria-label={`Move ${key} up`}
                        disabled={i === 0} onClick={() => moveSection(key, -1)}
                        className="text-stone-400 hover:text-violet-700 disabled:opacity-30">
                        <ArrowUp size={15} /></button>
                      <button type="button" aria-label={`Move ${key} down`}
                        disabled={i === orderedSections.length - 1}
                        onClick={() => moveSection(key, 1)}
                        className="text-stone-400 hover:text-violet-700 disabled:opacity-30">
                        <ArrowDown size={15} /></button>
                      <button type="button" aria-label={`Toggle ${key}`}
                        onClick={() => toggleSection(key)}
                        className="text-stone-500 hover:text-violet-700">
                        {isHidden ? <EyeOff size={16} /> : <Eye size={16} />}
                      </button>
                    </div>
                    <input type="text"
                      value={cust.sections.titles[key] ?? ""}
                      placeholder={`Title: ${SECTION_LABELS[key] ?? key}`}
                      onChange={(e) => patch(`title-${key}`, "sections", {
                        titles: { ...cust.sections.titles, [key]: e.target.value },
                      })}
                      className="mt-1.5 w-full rounded-md border border-stone-200 bg-white px-2 py-1 text-xs"
                      aria-label={`${key} title`} />
                  </div>
                );
              })}
              {profile.achievements.length > 0 && (
                <ToggleRow label="Show achievements"
                  value={!cust.sections.hidden.includes("achievements")}
                  onChange={() => toggleSection("achievements")} />
              )}
            </div>
          </Category>

          <Category title="Hero">
            <SelectRow label="Hero layout" value={cust.hero.layout}
              options={opts(["split", "Split"], ["centered", "Centered"], ["minimal", "Minimal"])}
              onChange={(v) => patch("herolayout", "hero", { layout: v })} />
            <SelectRow label="Text alignment" value={cust.hero.alignment}
              options={opts(["left", "Left"], ["center", "Center"])}
              onChange={(v) => patch("heroalign", "hero", { alignment: v })} />
            <SliderRow label="Heading size" value={cust.hero.heading_scale}
              min={0.75} max={1.45} step={0.05} format={(v) => `${Math.round(v * 100)}%`}
              onChange={(v) => patch("heroscale", "hero", { heading_scale: v })} />
            <ToggleRow label="Profile avatar" value={cust.hero.show_monogram}
              onChange={(v) => patch("monogram", "hero", { show_monogram: v })} />
            {cust.hero.show_monogram && (
              <div>
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Character avatar
                </p>
                <div className="grid grid-cols-4 gap-2">
                  {CHARACTER_AVATARS.map((c) => (
                    <button key={c.id} type="button" title={c.name}
                      onClick={() => patch("avatar", "hero", { avatar_style: c.id })}
                      className={`flex flex-col items-center gap-1 rounded-xl border p-2 transition ${
                        (cust.hero.avatar_style ?? "char-1") === c.id
                          ? "border-violet-500 bg-violet-50 ring-2 ring-violet-200"
                          : "border-stone-200 hover:border-violet-300"}`}>
                      <svg viewBox="0 0 100 100" className="h-11 w-11 rounded-[28%]" aria-hidden="true">
                        <rect width="100" height="100" fill={c.bg} />
                        <path d="M22 100 a28 24 0 0 1 56 0 Z" fill={c.shirt} />
                        <rect x="45" y="66" width="10" height="12" rx="4" fill={c.skin} />
                        <circle cx="50" cy="52" r="18" fill={c.skin} />
                        <path d="M32 50 a18 18 0 0 1 36 0 Z" fill={c.hair} />
                        <circle cx="43" cy="53" r="2" fill="#26221f" />
                        <circle cx="57" cy="53" r="2" fill="#26221f" />
                        <path d="M44 61 q6 5 12 0" fill="none" stroke="#26221f" strokeWidth="2.4" strokeLinecap="round" />
                      </svg>
                      <span className="text-[10px] font-semibold text-stone-600">{c.name}</span>
                    </button>
                  ))}
                </div>
                <p className="mb-2 mt-4 text-xs font-semibold uppercase tracking-wide text-stone-500">
                  Initials style
                </p>
                <div className="grid grid-cols-4 gap-2">
                  {AVATAR_STYLES.map((style) => (
                    <button key={style.id} type="button" title={style.name}
                      onClick={() => patch("avatar", "hero", { avatar_style: style.id })}
                      className={`flex flex-col items-center gap-1 rounded-xl border p-2 transition ${
                        (cust.hero.avatar_style ?? "char-1") === style.id
                          ? "border-violet-500 bg-violet-50 ring-2 ring-violet-200"
                          : "border-stone-200 hover:border-violet-300"}`}>
                      <span className="grid h-10 w-10 place-items-center text-sm font-extrabold"
                        style={{ background: style.background, color: style.color,
                                 borderRadius: style.radius,
                                 border: style.id === "ring" || style.id === "minimal"
                                   ? "2px solid #7c3aed" : undefined }}>
                        {(profile.name || "?").split(" ").map((w) => w[0]).slice(0, 2).join("")}
                      </span>
                      <span className="text-[10px] font-semibold text-stone-600">{style.name}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}
            <ToggleRow label="CTA buttons" value={cust.hero.show_cta}
              onChange={(v) => patch("cta", "hero", { show_cta: v })} />
            <ToggleRow label="Social links" value={cust.hero.show_socials}
              onChange={(v) => patch("socials", "hero", { show_socials: v })} />
          </Category>

          <Category title="Navigation">
            <SelectRow label="Position" value={cust.nav.position}
              options={opts(["top", "Top bar"], ["sidebar", "Sidebar"], ["hidden", "Hidden"])}
              onChange={(v) => patch("navpos", "nav", { position: v })} />
            <SelectRow label="Style" value={cust.nav.style}
              options={opts(["default", "Default"], ["minimal", "Minimal"], ["pill", "Pill links"])}
              onChange={(v) => patch("navstyle", "nav", { style: v })} />
            <ToggleRow label="Sticky navigation" value={cust.nav.sticky}
              onChange={(v) => patch("navsticky", "nav", { sticky: v })} />
            <ToggleRow label="Show name in nav" value={cust.nav.show_name}
              onChange={(v) => patch("navname", "nav", { show_name: v })} />
            <ColorRow label="Nav background" value={cust.nav.background}
              fallback="#ffffff"
              onChange={(v) => patch("navbg", "nav", { background: v })} />
          </Category>

          <Category title="Doodles">
            <ToggleRow label="Hand-drawn doodles" value={cust.doodles.enabled}
              onChange={(v) => patch("doodles", "doodles", { enabled: v })} />
            <SelectRow label="Doodle style" value={cust.doodles.style}
              options={opts(["minimal", "Minimal"], ["subtle", "Subtle"], ["playful", "Playful"])}
              onChange={(v) => patch("doodlestyle", "doodles", { style: v })} />
            <p className="text-xs leading-relaxed text-stone-500">
              Arrows, stars and hand-drawn underlines in your accent colour —
              kept subtle so the portfolio stays professional.
            </p>
          </Category>
        </aside>

        {/* Live preview */}
        <main className="relative min-w-0 flex-1 overflow-auto bg-[radial-gradient(#d6d3d1_1px,transparent_1px)] [background-size:18px_18px] p-3 sm:p-5">
          <button type="button" onClick={() => setSidebarOpen(!sidebarOpen)}
            className="absolute left-3 top-3 z-10 rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-xs font-bold text-stone-600 shadow-sm md:hidden">
            {sidebarOpen ? "Hide panel" : "Customize"}
          </button>
          <div className="mx-auto h-full transition-[width] duration-300"
            style={{ width: DEVICE_WIDTH[device], maxWidth: "100%" }}>
            <iframe title="Live portfolio preview" srcDoc={html}
              className="h-full min-h-[70vh] w-full rounded-2xl border border-stone-300 bg-white shadow-xl" />
          </div>
        </main>
      </div>
    </div>
  );
}
