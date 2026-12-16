import { ArrowRight, Award, Briefcase, FolderGit2, GraduationCap, Link2, Sparkles, User, X } from "lucide-react";
import Logo from "./Logo";
import { DoodleCircle, DoodleStar, Squiggle } from "./Doodles";
import type { Profile } from "../types/profile";

interface Props {
  profile: Profile;
  onChange: (profile: Profile) => void;
  onContinue: () => void;
  onStartOver: () => void;
}

const LINK_LABELS: Record<string, string> = {
  github_profile: "GitHub profile",
  github_repo: "GitHub repository",
  linkedin: "LinkedIn",
  website: "Website",
  live_demo: "Live demo",
  certificate: "Certificate",
  publication: "Publication",
  professional: "Professional profile",
  other: "Link",
};

function Section({ icon, title, count, children }: {
  icon: React.ReactNode; title: string; count?: number;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-stone-700">
        <span className="text-violet-600">{icon}</span> {title}
        {count !== undefined && (
          <span className="rounded-full bg-violet-100 px-2 py-0.5 text-xs font-bold text-violet-700">
            {count}
          </span>
        )}
      </h2>
      {children}
    </section>
  );
}

function VisitButton({ url }: { url: string }) {
  if (!url || !url.startsWith("http")) return null;
  return (
    <a href={url} target="_blank" rel="noreferrer"
      className="mt-1.5 inline-flex items-center gap-1 rounded-full bg-violet-600 px-3 py-1 text-xs font-bold text-white transition hover:bg-violet-700">
      Visit ↗
    </a>
  );
}

const inputCls = "w-full rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm focus:border-violet-500 focus:outline-none";
const labelCls = "mb-1 block text-xs font-semibold uppercase tracking-wide text-stone-500";

