import { useRef, useState } from "react";
import { motion } from "framer-motion";
import { AlertCircle, ArrowRight, FileText, UploadCloud, X } from "lucide-react";

export const MAX_FILE_MB = 5;

interface Props {
  onSubmit: (file: File) => void;
  serverError: string;
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function UploadCard({ onSubmit, serverError }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [localError, setLocalError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const accept = (candidate: File | undefined) => {
    if (!candidate) return;
    if (!candidate.name.toLowerCase().endsWith(".pdf")) {
      setLocalError("That is not a PDF. Please choose your resume in PDF format.");
      return;
    }
    if (candidate.size > MAX_FILE_MB * 1024 * 1024) {
      setLocalError(`That PDF is larger than ${MAX_FILE_MB} MB. Please upload a smaller file.`);
      return;
    }
    if (candidate.size === 0) {
      setLocalError("That file is empty. Please choose a valid resume PDF.");
      return;
    }
    setLocalError("");
    setFile(candidate);
  };

  const error = localError || serverError;

  return (
    <div className="bg-white rounded-3xl border border-line shadow-card p-5 sm:p-7">
      <div
        role="button"
        tabIndex={0}
        aria-label="Upload your resume PDF"
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => e.key === "Enter" && inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          accept(e.dataTransfer.files?.[0]);
        }}
        className={`rounded-2xl border-2 border-dashed px-5 py-9 text-center cursor-pointer transition-all ${
          dragging
            ? "border-violet bg-violet-soft scale-[1.01]"
            : "border-line hover:border-violet/60 hover:bg-violet-soft/40"
        }`}
      >
        <span className="mx-auto grid place-items-center w-14 h-14 rounded-2xl bg-violet-soft text-violet mb-4">
          <UploadCloud size={28} />
        </span>
        <p className="font-bold text-lg">Drop your resume here</p>
        <p className="text-muted text-sm mt-1">
          or <span className="text-violet font-semibold underline underline-offset-2">browse files</span>
          {" "}· PDF only · max {MAX_FILE_MB} MB
        </p>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="hidden"
          onChange={(e) => accept(e.target.files?.[0])}
        />
      </div>

      {file && (
        <motion.div
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-4 flex items-center gap-3 rounded-2xl bg-cream border border-line px-4 py-3"
        >
          <span className="grid place-items-center w-10 h-10 rounded-xl bg-white border border-line text-violet shrink-0">
            <FileText size={19} />
          </span>
          <div className="min-w-0 flex-1 text-left">
            <p className="font-semibold truncate">{file.name}</p>
            <p className="text-muted text-sm">{formatSize(file.size)} · ready to convert</p>
          </div>
          <button
            onClick={() => setFile(null)}
            aria-label="Remove selected file"
            className="p-2 rounded-full hover:bg-white text-muted hover:text-ink transition"
          >
            <X size={18} />
          </button>
        </motion.div>
      )}

      {error && (
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="mt-4 flex items-start gap-2 rounded-2xl bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm text-left"
        >
          <AlertCircle size={18} className="shrink-0 mt-0.5" />
          {error}
        </motion.p>
      )}

      <button
        disabled={!file}
        onClick={() => file && onSubmit(file)}
        className="mt-5 w-full inline-flex items-center justify-center gap-2 rounded-2xl bg-ink text-white font-bold py-4 px-6 transition enabled:hover:bg-violet enabled:hover:shadow-lift disabled:opacity-35 disabled:cursor-not-allowed"
      >
        Generate my portfolio <ArrowRight size={19} />
      </button>
      <p className="text-center text-muted text-xs mt-3">
        No sign-up. No manual typing. Your PDF is processed locally by the Portify backend.
      </p>
    </div>
  );
}
