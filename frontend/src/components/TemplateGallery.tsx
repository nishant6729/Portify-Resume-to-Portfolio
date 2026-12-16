import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertCircle, ArrowRight, Check, Eye, Loader2, RotateCcw, Search,
} from "lucide-react";
import type { Profile, TemplateMeta } from "../types/profile";
import { fetchTemplates, previewTemplate } from "../services/api";
import Logo from "./Logo";
import { DoodleSparkles, Squiggle } from "./Doodles";
import TemplatePreviewModal from "./TemplatePreviewModal";

const CATEGORIES = ["All", "Minimal", "Professional", "Creative", "Developer", "Dark"];

interface Props {
  profile: Profile;
  initialSelected: string;
  onUseTemplate: (templateId: string) => void;
  onStartOver: () => void;
}

/**
 * Template gallery. Thumbnails and full previews are live renders of the
 * user's own extracted profile (fetched once per template and cached), so
 * switching designs never requires re-uploading the resume.
 */
export default function TemplateGallery({
  profile, initialSelected, onUseTemplate, onStartOver,
}: Props) {
  const [templates, setTemplates] = useState<TemplateMeta[]>([]);
  const [previews, setPreviews] = useState<Record<string, string>>({});
  const [selected, setSelected] = useState(initialSelected);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [previewingId, setPreviewingId] = useState<string | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const list = await fetchTemplates();
        if (cancelled) return;
        setTemplates(list);
        // Render every template with the user's data for live thumbnails.
        await Promise.allSettled(
          list.map(async (template) => {
            const html = await previewTemplate(profile, template.id);
            if (!cancelled) {
              setPreviews((prev) => ({ ...prev, [template.id]: html }));
            }
          }),
        );
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Could not load templates.");
        }
      }
    })();
    return () => { cancelled = true; };
  }, [profile]);

  const visible = useMemo(
    () =>
      templates.filter((template) => {
        const matchesCategory =
          category === "All" || template.categories.includes(category);
        const query = search.trim().toLowerCase();
        const matchesSearch =
          !query ||
          template.name.toLowerCase().includes(query) ||
          template.description.toLowerCase().includes(query) ||
          template.categories.some((c) => c.toLowerCase().includes(query));
        return matchesCategory && matchesSearch;
      }),
    [templates, category, search],
  );

  const selectedTemplate = templates.find((t) => t.id === selected);
  const previewing = templates.find((t) => t.id === previewingId);
  const stepPreview = (delta: number) => {
    if (!previewing) return;
    const index = templates.findIndex((t) => t.id === previewing.id);
    const next = templates[(index + delta + templates.length) % templates.length];
    setPreviewingId(next.id);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-40 bg-cream/90 backdrop-blur border-b border-line">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex items-center gap-3">
          <Logo />
          {profile.name && (
            <span className="hidden md:inline-flex text-sm font-semibold text-muted bg-white border border-line rounded-full px-3 py-1">
              Resume read ✓ {profile.name}
            </span>
          )}
          <button
            onClick={onStartOver}
            className="ml-auto inline-flex items-center gap-1.5 rounded-full border border-line bg-white font-semibold px-4 py-2.5 text-sm hover:border-violet hover:text-violet transition"
          >
            <RotateCcw size={16} /> Start over
          </button>
        </div>
      </header>

      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 py-10 pb-32">
        <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="relative inline-block font-display text-4xl sm:text-5xl font-semibold">
            Choose Your Portfolio{" "}
            <span className="relative inline-block">
              Style
              <Squiggle className="absolute -bottom-1.5 left-0 w-full text-coral" />
            </span>
            <DoodleSparkles className="absolute -top-4 -right-14 w-12 text-violet/60 hidden sm:block" />
          </h1>
          <p className="text-muted text-lg mt-3 max-w-2xl">
            Explore different designs and find the one that best represents your
            professional identity. Every preview below uses your own resume data.
          </p>
        </motion.div>

        <div className="mt-8 flex flex-col lg:flex-row lg:items-center gap-4">
          <label className="relative flex-1 max-w-md">
            <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-muted" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search templates…"
              className="w-full rounded-full border border-line bg-white pl-11 pr-4 py-3 font-medium outline-none focus:border-violet focus:ring-2 focus:ring-violet/20 transition"
            />
          </label>
          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((name) => (
              <button
                key={name}
                onClick={() => setCategory(name)}
                className={`rounded-full px-4 py-2.5 text-sm font-bold border transition ${
                  category === name
                    ? "bg-ink text-white border-ink"
                    : "bg-white border-line text-muted hover:border-violet hover:text-violet"
                }`}
              >
                {name}
              </button>
            ))}
          </div>
          {templates.length > 0 && (
            <p className="text-muted text-sm lg:ml-auto">
              {visible.length} of {templates.length} templates
            </p>
          )}
        </div>

        {error && (
          <p className="mt-6 flex items-start gap-2 rounded-2xl bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm">
            <AlertCircle size={18} className="shrink-0 mt-0.5" /> {error}
          </p>
        )}

        {templates.length === 0 && !error && (
          <div className="grid place-items-center py-24 text-muted">
            <span className="inline-flex items-center gap-2 font-semibold">
              <Loader2 size={20} className="animate-spin" /> Loading templates…
            </span>
          </div>
        )}

        {templates.length > 0 && visible.length === 0 && (
          <div className="text-center py-20">
            <p className="font-display text-2xl font-semibold">No templates match that search.</p>
            <button
              onClick={() => { setSearch(""); setCategory("All"); }}
              className="mt-4 rounded-full bg-ink text-white font-bold px-5 py-2.5 text-sm hover:bg-violet transition"
            >
              Clear filters
            </button>
          </div>
        )}

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5 mt-8">
          {visible.map((template, index) => {
            const isSelected = template.id === selected;
            const html = previews[template.id];
            return (
              <motion.article
                key={template.id}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(index * 0.03, 0.3) }}
                className={`bg-white rounded-3xl border-2 overflow-hidden shadow-card flex flex-col transition ${
                  isSelected ? "border-violet ring-4 ring-violet/15" : "border-line hover:border-violet/50"
                }`}
              >
                <button
                  onClick={() => setPreviewingId(template.id)}
                  aria-label={`Preview ${template.name}`}
                  className="relative block aspect-[4/3] overflow-hidden text-left group"
                  style={{ background: template.palette[0] }}
                >
                  {html ? (
                    <iframe
                      title={`${template.name} thumbnail`}
                      srcDoc={html}
                      tabIndex={-1}
                      loading="lazy"
                      className="absolute top-0 left-0 pointer-events-none origin-top-left"
                      style={{
                        width: 1200, height: 900, border: 0,
                        transform: "scale(0.32)",
                      }}
                    />
                  ) : (
                    <span className="absolute inset-0 grid place-items-center">
                      <span className="flex gap-2">
                        {template.palette.map((colour, i) => (
                          <span key={`${colour}-${i}`} className="w-8 h-8 rounded-full border border-black/10"
                            style={{ background: colour }} />
                        ))}
                      </span>
                    </span>
                  )}
                  <span className="absolute inset-0 bg-ink/0 group-hover:bg-ink/25 transition grid place-items-center">
                    <span className="opacity-0 group-hover:opacity-100 transition inline-flex items-center gap-1.5 bg-white text-ink font-bold text-sm rounded-full px-4 py-2 shadow-card">
                      <Eye size={16} /> Live preview
                    </span>
                  </span>
                  {isSelected && (
                    <span className="absolute top-3 right-3 inline-flex items-center gap-1 bg-violet text-white text-xs font-bold rounded-full px-2.5 py-1 shadow-lift">
                      <Check size={13} /> Selected
                    </span>
                  )}
                </button>

                <div className="p-5 flex flex-col flex-1">
                  <h2 className="font-bold text-lg leading-tight">{template.name}</h2>
                  <p className="text-muted text-sm mt-1.5 leading-relaxed flex-1">
                    {template.description}
                  </p>
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {template.categories.map((name) => (
                      <span key={name}
                        className="text-[11px] font-bold uppercase tracking-wide bg-cream border border-line text-muted rounded-full px-2.5 py-1">
                        {name}
                      </span>
                    ))}
                  </div>
                  <div className="flex gap-2 mt-4">
                    <button
                      onClick={() => setPreviewingId(template.id)}
                      className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl border border-line font-bold py-2.5 text-sm hover:border-violet hover:text-violet transition"
                    >
                      <Eye size={16} /> Preview
                    </button>
                    <button
                      onClick={() => setSelected(template.id)}
                      className={`flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl font-bold py-2.5 text-sm transition ${
                        isSelected
                          ? "bg-violet text-white"
                          : "bg-ink text-white hover:bg-violet"
                      }`}
                    >
                      {isSelected ? <><Check size={16} /> Selected</> : "Select Template"}
                    </button>
                  </div>
                </div>
              </motion.article>
            );
          })}
        </div>
      </main>

      {selectedTemplate && (
        <motion.div
          initial={{ y: 80 }}
          animate={{ y: 0 }}
          className="fixed bottom-0 inset-x-0 z-40 bg-ink text-white shadow-lift"
        >
          <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <span className="flex -space-x-1.5">
                {selectedTemplate.palette.map((colour, i) => (
                  <span key={`${colour}-${i}`} className="w-6 h-6 rounded-full border-2 border-ink"
                    style={{ background: colour }} />
                ))}
              </span>
              <p className="font-bold truncate">
                {selectedTemplate.name}
                <span className="text-white/60 font-medium"> · ready when you are</span>
              </p>
            </div>
            <button
              onClick={() => onUseTemplate(selectedTemplate.id)}
              className="ml-auto inline-flex items-center gap-2 rounded-full bg-white text-ink font-extrabold px-6 py-3 hover:bg-violet-soft transition"
            >
              Use This Template <ArrowRight size={18} />
            </button>
          </div>
        </motion.div>
      )}

      {previewing && (
        <TemplatePreviewModal
          template={previewing}
          html={previews[previewing.id]}
          onClose={() => setPreviewingId(null)}
          onUse={onUseTemplate}
          onPrev={() => stepPreview(-1)}
          onNext={() => stepPreview(1)}
        />
      )}
    </div>
  );
}
