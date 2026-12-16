import { Sparkles } from "lucide-react";

export default function Logo() {
  return (
    <a href="#top" className="flex items-center gap-2.5 font-extrabold text-lg tracking-tight">
      <span className="grid place-items-center w-9 h-9 rounded-xl bg-gradient-to-br from-violet to-coral text-white shadow-lift">
        <Sparkles size={18} />
      </span>
      Portify
    </a>
  );
}
