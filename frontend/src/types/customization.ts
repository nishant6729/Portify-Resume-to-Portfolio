/**
 * Editor customization state. Mirrors backend Customization schema:
 * unset theme colours / fonts fall back to the template's defaults, so
 * editing one setting never disturbs the template's layout identity.
 */
export interface Customization {
  theme: {
    primary: string | null;
    secondary: string | null;
    accent: string | null;
    background: string | null;
    text: string | null;
    heading: string | null;
    card: string | null;
    border: string | null;
    button: string | null;
  };
  typography: {
    heading_font: string | null;
    body_font: string | null;
    font_scale: number;
    heading_weight: number;
    line_height: number;
    letter_spacing: number;
  };
  layout: {
    section_spacing: number;
    container_width: number;
    card_style: string;
    radius: number | null;
    shadow: number;
    button_style: string;
    grid_columns: number;
    alignment: string;
  };
  background: {
    type: string;
    shapes: boolean;
    hover: boolean;
    animation: string;
  };
  sections: {
    hidden: string[];
    order: string[];
    titles: Record<string, string>;
  };
  hero: {
    layout: string;
    alignment: string;
    show_monogram: boolean;
    avatar_style: string;
    heading_scale: number;
    show_cta: boolean;
    show_socials: boolean;
  };
  nav: {
    position: string;
    style: string;
    sticky: boolean;
    show_name: boolean;
    background: string | null;
  };
  doodles: {
    enabled: boolean;
    style: string;
  };
}

export const DEFAULT_ORDER = [
  "about",
  "experience",
  "projects",
  "skills",
  "education",
  "highlights",
  "certifications",
  "publications",
  "awards",
  "volunteer",
  "leadership",
  "languages",
  "interests",
  "contact",
];

export function defaultCustomization(): Customization {
  return {
    theme: {
      primary: null, secondary: null, accent: null, background: null,
      text: null, heading: null, card: null, border: null, button: null,
    },
    typography: {
      heading_font: null, body_font: null, font_scale: 1,
      heading_weight: 600, line_height: 1.65, letter_spacing: 0,
    },
    layout: {
      section_spacing: 2.8, container_width: 1080, card_style: "elevated",
      radius: null, shadow: 0.5, button_style: "pill", grid_columns: 3,
      alignment: "left",
    },
    background: { type: "solid", shapes: true, hover: true, animation: "subtle" },
    sections: { hidden: [], order: [...DEFAULT_ORDER], titles: {} },
    hero: {
      layout: "split", alignment: "left", show_monogram: true, avatar_style: "char-1",
      heading_scale: 1, show_cta: true, show_socials: true,
    },
    nav: { position: "top", style: "default", sticky: true, show_name: true, background: null },
    doodles: { enabled: true, style: "subtle" },
  };
}

export const SECTION_LABELS: Record<string, string> = {
  hero: "Hero",
  about: "About",
  experience: "Experience",
  projects: "Projects",
  skills: "Skills",
  education: "Education",
  highlights: "Certifications & Achievements",
  certifications: "Certifications",
  achievements: "Achievements",
  publications: "Publications",
  awards: "Awards & Honors",
  volunteer: "Volunteer Experience",
  leadership: "Leadership",
  languages: "Languages",
  interests: "Interests",
  contact: "Contact",
};

export const HEADING_FONTS = [
  "Fraunces", "Playfair Display", "Cormorant Garamond", "Sora",
  "Space Grotesk", "Archivo", "Archivo Black", "DM Serif Display",
  "Lora", "Libre Baskerville", "JetBrains Mono", "Poppins", "Manrope",
];

export const BODY_FONTS = [
  "Inter", "Source Sans 3", "DM Sans", "Manrope", "Work Sans",
  "IBM Plex Sans", "Source Serif 4", "Lora", "IBM Plex Mono",
  "JetBrains Mono", "Poppins",
];

export interface Palette {
  name: string;
  theme: Customization["theme"];
}

const palette = (
  name: string,
  primary: string, secondary: string, accent: string, background: string,
  text: string, heading: string, card: string, border: string, button: string,
): Palette => ({
  name,
  theme: { primary, secondary, accent, background, text, heading, card, border, button },
});

