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
  details: string[];
}

export interface ExperienceItem {
  role: string;
  company: string;
  period: string;
  location: string;
  description: string[];
}

export interface ProjectItem {
  name: string;
  description: string;
  technologies: string[];
  link: string;
}

export interface Profile {
  name: string;
  headline: string;
  summary: string;
  contact: Contact;
  education: EducationItem[];
  experience: ExperienceItem[];
  skills: string[];
  projects: ProjectItem[];
  certifications: string[];
  achievements: string[];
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