export default function ReviewScreen({ profile, onChange, onContinue, onStartOver }: Props) {
  const set = (patch: Partial<Profile>) => onChange({ ...profile, ...patch });
  const setProject = (i: number, patch: Partial<Profile["projects"][number]>) =>
    set({ projects: profile.projects.map((p, j) => (j === i ? { ...p, ...patch } : p)) });
  const setCert = (i: number, patch: Partial<Profile["certifications"][number]>) =>
    set({ certifications: profile.certifications.map((c, j) => (j === i ? { ...c, ...patch } : c)) });

  return (
    <div className="min-h-screen bg-[#faf7f2]">
      <header className="mx-auto flex max-w-5xl items-center justify-between px-4 py-5">
        <Logo />
        <button type="button" onClick={onStartOver}
          className="flex items-center gap-1 text-sm font-semibold text-stone-500 hover:text-red-600">
          <X size={16} /> Start over
        </button>
      </header>

      <main className="mx-auto max-w-5xl px-4 pb-28">
        <h1 className="relative inline-block text-3xl font-extrabold tracking-tight text-stone-900">
          Check what we{" "}
          <span className="relative inline-block">
            extracted
            <Squiggle className="absolute -bottom-1.5 left-0 w-full text-violet-400" />
          </span>
          <DoodleStar className="absolute -top-3 -right-10 w-7 text-amber-400 rotate-12" />
        </h1>
        <p className="mt-2 max-w-2xl text-stone-600">
          Portify read your resume automatically — including clickable
          GitHub and certificate links embedded in the PDF. Glance through
          it, fix anything that looks off, then pick a template. Nothing
          here is mandatory.
        </p>

        <div className="mt-8 grid gap-5 lg:grid-cols-2">
          <Section icon={<User size={17} />} title="Personal information">
            <div className="space-y-3">
              <div>
                <label className={labelCls}>Name</label>
                <input className={inputCls} value={profile.name}
                  onChange={(e) => set({ name: e.target.value })} />
              </div>
              <div>
                <label className={labelCls}>Headline</label>
                <input className={inputCls} value={profile.headline}
                  onChange={(e) => set({ headline: e.target.value })} />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className={labelCls}>Email</label>
                  <input className={inputCls} value={profile.contact.email}
                    onChange={(e) => set({ contact: { ...profile.contact, email: e.target.value } })} />
                </div>
                <div>
                  <label className={labelCls}>Location</label>
                  <input className={inputCls} value={profile.contact.location}
                    onChange={(e) => set({ contact: { ...profile.contact, location: e.target.value } })} />
                </div>
              </div>
              <div>
                <label className={labelCls}>GitHub profile</label>
                <input className={inputCls} value={profile.contact.github}
                  placeholder="https://github.com/username"
                  onChange={(e) => set({ contact: { ...profile.contact, github: e.target.value } })} />
              </div>
              <div>
                <label className={labelCls}>LinkedIn</label>
                <input className={inputCls} value={profile.contact.linkedin}
                  onChange={(e) => set({ contact: { ...profile.contact, linkedin: e.target.value } })} />
              </div>
            </div>
          </Section>

          <Section icon={<Link2 size={17} />} title="Professional links found"
            count={profile.links?.length ?? 0}>
            {profile.links?.length ? (
              <ul className="space-y-2.5">
                {profile.links.map((link) => (
                  <li key={link.url} className="rounded-xl bg-stone-50 px-3 py-2.5">
                    <span className="mr-2 rounded-full bg-violet-100 px-2 py-0.5 text-[11px] font-bold text-violet-700">
                      {LINK_LABELS[link.type] ?? link.type}
                    </span>
                    <a href={link.url} target="_blank" rel="noreferrer"
                      className="break-all text-sm font-medium text-violet-700 hover:underline">
                      {link.url}
                    </a>
                    <p className="mt-1 text-xs text-stone-500">
                      {link.associated
                        ? `Mapped to ${link.associated}`
                        : "Not mapped to an entry — kept here for review"}
                      {link.page ? ` · page ${link.page}` : ""}
                    </p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-stone-500">No links found in this resume.</p>
            )}
          </Section>

          <Section icon={<FolderGit2 size={17} />} title="Projects"
            count={profile.projects.length}>
            {profile.projects.length ? (
              <div className="space-y-4">
                {profile.projects.map((project, i) => (
                  <div key={i} className="rounded-xl border border-stone-200 p-3.5">
                    <p className="font-bold text-stone-900">{project.name}</p>
                    {project.technologies.length > 0 && (
                      <p className="mt-0.5 text-xs text-stone-500">
                        {project.technologies.join(" · ")}
                      </p>
                    )}
                    <div className="mt-3 space-y-2">
                      <div>
                        <label className={labelCls}>GitHub repository</label>
                        <input className={inputCls} value={project.github_url}
                          placeholder="No repository link found"
                          onChange={(e) => setProject(i, { github_url: e.target.value })} />
                        <VisitButton url={project.github_url} />
                      </div>
                      <div>
                        <label className={labelCls}>Live demo</label>
                        <input className={inputCls} value={project.live_url}
                          placeholder="No live link found"
                          onChange={(e) => setProject(i, { live_url: e.target.value })} />
                        <VisitButton url={project.live_url} />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-stone-500">
                No projects found — that section simply will not appear.
              </p>
            )}
          </Section>

          <Section icon={<Award size={17} />} title="Certifications"
            count={profile.certifications.length}>
            {profile.certifications.length ? (
              <div className="space-y-4">
                {profile.certifications.map((cert, i) => (
                  <div key={i} className="rounded-xl border border-stone-200 p-3.5">
                    <p className="font-bold text-stone-900">{cert.name}</p>
                    {(cert.issuer || cert.date) && (
                      <p className="mt-0.5 text-xs text-stone-500">
                        {[cert.issuer, cert.date].filter(Boolean).join(" · ")}
                      </p>
                    )}
                    <div className="mt-3">
                      <label className={labelCls}>Certificate / verification URL</label>
                      <input className={inputCls} value={cert.url}
                        placeholder="No verification link found"
                        onChange={(e) => setCert(i, { url: e.target.value })} />
                      <VisitButton url={cert.url} />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-stone-500">No certifications found.</p>
            )}
          </Section>

          <Section icon={<Briefcase size={17} />} title="Experience"
            count={profile.experience.length}>
            {profile.experience.length ? (
              <ul className="space-y-2.5">
                {profile.experience.map((job, i) => (
                  <li key={i} className="text-sm">
                    <span className="font-bold text-stone-900">{job.role}</span>
                    {job.company && <span className="text-stone-600"> · {job.company}</span>}
                    {job.period && <span className="block text-xs text-stone-500">{job.period}</span>}
                  </li>
                ))}
              </ul>
            ) : <p className="text-sm text-stone-500">No experience entries found.</p>}
          </Section>

          <Section icon={<GraduationCap size={17} />} title="Education & skills">
            {profile.education.map((edu, i) => (
              <p key={i} className="mb-2 text-sm">
                <span className="font-bold text-stone-900">{edu.title}</span>
                {edu.institution && <span className="text-stone-600"> · {edu.institution}</span>}
                {edu.grade && <span className="block text-xs text-stone-500">{edu.grade}</span>}
              </p>
            ))}
            <div className="mt-3 flex flex-wrap gap-1.5">
              {profile.skills.map((skill) => (
                <span key={skill}
                  className="rounded-full bg-stone-100 px-2.5 py-1 text-xs font-semibold text-stone-700">
                  {skill}
                </span>
              ))}
            </div>
            {(profile.extra_sections ?? []).map((extra) => (
              <p key={extra.key} className="mt-3 text-sm text-stone-600">
                <span className="font-bold text-stone-900">{extra.title}:</span>{" "}
                {extra.items.join(" · ")}
              </p>
            ))}
          </Section>
        </div>
      </main>

      <div className="fixed inset-x-0 bottom-0 border-t border-stone-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3.5">
          <p className="flex items-center gap-2 text-sm text-stone-600">
            <Sparkles size={16} className="text-violet-600" />
            <span className="relative inline-block px-1">
              {profile.projects.length} projects
              <DoodleCircle className="absolute -inset-x-1 -inset-y-2 w-[calc(100%+8px)] h-[calc(100%+16px)] text-coral/70" />
            </span>{" "}
            · {profile.certifications.length} certifications ·{" "}
            {profile.links?.filter((l) => l.associated).length ?? 0} links mapped
          </p>
          <button type="button" onClick={onContinue}
            className="flex items-center gap-2 rounded-xl bg-violet-600 px-6 py-3 font-bold text-white shadow-sm transition hover:bg-violet-700">
            Looks good — choose template <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}