export const PALETTES: Palette[] = [
  palette("Ocean Blue", "#0369a1", "#0c2d48", "#38bdf8", "#f0f7fc", "#1e3a4c", "#082f49", "#ffffff", "#cfe6f3", "#0369a1"),
  palette("Midnight Purple", "#8b5cf6", "#2e1065", "#f472b6", "#130b26", "#e6def7", "#ffffff", "#1e1438", "#372a5e", "#8b5cf6"),
  palette("Emerald Green", "#059669", "#064e3b", "#f59e0b", "#f2faf6", "#1c3830", "#052e22", "#ffffff", "#cdeadd", "#059669"),
  palette("Sunset Orange", "#ea580c", "#7c2d12", "#facc15", "#fff7ed", "#431407", "#431407", "#ffffff", "#fed7aa", "#ea580c"),
  palette("Rose Pink", "#e11d63", "#881337", "#fb923c", "#fff5f8", "#4c1d2f", "#4c0519", "#ffffff", "#fbcfe8", "#e11d63"),
  palette("Monochrome", "#3f3f46", "#18181b", "#a1a1aa", "#f4f4f5", "#27272a", "#09090b", "#ffffff", "#e4e4e7", "#18181b"),
  palette("Classic Black & White", "#000000", "#262626", "#737373", "#ffffff", "#171717", "#000000", "#fafafa", "#e5e5e5", "#000000"),
  palette("Warm Beige", "#b45309", "#78350f", "#84cc16", "#faf6ef", "#44403c", "#292524", "#fffdf8", "#e7ddcb", "#b45309"),
  palette("Cyber Neon", "#22d3ee", "#0f172a", "#e879f9", "#050816", "#dbeafe", "#ffffff", "#0b1226", "#1e3a5f", "#0891b2"),
  palette("Forest Green", "#166534", "#052e16", "#eab308", "#f3f7f0", "#1a2e1f", "#052e16", "#ffffff", "#d3e4d0", "#166534"),
];

export const CHARACTER_AVATARS: { id: string; name: string; bg: string; skin: string; hair: string; shirt: string }[] = [
  { id: "char-1", name: "Creator", bg: "#ffe8d6", skin: "#f2c29b", hair: "#2b2118", shirt: "#6c4cf1" },
  { id: "char-2", name: "Thinker", bg: "#dbeafe", skin: "#c68642", hair: "#171310", shirt: "#0ea5e9" },
  { id: "char-3", name: "Designer", bg: "#fce7f3", skin: "#f6d7b8", hair: "#5b3a1e", shirt: "#ec4899" },
  { id: "char-4", name: "Hustler", bg: "#dcfce7", skin: "#8d5524", hair: "#0f0d0b", shirt: "#16a34a" },
  { id: "char-5", name: "Scholar", bg: "#ede9fe", skin: "#f2c29b", hair: "#3b2f2f", shirt: "#f59e0b" },
  { id: "char-6", name: "Coder", bg: "#fee2e2", skin: "#e0ac69", hair: "#1f2937", shirt: "#ef4444" },
  { id: "char-7", name: "Storyteller", bg: "#fef9c3", skin: "#c68642", hair: "#402a12", shirt: "#0891b2" },
  { id: "char-8", name: "Listener", bg: "#e0e7ff", skin: "#f6d7b8", hair: "#111827", shirt: "#111827" },
];

export const AVATAR_STYLES: { id: string; name: string; background: string; color: string; radius: string }[] = [
  { id: "gradient", name: "Gradient", background: "linear-gradient(135deg,#7c3aed,#f97316)", color: "#fff", radius: "28%" },
  { id: "ring", name: "Ring", background: "transparent", color: "#7c3aed", radius: "50%" },
  { id: "blob", name: "Blob", background: "linear-gradient(135deg,#06b6d4,#3b82f6)", color: "#fff", radius: "58% 42% 55% 45% / 55% 58% 42% 45%" },
  { id: "sunset", name: "Sunset", background: "linear-gradient(160deg,#f59e0b,#ef4444,#ec4899)", color: "#fff", radius: "50%" },
  { id: "ocean", name: "Ocean", background: "linear-gradient(160deg,#0ea5e9,#2563eb)", color: "#fff", radius: "24%" },
  { id: "forest", name: "Forest", background: "linear-gradient(160deg,#22c55e,#166534)", color: "#fff", radius: "50% 50% 50% 12%" },
  { id: "mono", name: "Mono", background: "#111827", color: "#f9fafb", radius: "16%" },
  { id: "neon", name: "Neon", background: "#0f172a", color: "#22d3ee", radius: "50%" },
  { id: "peach", name: "Peach", background: "linear-gradient(160deg,#fda4af,#fb923c)", color: "#7c2d12", radius: "42%" },
  { id: "royal", name: "Royal", background: "linear-gradient(160deg,#4338ca,#7c3aed)", color: "#fde68a", radius: "50% 12% 50% 12%" },
  { id: "minimal", name: "Minimal", background: "#ffffff", color: "#111827", radius: "50%" },
  { id: "monogram", name: "Classic", background: "#ede9fe", color: "#5b21b6", radius: "28%" },
];
