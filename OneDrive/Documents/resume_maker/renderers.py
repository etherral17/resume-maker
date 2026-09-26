from __future__ import annotations

import io
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, ListFlowable, ListItem, KeepTogether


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


def generate_latex_resume(resume: dict, template: str = "ats_classic") -> str:
    personal = resume.get("personal", {})
    summary = resume.get("summary", "")
    name = personal.get("name", "Your Name")
    title = personal.get("title", "Your Title")

    lines = [
        "\\documentclass[11pt]{article}",
        "\\usepackage[margin=0.75in]{geometry}",
        "\\usepackage{enumitem}",
        "\\usepackage{hyperref}",
        "\\usepackage[T1]{fontenc}",
        "\\usepackage[utf8]{inputenc}",
        "\\pagestyle{empty}",
        "\\begin{document}",
        "\\section*{\\textbf{" + name + "}}",
        f"\\textit{{{title}}}\\\\",
        f"{personal.get('email', '')} | {personal.get('phone', '')} | {personal.get('location', '')}\\\\",
        f"\\href{{{personal.get('website', '')}}}{{website}} | \\href{{{personal.get('linkedin', '')}}}{{linkedin}} | \\href{{{personal.get('github', '')}}}{{github}}",
        "",
        "\\section*{Summary}",
        summary,
    ]

    lines.append("\\section*{Skills}")
    for skill_group in resume.get("skills", []):
        items = ", ".join(skill_group.get("items", []))
        lines.append(f"\\textbf{{{skill_group.get('category', 'Skills')}}}: {items}\\\\")

    lines.append("\\section*{Experience}")
    for exp in resume.get("experience", []):
        lines.append(f"\\textbf{{{exp.get('title', '')}}} -- {exp.get('company', '')} \\hfill {exp.get('start', '')} - {exp.get('end', '')}\\\\")
        lines.append(f"\\textit{{{exp.get('location', '')}}}\\\\")
        for bullet in exp.get("bullets", []):
            lines.append(f"\\begin{{itemize}}[leftmargin=*]")
            lines.append(f"\\item {bullet.get('text', '')}")
            lines.append("\\end{itemize}")
    
    lines.append("\\section*{Projects}")
    for project in resume.get("projects", []):
        lines.append(f"\\textbf{{{project.get('name', '')}}}: {project.get('description', '')}\\\\")
        if project.get("technologies"):
            lines.append(f"Technologies: {', '.join(project.get('technologies', []))}\\\\")

    lines.extend(["\\end{document}"])
    return "\n".join(lines)


def render_pdf_bytes(resume: dict, template: str = "ats_classic") -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=0.65 * inch, rightMargin=0.65 * inch, topMargin=0.7 * inch, bottomMargin=0.7 * inch)
    styles = {
        "title": ParagraphStyle(name="Title", fontName="Helvetica-Bold", fontSize=22, leading=24, spaceAfter=8),
        "heading": ParagraphStyle(name="Heading", fontName="Helvetica-Bold", fontSize=13, leading=15, spaceAfter=5, textColor=colors.HexColor("#1f2937")),
        "body": ParagraphStyle(name="Body", fontName="Helvetica", fontSize=10, leading=12, spaceAfter=4),
        "small": ParagraphStyle(name="Small", fontName="Helvetica", fontSize=9, leading=11, spaceAfter=3),
    }

    personal = resume.get("personal", {})
    story = []
    story.append(Paragraph(f"<b>{personal.get('name', 'Your Name')}</b>", styles["title"]))
    story.append(Paragraph(f"<i>{personal.get('title', 'Your Title')}</i>", styles["small"]))
    story.append(Paragraph(f"{personal.get('email', '')} | {personal.get('phone', '')} | {personal.get('location', '')}", styles["small"]))

    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("<b>Summary</b>", styles["heading"]))
    story.append(Paragraph(resume.get("summary", ""), styles["body"]))

    story.append(Paragraph("<b>Skills</b>", styles["heading"]))
    for group in resume.get("skills", []):
        items = ", ".join(group.get("items", []))
        story.append(Paragraph(f"<b>{group.get('category', 'Skills')}</b>: {items}", styles["body"]))

    story.append(Paragraph("<b>Experience</b>", styles["heading"]))
    for exp in resume.get("experience", []):
        story.append(Paragraph(f"<b>{exp.get('title', '')}</b> — {exp.get('company', '')} | {exp.get('start', '')} - {exp.get('end', '')}", styles["body"]))
        story.append(Paragraph(f"{exp.get('location', '')}", styles["small"]))
        bullet_items = []
        for bullet in exp.get("bullets", []):
            technology_text = ", ".join(bullet.get("technologies", []))
            text = bullet.get("text", "")
            if technology_text:
                text = f"{text} [{technology_text}]"
            bullet_items.append(ListItem(Paragraph(text, styles["body"])))
        story.append(ListFlowable(bullet_items, bulletType='bullet', leftIndent=18, bulletIndent=12, spaceBefore=4, spaceAfter=4))

    story.append(Paragraph("<b>Projects</b>", styles["heading"]))
    for project in resume.get("projects", []):
        story.append(Paragraph(f"<b>{project.get('name', '')}</b>", styles["body"]))
        story.append(Paragraph(project.get("description", ""), styles["body"]))
        if project.get("technologies"):
            story.append(Paragraph(f"Technologies: {', '.join(project.get('technologies', []))}", styles["small"]))

    doc.build(story)
    return buffer.getvalue()
