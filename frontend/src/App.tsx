import { useState } from "react";
import Landing from "./components/Landing";
import PreviewScreen from "./components/PreviewScreen";
import ProcessingOverlay, { type Phase } from "./components/ProcessingOverlay";
import TemplateGallery from "./components/TemplateGallery";
import { generatePortfolio, uploadResume } from "./services/api";
import type { Portfolio, Profile } from "./types/profile";

const DEFAULT_TEMPLATE = "gradient-modern";

type Screen = "landing" | "gallery" | "preview";

export default function App() {
  const [screen, setScreen] = useState<Screen>("landing");
  const [profile, setProfile] = useState<Profile | null>(null);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState(DEFAULT_TEMPLATE);
  const [phase, setPhase] = useState<Phase | null>(null);
  const [uploadPercent, setUploadPercent] = useState(0);
  const [fileName, setFileName] = useState("");
  const [error, setError] = useState("");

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
      setScreen("gallery");
      window.scrollTo({ top: 0 });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setPhase(null);
    }
  };

  const handleUseTemplate = async (templateId: string) => {
    if (!profile) return;
    setSelectedTemplate(templateId);
    setPhase("generating");
    try {
      const generated = await generatePortfolio(profile, templateId);
      setPortfolio(generated);
      setScreen("preview");
      window.scrollTo({ top: 0 });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setPhase(null);
    }
  };

  const startOver = () => {
    setProfile(null);
    setPortfolio(null);
    setSelectedTemplate(DEFAULT_TEMPLATE);
    setError("");
    setScreen("landing");
    window.scrollTo({ top: 0 });
  };

  return (
    <>
      {screen === "preview" && portfolio ? (
        <PreviewScreen
          portfolio={portfolio}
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
