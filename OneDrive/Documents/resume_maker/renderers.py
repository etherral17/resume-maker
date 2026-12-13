from __future__ import annotations

import io
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, ListFlowable, ListItem, KeepTogether

from latex_templates import get_latex_for_template


def build_template_summary(resume: dict, template: str) -> str:
    personal = resume.get("personal", {})
    name = personal.get("name", "Your Name")
    title = personal.get("title", "Your Title")

    lines = [
        f"# {name}",
        f"## {title}",
        "",
        f"Email: {personal.get('email', '')}",
        f"Phone: {personal.get('phone', '')}",
        f"Location: {personal.get('location', '')}",
        f"Website: {personal.get('website', '')}",
        f"LinkedIn: {personal.get('linkedin', '')}",
        f"GitHub: {personal.get('github', '')}",
        "",
        "## Summary",
        resume.get("summary", ""),
    ]

    lines.extend(["", "## Skills"])
    for skill_group in resume.get("skills", []):
        group = skill_group.get("category", "Skills")
        items = ", ".join(skill_group.get("items", []))
        lines.append(f"- {group}: {items}")

    lines.extend(["", "## Experience"])
    for exp in resume.get("experience", []):
        lines.append(f"- {exp.get('title', '')} @ {exp.get('company', '')} ({exp.get('start', '')} - {exp.get('end', '')})")
        for bullet in exp.get("bullets", []):
            technologies = ", ".join(bullet.get("technologies", []))
            suffix = f" [{technologies}]" if technologies else ""
            lines.append(f"  - {bullet.get('text', '')}{suffix}")

    lines.extend(["", "## Projects"])
    for project in resume.get("projects", []):
        tech = ", ".join(project.get("technologies", []))
        lines.append(f"- {project.get('name', '')}")
        lines.append(f"  {project.get('description', '')}")
        if tech:
            lines.append(f"  Technologies: {tech}")

    return "\n".join(lines)


def generate_latex_resume(resume: dict, template: str = "ATS Classic") -> str:
    """Generate LaTeX resume code using template system"""
    return get_latex_for_template(resume, template)


def render_pdf_bytes(resume: dict, template: str = "ATS Classic") -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=0.65 * inch, rightMargin=0.65 * inch, topMargin=0.7 * inch, bottomMargin=0.7 * inch)
    styles = {
        "title": ParagraphStyle(name="Title", fontName="Helvetica-Bold", fontSize=22, leading=24, spaceAfter=8),
        "heading": ParagraphStyle(name="Heading", fontName="Helvetica-Bold", fontSize=13, leading=15, spaceAfter=5, textColor=colors.HexColor("#1f2937")),
        "body": ParagraphStyle(name="Body", fontName="Helvetica", fontSize=10, leading=12, spaceAfter=4),
        "small": ParagraphStyle(name="Small", fontName="Helvetica", fontSize=9, leading=11, spaceAfter=3),
    }

    personal = resume.get("personal", {}) if isinstance(resume.get("personal", {}), dict) else {}
    story = []
    story.append(Paragraph(f"<b>{_pdf_text(personal.get('name', 'Your Name'))}</b>", styles["title"]))
    story.append(Paragraph(f"<i>{_pdf_text(personal.get('title', 'Your Title'))}</i>", styles["small"]))
    contact = " | ".join(_pdf_text(v) for v in [personal.get("email", ""), personal.get("phone", ""), personal.get("location", "")] if v)
    if contact:
        story.append(Paragraph(contact, styles["small"]))

    story.append(Spacer(1, 0.12 * inch))
    if resume.get("summary"):
        story.append(Paragraph("<b>Summary</b>", styles["heading"]))
        story.append(Paragraph(_pdf_text(resume.get("summary", "")), styles["body"]))

    if resume.get("skills"):
        story.append(Paragraph("<b>Skills</b>", styles["heading"]))
        for group in resume.get("skills", []):
            if not isinstance(group, dict):
                continue
            items = ", ".join(_pdf_text(item) for item in group.get("items", []) if item)
            story.append(Paragraph(f"<b>{_pdf_text(group.get('category', 'Skills'))}</b>: {items}", styles["body"]))

    if resume.get("experience"):
        story.append(Paragraph("<b>Experience</b>", styles["heading"]))
        for exp in resume.get("experience", []):
            if not isinstance(exp, dict):
                continue
            dates = " - ".join(_pdf_text(v) for v in [exp.get("start", ""), exp.get("end", "")] if v)
            story.append(Paragraph(f"<b>{_pdf_text(exp.get('title', ''))}</b> - {_pdf_text(exp.get('company', ''))}{' | ' + dates if dates else ''}", styles["body"]))
            if exp.get("location"):
                story.append(Paragraph(_pdf_text(exp.get("location", "")), styles["small"]))
            bullet_items = []
            for bullet in exp.get("bullets", []) if isinstance(exp.get("bullets", []), list) else []:
                text = bullet.get("text", "") if isinstance(bullet, dict) else bullet
                technologies = bullet.get("technologies", []) if isinstance(bullet, dict) else []
                technology_text = ", ".join(_pdf_text(item) for item in technologies if item)
                escaped_text = _pdf_text(text)
                if technology_text:
                    escaped_text = f"{escaped_text} [{technology_text}]"
                bullet_items.append(ListItem(Paragraph(escaped_text, styles["body"])))
            if bullet_items:
                story.append(ListFlowable(bullet_items, bulletType="bullet", leftIndent=18, bulletIndent=12, spaceBefore=4, spaceAfter=4))

    if resume.get("projects"):
        story.append(Paragraph("<b>Projects</b>", styles["heading"]))
        for project in resume.get("projects", []):
            if not isinstance(project, dict):
                continue
            story.append(Paragraph(f"<b>{_pdf_text(project.get('name', ''))}</b>", styles["body"]))
            if project.get("description"):
                story.append(Paragraph(_pdf_text(project.get("description", "")), styles["body"]))
            if project.get("technologies"):
                story.append(Paragraph(f"Technologies: {_pdf_text(', '.join(str(v) for v in project['technologies']))}", styles["small"]))

    if resume.get("education"):
        story.append(Paragraph("<b>Education</b>", styles["heading"]))
        for education in resume.get("education", []):
            if not isinstance(education, dict):
                continue
            institution = education.get("institution") or education.get("school") or ""
            degree = education.get("degree") or ""
            field = education.get("field") or ""
            dates = " - ".join(_pdf_text(v) for v in [education.get("start", ""), education.get("end", "")] if v)
            degree_field = ", ".join(_pdf_text(v) for v in [degree, field] if v)
            story.append(Paragraph(f"<b>{_pdf_text(institution)}</b>{' - ' + degree_field if degree_field else ''}{' | ' + dates if dates else ''}", styles["body"]))

    certifications = [str(v) for v in resume.get("certifications", []) if v]
    if certifications:
        story.append(Paragraph("<b>Certifications</b>", styles["heading"]))
        story.append(Paragraph(_pdf_text(", ".join(certifications)), styles["body"]))

    languages = [str(v) for v in resume.get("languages", []) if v]
    if languages:
        story.append(Paragraph("<b>Languages</b>", styles["heading"]))
        story.append(Paragraph(_pdf_text(", ".join(languages)), styles["body"]))

    doc.build(story)
    return buffer.getvalue()


def _pdf_text(value: Any) -> str:
    return escape(str(value or ""))
