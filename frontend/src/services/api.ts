import type { Customization } from "../types/customization";
import type { Portfolio, Profile, TemplateMeta } from "../types/profile";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return body.detail;
  } catch {
    /* fall through to the generic message */
  }
  return `Something went wrong (HTTP ${response.status}). Please try again.`;
}

/**
 * Upload the resume PDF. XMLHttpRequest is used instead of fetch so we can
 * show real upload progress; the promise resolves only when the backend has
 * finished parsing and returned the structured profile.
 */
export function uploadResume(
  file: File,
  onProgress: (percent: number) => void,
): Promise<{ profile: Profile; pages: number }> {
  return new Promise((resolve, reject) => {
    const form = new FormData();
    form.append("file", file);
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}/api/resume/upload`);
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    };
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(JSON.parse(xhr.responseText));
      } else {
        try {
          reject(new Error(JSON.parse(xhr.responseText)?.detail ?? "Upload failed."));
        } catch {
          reject(new Error(`Upload failed (HTTP ${xhr.status}).`));
        }
      }
    };
    xhr.onerror = () =>
      reject(new Error("Could not reach the Portify server. Is the backend running on port 8000?"));
    xhr.send(form);
  });
}

export async function fetchTemplates(): Promise<TemplateMeta[]> {
  const response = await fetch(`${API_BASE}/api/templates`);
  if (!response.ok) throw new Error(await errorMessage(response));
  return response.json();
}

/** Live preview HTML for one template, rendered from the same profile. */
export async function previewTemplate(
  profile: Profile,
  templateId: string,
  customization?: Customization,
): Promise<string> {
  const response = await fetch(`${API_BASE}/api/portfolio/preview`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile, template_id: templateId, customization }),
  });
  if (!response.ok) throw new Error(await errorMessage(response));
  const body = await response.json();
  return body.standalone_html as string;
}

export async function generatePortfolio(
  profile: Profile,
  templateId: string,
  customization?: Customization,
): Promise<Portfolio> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}/api/portfolio/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile, template_id: templateId, customization }),
    });
  } catch {
    throw new Error("Could not reach the Portify server. Is the backend running on port 8000?");
  }
  if (!response.ok) throw new Error(await errorMessage(response));
  return response.json();
}

export function downloadUrl(portfolioId: string): string {
  return `${API_BASE}/api/portfolio/${portfolioId}/download`;
}

/**
 * Download the portfolio ZIP statelessly (profile + template in the
 * request), so it works on serverless hosting where the generate and
 * download requests may hit different instances.
 */
export async function downloadPortfolio(
  profile: Profile,
  templateId: string,
  customization?: Customization,
): Promise<void> {
  const response = await fetch(`${API_BASE}/api/portfolio/download`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile, template_id: templateId, customization }),
  });
  if (!response.ok) throw new Error(await errorMessage(response));
  const blob = await response.blob();
  const slug =
    profile.name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") ||
    "portfolio";
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${slug}-portfolio.zip`;
  link.click();
  URL.revokeObjectURL(url);
}
