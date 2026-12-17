import { useEffect, useState } from "react";
import Landing from "./components/Landing";
import PortfolioEditor from "./components/PortfolioEditor";
import ReviewScreen from "./components/ReviewScreen";
import ProcessingOverlay, { type Phase } from "./components/ProcessingOverlay";
import TemplateGallery from "./components/TemplateGallery";
import { uploadResume } from "./services/api";
import { readSharePayload } from "./services/share";
import { applyStoredTheme } from "./components/ThemeToggle";
import type { Profile } from "./types/profile";

const DEFAULT_TEMPLATE = "gradient-modern";
const SESSION_KEY = "portify-session";

type Screen = "landing" | "review" | "gallery" | "editor";

interface Session {
  profile: Profile;
  templateId: string;
  screen: Screen;
}

function loadSession(): Session | null {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Session;
    if (parsed.profile?.name && parsed.screen !== "landing") return parsed;
  } catch { /* corrupted session -> fresh start */ }
  return null;
}

export default function App() {
  useEffect(() => { applyStoredTheme(); }, []);
  const [shared] = useState(() => {
    const payload = readSharePayload();
    if (payload?.customization) {
      localStorage.setItem(
        `portify-customization-${payload.templateId}`,
        JSON.stringify(payload.customization));
    }
    return payload;
  });
  const [session] = useState<Session | null>(() =>
    shared
      ? { profile: shared.profile, templateId: shared.templateId,
          screen: "editor" as Screen }
      : loadSession());
  const [screen, setScreen] = useState<Screen>(session?.screen ?? "landing");
  const [profile, setProfile] = useState<Profile | null>(session?.profile ?? null);
  const [selectedTemplate, setSelectedTemplate] = useState(
    session?.templateId ?? DEFAULT_TEMPLATE);
  const [phase, setPhase] = useState<Phase | null>(null);
  const [uploadPercent, setUploadPercent] = useState(0);
  const [fileName, setFileName] = useState("");
  const [error, setError] = useState("");

  // Persist the working session so a refresh restores the editor with the
  // extracted profile and saved customization instead of losing the work.
  useEffect(() => {
    if (profile && screen !== "landing") {
      localStorage.setItem(SESSION_KEY, JSON.stringify({
        profile, templateId: selectedTemplate, screen,
      } satisfies Session));
    }
  }, [profile, selectedTemplate, screen]);

  const handleUpload = async (file: File) => {
    setError("");
    setFileName(file.name);
    setUploadPercent(0);
    setPhase("uploading");
    try {
      const { profile: extracted } = await uploadResume(file, (percent) => {
        setUploadPercent(percent);
        if (percent >= 100) setPhase("processing");
      });
      setProfile(extracted);
      setScreen("review");
      window.scrollTo({ top: 0 });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setPhase(null);
    }
  };

  const handleUseTemplate = (templateId: string) => {
    setSelectedTemplate(templateId);
    setScreen("editor");
    window.scrollTo({ top: 0 });
  };

  const startOver = () => {
    setProfile(null);
    setSelectedTemplate(DEFAULT_TEMPLATE);
    setError("");
    setScreen("landing");
    localStorage.removeItem(SESSION_KEY);
    window.scrollTo({ top: 0 });
  };

  return (
    <>
      {screen === "review" && profile ? (
        <ReviewScreen
          profile={profile}
          onChange={setProfile}
          onContinue={() => {
            setScreen("gallery");
            window.scrollTo({ top: 0 });
          }}
          onStartOver={startOver}
        />
      ) : screen === "editor" && profile ? (
        <PortfolioEditor
          profile={profile}
          onProfileChange={setProfile}
          templateId={selectedTemplate}
          onStartOver={startOver}
          onChangeTemplate={() => {
            setScreen("gallery");
            window.scrollTo({ top: 0 });
          }}
        />
      ) : screen === "gallery" && profile ? (
        <TemplateGallery
          profile={profile}
          initialSelected={selectedTemplate}
          onUseTemplate={handleUseTemplate}
          onStartOver={startOver}
        />
      ) : (
        <Landing onSubmit={handleUpload} serverError={error} />
      )}
      {phase && (
        <ProcessingOverlay phase={phase} uploadPercent={uploadPercent} fileName={fileName} />
      )}
    </>
  );
}
