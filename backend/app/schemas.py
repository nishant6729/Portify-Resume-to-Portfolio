"""Pydantic schemas for the structured profile extracted from a resume."""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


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
    grade: str = ""
    details: list[str] = Field(default_factory=list)


class ExperienceItem(BaseModel):
    role: str = ""
    company: str = ""
    period: str = ""
    location: str = ""
    employment_type: str = ""
    certificate_url: str = ""
    description: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str = ""
    description: str = ""
    bullets: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    link: str = ""
    github_url: str = ""
    live_url: str = ""
    additional_links: list[str] = Field(default_factory=list)
    period: str = ""


class CertificationItem(BaseModel):
    name: str = ""
    issuer: str = ""
    date: str = ""
    credential_id: str = ""
    url: str = ""


class AchievementItem(BaseModel):
    name: str = ""
    url: str = ""  # certificate / proof link, when present


class SkillGroup(BaseModel):
    category: str = ""
    skills: list[str] = Field(default_factory=list)


class ExtraSection(BaseModel):
    """Any resume section we do not model explicitly (publications,
    awards, volunteering, leadership, languages, ...). Preserved and
    rendered generically so no information is silently dropped."""
    key: str = ""
    title: str = ""
    items: list[str] = Field(default_factory=list)


class ExtractedLink(BaseModel):
    """Every URL found in the resume, classified by purpose. Unassigned
    links are kept for review instead of being discarded or guessed."""
    url: str = ""
    type: str = "other"  # github_profile | github_repo | linkedin |
    # website | live_demo | certificate | publication | professional | other
    page: int = 0
    associated: str = ""  # entity name it was mapped to, if any
    confidence: str = "low"  # high | medium | low


class Profile(BaseModel):
    name: str = ""
    headline: str = ""
    summary: str = ""
    contact: Contact = Field(default_factory=Contact)
    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    skill_groups: list[SkillGroup] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
    achievements: list[AchievementItem] = Field(default_factory=list)
    extra_sections: list[ExtraSection] = Field(default_factory=list)
    links: list[ExtractedLink] = Field(default_factory=list)

    @field_validator("achievements", mode="before")
    @classmethod
    def _coerce_achievements(cls, value):
        if isinstance(value, list):
            return [{"name": v} if isinstance(v, str) else v
                    for v in value]
        return value

    @field_validator("certifications", mode="before")
    @classmethod
    def _coerce_certifications(cls, value):
        # Older saved sessions stored certifications as plain strings.
        if isinstance(value, list):
            return [{"name": v} if isinstance(v, str) else v for v in value]
        return value


class GenerateRequest(BaseModel):
    profile: Profile
    template_id: str = "gradient-modern"
    customization: Customization | None = None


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


# ---------------------------------------------------------------------------
# Portfolio customization (editor state). Every field is optional: unset
# values fall back to the selected template's defaults, so changing one
# setting never disturbs the template's layout identity.
# ---------------------------------------------------------------------------

class ThemeCustomization(BaseModel):
    primary: str | None = None
    secondary: str | None = None
    accent: str | None = None
    background: str | None = None
    text: str | None = None
    heading: str | None = None
    card: str | None = None
    border: str | None = None
    button: str | None = None


class TypographyCustomization(BaseModel):
    heading_font: str | None = None
    body_font: str | None = None
    font_scale: float = 1.0
    heading_weight: int = 600
    line_height: float = 1.65
    letter_spacing: float = 0.0  # em


class LayoutCustomization(BaseModel):
    section_spacing: float = 2.8  # rem
    container_width: int = 1080
    card_style: str = "elevated"  # elevated | flat | outline | glass
    radius: int | None = None  # px
    shadow: float = 0.5  # 0..1 intensity
    button_style: str = "pill"  # pill | rounded | square
    grid_columns: int = 3
    alignment: str = "left"  # left | center


class BackgroundCustomization(BaseModel):
    type: str = "solid"  # solid | gradient | dots | grid | diagonal
    shapes: bool = True
    hover: bool = True
    animation: str = "subtle"  # none | subtle | full


DEFAULT_SECTION_ORDER = [
    "about", "experience", "projects", "skills",
    "education", "highlights", "certifications", "publications", "awards",
    "volunteer", "leadership", "languages", "interests", "contact",
]


class SectionCustomization(BaseModel):
    hidden: list[str] = Field(default_factory=list)
    order: list[str] = Field(
        default_factory=lambda: list(DEFAULT_SECTION_ORDER))
    titles: dict[str, str] = Field(default_factory=dict)


class HeroCustomization(BaseModel):
    layout: str = "split"  # split | centered | minimal
    alignment: str = "left"  # left | center
    show_monogram: bool = True
    avatar_style: str = "gradient"  # monogram | gradient | ring | blob |
    # sunset | ocean | forest | mono | neon | peach | royal | minimal
    heading_scale: float = 1.0
    show_cta: bool = True
    show_socials: bool = True


class NavCustomization(BaseModel):
    position: str = "top"  # top | sidebar | hidden
    style: str = "default"  # default | minimal | pill
    sticky: bool = True
    show_name: bool = True
    background: str | None = None


class DoodleCustomization(BaseModel):
    enabled: bool = True
    style: str = "subtle"  # subtle | playful | minimal


class Customization(BaseModel):
    theme: ThemeCustomization = Field(default_factory=ThemeCustomization)
    typography: TypographyCustomization = Field(
        default_factory=TypographyCustomization)
    layout: LayoutCustomization = Field(default_factory=LayoutCustomization)
    background: BackgroundCustomization = Field(
        default_factory=BackgroundCustomization)
    sections: SectionCustomization = Field(default_factory=SectionCustomization)
    hero: HeroCustomization = Field(default_factory=HeroCustomization)
    nav: NavCustomization = Field(default_factory=NavCustomization)
    doodles: DoodleCustomization = Field(default_factory=DoodleCustomization)
