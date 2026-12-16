export interface Contact {
  email: string;
  phone: string;
  location: string;
  linkedin: string;
  github: string;
  website: string;
}

export interface EducationItem {
  title: string;
  institution: string;
  period: string;
  grade: string;
  details: string[];
}

export interface ExperienceItem {
  role: string;
  company: string;
  period: string;
  location: string;
  employment_type: string;
  certificate_url: string;
  description: string[];
}

export interface ProjectItem {
  name: string;
  description: string;
  bullets: string[];
  technologies: string[];
  link: string;
  github_url: string;
  live_url: string;
  additional_links: string[];
  period: string;
}

export interface ExtractedLink {
  url: string;
  type: string;
  page: number;
  associated: string;
  confidence: string;
}

export interface CertificationItem {
  name: string;
  issuer: string;
  date: string;
  credential_id: string;
  url: string;
}

export interface SkillGroup {
  category: string;
  skills: string[];
}

export interface ExtraSection {
  key: string;
  title: string;
  items: string[];
}

export interface Profile {
  name: string;
  headline: string;
  summary: string;
  contact: Contact;
  education: EducationItem[];
  experience: ExperienceItem[];
  skills: string[];
  skill_groups: SkillGroup[];
  projects: ProjectItem[];
  certifications: CertificationItem[];
  achievements: { name: string; url: string }[];
  extra_sections: ExtraSection[];
  links: ExtractedLink[];
}

export interface TemplateMeta {
  id: string;
  name: string;
  description: string;
  categories: string[];
  layout: string;
  palette: string[];
}

export interface Portfolio {
  id: string;
  template_id: string;
  profile: Profile;
  html: string;
  standalone_html: string;
}
