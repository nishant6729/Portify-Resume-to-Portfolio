"""Pydantic schemas for the structured profile extracted from a resume."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Contact(BaseModel):
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    github: str = ""
    website: str = ""


class EducationItem(BaseModel):
    title: str = ""
    institution: str = ""
    period: str = ""
    details: list[str] = Field(default_factory=list)


class ExperienceItem(BaseModel):
    role: str = ""
    company: str = ""
    period: str = ""
    location: str = ""
    description: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(default_factory=list)
    link: str = ""


class Profile(BaseModel):
    name: str = ""
    headline: str = ""
    summary: str = ""
    contact: Contact = Field(default_factory=Contact)
    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class GenerateRequest(BaseModel):
    profile: Profile
    template_id: str = "gradient-modern"


class UploadResponse(BaseModel):
    profile: Profile
    pages: int
    characters_extracted: int


class TemplateMeta(BaseModel):
    id: str
    name: str
    description: str
    categories: list[str]
    layout: str
    palette: list[str]


class PreviewResponse(BaseModel):
    template_id: str
    standalone_html: str


class PortfolioResponse(BaseModel):
    id: str
    template_id: str = "gradient-modern"
    profile: Profile
    html: str  # index.html as shipped in the ZIP (links styles.css/script.js)
    standalone_html: str  # same page with CSS/JS inlined, for preview
