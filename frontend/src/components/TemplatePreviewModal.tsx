import { useState } from "react";
import { motion } from "framer-motion";
import {
  ArrowLeft, Check, ChevronLeft, ChevronRight, Loader2, Monitor, Smartphone, Tablet,
} from "lucide-react";
import type { TemplateMeta } from "../types/profile";

interface Props {
  template: TemplateMeta;
  html: string | undefined;
  onClose: () => void;
  onUse: (templateId: string) => void;
  onPrev: () => void;
  onNext: () => void;
}

const DEVICES = [
  ["desktop", Monitor, 1180, "Desktop preview"],
  ["tablet", Tablet, 820, "Tablet preview"],
  ["mobile", Smartphone, 400, "Mobile preview"],
] as const;

export default function TemplatePreviewModal({
  template, html, onClose, onUse, onPrev, onNext,
}: Props) {
  const [device, setDevice] = useState<(typeof DEVICES)[number][0]>("desktop");
  const width = DEVICES.find(([value]) => value === device)?.[2] ?? 1180;

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="fixed inset-0 z-50 bg-ink/60 backdrop-blur-sm flex flex-col"
      role="dialog"
      aria-label={`${template.name} live preview`}
    >
      <div className="bg-cream border-b border-line px-4 sm:px-6 py-3.5 flex flex-wrap items-center gap-3">
        <button
          onClick={onClose}
          className="inline-flex items-center gap-1.5 rounded-full border border-line bg-white font-semibold px-4 py-2.5 text-sm hover:border-violet hover:text-violet transition"
        >
          <ArrowLeft size={16} /> Back to templates
        </button>
        <div className="min-w-0">
          <p className="font-bold leading-tight truncate">{template.name}</p>
          <p className="text-muted text-xs truncate">{template.description}</p>
        </div>
        <div className="ml-auto flex flex-wrap items-center gap-2">
          <div className="flex bg-white border border-line rounded-full p-1">
            <button aria-label="Previous template" onClick={onPrev}
              className="p-2 rounded-full text-muted hover:text-ink transition">
              <ChevronLeft size={17} />
            </button>
            <button aria-label="Next template" onClick={onNext}
              className="p-2 rounded-full text-muted hover:text-ink transition">
              <ChevronRight size={17} />
            </button>
          </div>
          <div className="flex bg-white border border-line rounded-full p-1">
            {DEVICES.map(([value, Icon, , label]) => (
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
            onClick={() => onUse(template.id)}
            className="inline-flex items-center gap-1.5 rounded-full bg-ink text-white font-bold px-5 py-2.5 text-sm hover:bg-violet hover:shadow-lift transition"
          >
            <Check size={16} /> Use This Template
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto p-4 sm:p-6">
        <motion.div
          key={template.id}
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="mx-auto transition-all duration-500"
          style={{ maxWidth: width }}
        >
          <div className="rounded-[1.4rem] border border-line bg-white shadow-card overflow-hidden">
            <div className="flex items-center gap-2 px-4 py-3 border-b border-line bg-cream/70">
              <span className="w-3 h-3 rounded-full bg-[#FF5F57]" />
              <span className="w-3 h-3 rounded-full bg-[#FEBC2E]" />
              <span className="w-3 h-3 rounded-full bg-[#28C840]" />
              <span className="ml-3 text-sm text-muted truncate">
                Live preview · your resume data · {template.name}
              </span>
            </div>
            {html ? (
              <iframe
                title={`${template.name} preview with your resume`}
                srcDoc={html}
                className="w-full block bg-white"
                style={{ height: "calc(100vh - 190px)", minHeight: 420, border: 0 }}
              />
            ) : (
              <div className="grid place-items-center h-[60vh] text-muted">
                <span className="inline-flex items-center gap-2 font-semibold">
                  <Loader2 size={20} className="animate-spin" /> Rendering preview…
                </span>
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}
