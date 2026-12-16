import { motion } from "framer-motion";
import { Check, FileSearch, LayoutTemplate, Loader2, UploadCloud } from "lucide-react";

export type Phase = "uploading" | "processing" | "generating";

interface Props {
  phase: Phase;
  uploadPercent: number;
  fileName: string;
}

/**
 * Honest progress: the upload bar reflects real bytes sent; the later
 * stages show a spinner until the backend actually responds — no fake
 * percentages for work we cannot observe.
 */
export default function ProcessingOverlay({ phase, uploadPercent, fileName }: Props) {
  const stages = [
    {
      key: "uploading" as Phase,
      icon: UploadCloud,
      label: "Uploading resume",
      detail: phase === "uploading" ? `${uploadPercent}% sent` : "Done",
    },
    {
      key: "processing" as Phase,
      icon: FileSearch,
      label: "Extracting & organising your story",
      detail: "Name, experience, education, skills and projects",
    },
    {
      key: "generating" as Phase,
      icon: LayoutTemplate,
      label: "Generating your portfolio",
      detail: "Designing sections around what your resume contains",
    },
  ];
  const order: Phase[] = ["uploading", "processing", "generating"];
  const activeIndex = order.indexOf(phase);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="fixed inset-0 z-50 grid place-items-center bg-ink/45 backdrop-blur-sm px-4"
      role="status"
      aria-live="polite"
    >
      <motion.div
        initial={{ scale: 0.96, y: 12 }}
        animate={{ scale: 1, y: 0 }}
        className="w-full max-w-md bg-white rounded-3xl shadow-card p-7"
      >
        <h2 className="font-display text-2xl font-semibold">Building your portfolio</h2>
        <p className="text-muted text-sm mt-1 truncate">{fileName}</p>

        <div className="mt-6 space-y-4">
          {stages.map((stage, index) => {
            const done = index < activeIndex;
            const active = index === activeIndex;
            const Icon = stage.icon;
            return (
              <div key={stage.key} className={`flex gap-3.5 ${!done && !active ? "opacity-40" : ""}`}>
                <span
                  className={`grid place-items-center w-11 h-11 rounded-2xl shrink-0 ${
                    done ? "bg-emerald-100 text-emerald-600" : "bg-violet-soft text-violet"
                  }`}
                >
                  {done ? <Check size={20} /> : active ? (
                    <Loader2 size={20} className="animate-spin" />
                  ) : (
                    <Icon size={20} />
                  )}
                </span>
                <div className="flex-1 min-w-0">
                  <p className="font-bold leading-tight">{stage.label}</p>
                  <p className="text-muted text-sm">{stage.detail}</p>
                  {stage.key === "uploading" && active && (
                    <div className="mt-2 h-2 rounded-full bg-cream overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-violet to-coral transition-all duration-200"
                        style={{ width: `${uploadPercent}%` }}
                      />
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </motion.div>
    </motion.div>
  );
}
