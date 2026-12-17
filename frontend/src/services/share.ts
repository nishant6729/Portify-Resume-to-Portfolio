import type { Customization } from "../types/customization";
import type { Profile } from "../types/profile";

export interface SharePayload {
  profile: Profile;
  templateId: string;
  customization?: Customization;
}

/** Share links carry the whole portfolio inside the URL hash —
 *  no account, no server storage. */
export function buildShareUrl(payload: SharePayload): string {
  const json = JSON.stringify(payload);
  const encoded = btoa(String.fromCharCode(...new TextEncoder().encode(json)))
    .replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  return `${window.location.origin}${window.location.pathname}#p=${encoded}`;
}

export function readSharePayload(): SharePayload | null {
  const match = window.location.hash.match(/#p=([A-Za-z0-9_-]+)/);
  if (!match) return null;
  try {
    const base64 = match[1].replace(/-/g, "+").replace(/_/g, "/");
    const bytes = Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
    const payload = JSON.parse(new TextDecoder().decode(bytes)) as SharePayload;
    if (payload.profile?.name && payload.templateId) return payload;
  } catch { /* malformed share link -> normal start */ }
  return null;
}
