import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

export function applyStoredTheme() {
  const stored = localStorage.getItem("portify-theme");
  document.documentElement.classList.toggle("dark", stored === "dark");
}

export default function ThemeToggle() {
  const [dark, setDark] = useState(
    () => document.documentElement.classList.contains("dark"));

  useEffect(() => { applyStoredTheme(); }, []);

  const toggle = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("portify-theme", next ? "dark" : "light");
  };

  return (
    <button type="button" onClick={toggle}
      aria-label={dark ? "Switch to light theme" : "Switch to dark theme"}
      className="grid h-10 w-10 place-items-center rounded-full border-2 border-ink/15 bg-white text-ink transition hover:border-violet hover:text-violet">
      {dark ? <Sun size={18} /> : <Moon size={18} />}
    </button>
  );
}
