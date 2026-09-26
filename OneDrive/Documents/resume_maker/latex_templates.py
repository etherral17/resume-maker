"""
LaTeX template definitions for all 6 resume types
Each template generates complete, editable LaTeX source code
"""

from __future__ import annotations
from typing import Any


def escape_latex(text: str) -> str:
    """Escape special LaTeX characters"""
    if not text:
        return ""
    replacements = {
        "&": "\\&",
        "%": "\\%",
        "$": "\\$",
        "#": "\\#",
        "_": "\\_",
        "{": "\\{",
        "}": "\\}",
        "~": "\\textasciitilde{}",
        "^": "\\textasciicircum{}",
        "\\": "\\textbackslash{}",
    }
    result = text
    for char, replacement in replacements.items():
        result = result.replace(char, replacement)
    return result


def format_bullets(bullets: list, indent: str = "  ") -> str:
    """Format bullet points for LaTeX"""
    lines = []
    for bullet in bullets:
        text = bullet.get("text", "")
        tech = ", ".join(bullet.get("technologies", []))
        if tech:
            text = f"{text} [{tech}]"
        lines.append(f"{indent}\\item {escape_latex(text)}")
    return "\n".join(lines)


class LatexTemplate:
    """Base LaTeX template class"""
    
    def __init__(self, resume: dict):
        self.resume = resume
        self.personal = resume.get("personal", {})
        self.summary = escape_latex(resume.get("summary", ""))
        self.skills = resume.get("skills", [])
        self.experience = resume.get("experience", [])
        self.education = resume.get("education", [])
        self.projects = resume.get("projects", [])
        self.certifications = resume.get("certifications", [])
    
    def render(self) -> str:
        """Override in subclasses"""
        raise NotImplementedError
    
    def get_header_preamble(self) -> str:
        """Common LaTeX preamble"""
        return "\\documentclass[11pt]{article}\n" \
               "\\usepackage[utf8]{inputenc}\n" \
               "\\usepackage[T1]{fontenc}\n" \
               "\\usepackage[margin=0.75in]{geometry}\n" \
               "\\usepackage{enumitem}\n" \
               "\\usepackage{hyperref}\n" \
               "\\usepackage{color}\n" \
               "\\definecolor{darkblue}{RGB}{0, 51, 102}\n" \
               "\\pagestyle{empty}\n" \
               "\\setlist[itemize]{leftmargin=*}\n\n"
    
    def get_personal_header(self) -> str:
        """Format personal information header"""
        name = escape_latex(self.personal.get("name", "Your Name"))
        title = escape_latex(self.personal.get("title", ""))
        email = escape_latex(self.personal.get("email", ""))
        phone = escape_latex(self.personal.get("phone", ""))
        location = escape_latex(self.personal.get("location", ""))
        
        lines = [f"\\textbf{{\\Large {name}}}\\\\"]
        if title:
            lines.append(f"\\textit{{{title}}}\\\\")
        
        contact = []
        if email:
            contact.append(f"\\href{{mailto:{email}}}{{{email}}}")
        if phone:
            contact.append(phone)
        if location:
            contact.append(location)
        
        if contact:
            lines.append(" $\\cdot$ ".join(contact) + "\\\\")
        
        return "\n".join(lines)


class ATSClassicTemplate(LatexTemplate):
    """ATS-friendly, simple, clean LaTeX resume"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\begin{document}\n")
        
        # Header
        lines.append(self.get_personal_header())
        lines.append("\n")
        
        # Summary
        if self.summary:
            lines.append("\\section*{\\textbf{PROFESSIONAL SUMMARY}}\n")
            lines.append(f"{self.summary}\n")
        
        # Skills
        if self.skills:
            lines.append("\\section*{\\textbf{SKILLS}}\n")
            for group in self.skills:
                category = escape_latex(group.get("category", "Skills"))
                items = ", ".join([escape_latex(item) for item in group.get("items", [])])
                lines.append(f"\\textbf{{{category}}}: {items}\\\\\n")
            lines.append("\n")
        
        # Experience
        if self.experience:
            lines.append("\\section*{\\textbf{PROFESSIONAL EXPERIENCE}}\n")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                start = escape_latex(exp.get("start", ""))
                end = escape_latex(exp.get("end", "Present"))
                location = escape_latex(exp.get("location", ""))
                
                lines.append(f"\\textbf{{{title}}} $\\cdot$ {company} \\hfill {start} -- {end}\\\\\n")
                if location:
                    lines.append(f"\\textit{{{location}}}\\\\\n")
                
                if exp.get("bullets"):
                    lines.append("\\begin{itemize}\n")
                    lines.append(format_bullets(exp.get("bullets", [])))
                    lines.append("\n\\end{itemize}\n\n")
        
        # Education
        if self.education:
            lines.append("\\section*{\\textbf{EDUCATION}}\n")
            for edu in self.education:
                institution = escape_latex(edu.get("institution", ""))
                degree = escape_latex(edu.get("degree", ""))
                field = escape_latex(edu.get("field", ""))
                year = escape_latex(edu.get("start", ""))
                
                lines.append(f"\\textbf{{{degree} in {field}}}\n")
                lines.append(f"{institution} \\hfill {year}\\\\\n")
        
        # Projects
        if self.projects:
            lines.append("\\section*{\\textbf{PROJECTS}}\n")
            for project in self.projects:
                name = escape_latex(project.get("name", ""))
                description = escape_latex(project.get("description", ""))
                tech = ", ".join([escape_latex(t) for t in project.get("technologies", [])])
                
                lines.append(f"\\textbf{{{name}}}: {description}\\\\\n")
                if tech:
                    lines.append(f"\\textit{{Technologies: {tech}}}\\\\\n")
        
        # Certifications
        if self.certifications:
            lines.append("\\section*{\\textbf{CERTIFICATIONS}}\n")
            for cert in self.certifications:
                lines.append(f"$\\cdot$ {escape_latex(cert)}\\\\\n")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


class ModernMinimalTemplate(LatexTemplate):
    """Modern, minimalist design with subtle styling"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\renewcommand{\\section}[1]{%\n"
                    "  \\vspace{-2ex}%\n"
                    "  {\\textbf{#1}}\\\\[1ex]%\n"
                    "}\n\n")
        
        lines.append("\\begin{document}\n")
        
        # Header with minimal styling
        name = escape_latex(self.personal.get("name", "Your Name"))
        title = escape_latex(self.personal.get("title", ""))
        lines.append(f"{{\\Large \\textbf{{{name}}}}}\\\\")
        if title:
            lines.append(f"{{\\normalsize {title}}}\\\\[0.5ex]\n")
        
        # Contact info on one line
        contact = []
        if self.personal.get("email"):
            contact.append(f"\\texttt{{{escape_latex(self.personal.get('email'))}}}")
        if self.personal.get("phone"):
            contact.append(escape_latex(self.personal.get("phone")))
        if self.personal.get("linkedin"):
            contact.append(f"\\texttt{{{self.personal.get('linkedin')}}}")
        if self.personal.get("github"):
            contact.append(f"\\texttt{{{self.personal.get('github')}}}")
        
        if contact:
            lines.append(" $|$ ".join(contact) + "\n\n")
        
        # Summary
        if self.summary:
            lines.append("\\section{SUMMARY}\n")
            lines.append(f"{self.summary}\\\\[1ex]\n")
        
        # Skills
        if self.skills:
            lines.append("\\section{SKILLS}\n")
            for group in self.skills:
                category = escape_latex(group.get("category", "Skills"))
                items = ", ".join([escape_latex(item) for item in group.get("items", [])])
                lines.append(f"\\textbf{{{category}:}} {items}\\\\")
            lines.append("\n")
        
        # Experience
        if self.experience:
            lines.append("\\section{EXPERIENCE}\n")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                dates = f"{escape_latex(exp.get('start', ''))} -- {escape_latex(exp.get('end', 'Present'))}"
                
                lines.append(f"\\textbf{{{title}}} @ {company} \\hfill \\textit{{{dates}}}\\\\")
                
                if exp.get("bullets"):
                    lines.append("\\begin{itemize}[nosep]")
                    for bullet in exp.get("bullets", []):
                        text = escape_latex(bullet.get("text", ""))
                        lines.append(f"  \\item {text}")
                    lines.append("\\end{itemize}\n")
        
        # Education
        if self.education:
            lines.append("\\section{EDUCATION}\n")
            for edu in self.education:
                degree = escape_latex(edu.get("degree", ""))
                field = escape_latex(edu.get("field", ""))
                institution = escape_latex(edu.get("institution", ""))
                year = escape_latex(edu.get("start", ""))
                
                lines.append(f"\\textbf{{{degree} in {field}}} \\hfill {year}\\\\")
                lines.append(f"{institution}\n")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


class TechnicalStackTemplate(LatexTemplate):
    """Tech-heavy with emphasis on technologies and metrics"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\begin{document}\n")
        
        # Header
        name = escape_latex(self.personal.get("name", "Your Name"))
        title = escape_latex(self.personal.get("title", ""))
        lines.append(f"{{\\Large \\textbf{{{name}}}}} $|$ {title}\\\\[1ex]\n")
        
        # Quick contact
        email = self.personal.get("email", "")
        github = self.personal.get("github", "")
        linkedin = self.personal.get("linkedin", "")
        
        if email:
            lines.append(f"Email: \\texttt{{{email}}} ")
        if github:
            lines.append(f"| GitHub: {github} ")
        if linkedin:
            lines.append(f"| LinkedIn: {linkedin}")
        lines.append("\n\n")
        
        # Summary
        if self.summary:
            lines.append(f"{self.summary}\\\\[1ex]\n")
        
        # Technical Skills (emphasized)
        if self.skills:
            lines.append("\\section*{\\textcolor{darkblue}{\\textbf{TECHNICAL SKILLS}}}\n")
            for group in self.skills:
                category = escape_latex(group.get("category", ""))
                items = group.get("items", [])
                lines.append(f"\\textbf{{{category}:}} ")
                lines.append(", ".join([escape_latex(item) for item in items]))
                lines.append("\\\\")
            lines.append("\n")
        
        # Experience with tech-focus
        if self.experience:
            lines.append("\\section*{\\textcolor{darkblue}{\\textbf{EXPERIENCE}}}\n")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                dates = f"{escape_latex(exp.get('start', ''))} -- {escape_latex(exp.get('end', 'Present'))}"
                
                lines.append(f"\\textbf{{{title}}} | {company} \\hfill {dates}\\\\")
                
                if exp.get("bullets"):
                    lines.append("\\begin{itemize}[leftmargin=2em]")
                    for bullet in exp.get("bullets", []):
                        text = escape_latex(bullet.get("text", ""))
                        tech = bullet.get("technologies", [])
                        if tech:
                            tech_str = " [" + ", ".join([escape_latex(t) for t in tech]) + "]"
                            lines.append(f"  \\item {text} \\textit{{{tech_str}}}")
                        else:
                            lines.append(f"  \\item {text}")
                    lines.append("\\end{itemize}\n")
        
        # Projects as prominent section
        if self.projects:
            lines.append("\\section*{\\textcolor{darkblue}{\\textbf{PROJECTS}}}\n")
            for project in self.projects:
                name = escape_latex(project.get("name", ""))
                description = escape_latex(project.get("description", ""))
                tech = ", ".join([escape_latex(t) for t in project.get("technologies", [])])
                
                lines.append(f"\\textbf{{{name}}} -- {description}\\\\")
                if tech:
                    lines.append(f"\\textit{{Tech: {tech}}}\\\\")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


class ResearchCVTemplate(LatexTemplate):
    """Academic research CV format"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\begin{document}\n")
        
        # Header
        name = escape_latex(self.personal.get("name", "Your Name"))
        title = escape_latex(self.personal.get("title", ""))
        lines.append(f"\\noindent {{\\Large \\textbf{{{name}}}}}\\\\")
        if title:
            lines.append(f"{{\\textit{{{title}}}}}\\\\[0.5ex]\n")
        
        # Contact info
        contact_parts = []
        if self.personal.get("email"):
            contact_parts.append(f"Email: {escape_latex(self.personal.get('email'))}")
        if self.personal.get("phone"):
            contact_parts.append(f"Phone: {escape_latex(self.personal.get('phone'))}")
        if self.personal.get("website"):
            contact_parts.append(f"Web: {self.personal.get('website')}")
        
        lines.append(" $\\cdot$ ".join(contact_parts) + "\n\n")
        
        # Research Interests / Summary
        if self.summary:
            lines.append("\\section*{Research Interests}\n")
            lines.append(f"{self.summary}\\\\[1ex]\n")
        
        # Education (prioritized in academic CV)
        if self.education:
            lines.append("\\section*{Education}\n")
            for edu in self.education:
                degree = escape_latex(edu.get("degree", ""))
                field = escape_latex(edu.get("field", ""))
                institution = escape_latex(edu.get("institution", ""))
                year = escape_latex(edu.get("start", ""))
                
                lines.append(f"\\textbf{{{degree} in {field}}} \\hfill {year}\\\\\n")
                lines.append(f"{institution}\\\\\n")
            lines.append("\n")
        
        # Academic Position / Experience
        if self.experience:
            lines.append("\\section*{Academic Positions}\n")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                dates = f"{escape_latex(exp.get('start', ''))} -- {escape_latex(exp.get('end', 'Present'))}"
                
                lines.append(f"\\textbf{{{title}}}, {company} \\hfill {dates}\\\\")
        
        # Publications
        if self.resume.get("publications"):
            lines.append("\\section*{Publications}\n")
            for pub in self.resume.get("publications", []):
                lines.append(f"\\item {escape_latex(pub)}\\\\\n")
            lines.append("\n")
        
        # Research Projects
        if self.projects:
            lines.append("\\section*{Research Projects}\n")
            for project in self.projects:
                name = escape_latex(project.get("name", ""))
                description = escape_latex(project.get("description", ""))
                lines.append(f"\\textbf{{{name}}} -- {description}\\\\\n")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


class AcademicProfileTemplate(LatexTemplate):
    """Academic profile / faculty CV format"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\begin{document}\n")
        
        # Header
        name = escape_latex(self.personal.get("name", "Your Name"))
        title = escape_latex(self.personal.get("title", ""))
        
        lines.append(f"\\centerline{{\\Large \\textbf{{{name}}}}}\n")
        lines.append(f"\\centerline{{\\textit{{{title}}}}}\\\\[1ex]\n")
        
        # Contact centered
        contact = []
        if self.personal.get("email"):
            contact.append(escape_latex(self.personal.get("email")))
        if self.personal.get("phone"):
            contact.append(escape_latex(self.personal.get("phone")))
        if self.personal.get("location"):
            contact.append(escape_latex(self.personal.get("location")))
        
        if contact:
            lines.append(f"\\centerline{{{' $\\cdot$ '.join(contact)}}}\\\\[1ex]\n")
        
        # Profile Summary
        if self.summary:
            lines.append("\\section*{Professional Profile}\n")
            lines.append(f"{self.summary}\\\\[1ex]\n")
        
        # Education
        if self.education:
            lines.append("\\section*{Education}\n")
            for edu in self.education:
                degree = escape_latex(edu.get("degree", ""))
                field = escape_latex(edu.get("field", ""))
                institution = escape_latex(edu.get("institution", ""))
                year = escape_latex(edu.get("start", ""))
                
                lines.append(f"\\textbf{{{degree} in {field}}}, {institution} ({year})\\\\\n")
        
        # Expertise
        if self.skills:
            lines.append("\\section*{Areas of Expertise}\n")
            for group in self.skills:
                category = escape_latex(group.get("category", ""))
                items = ", ".join([escape_latex(item) for item in group.get("items", [])])
                lines.append(f"\\textbf{{{category}:}} {items}\\\\\n")
            lines.append("\n")
        
        # Academic Experience
        if self.experience:
            lines.append("\\section*{Academic Experience}\n")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                dates = f"{escape_latex(exp.get('start', ''))} -- {escape_latex(exp.get('end', 'Present'))}"
                
                lines.append(f"\\textbf{{{title}}}, {company} ({dates})\\\\\n")
                if exp.get("bullets"):
                    lines.append("\\begin{itemize}\n")
                    for bullet in exp.get("bullets", [])[:3]:
                        text = escape_latex(bullet.get("text", ""))
                        lines.append(f"  \\item {text}\n")
                    lines.append("\\end{itemize}\n")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


class ExecutiveTemplate(LatexTemplate):
    """Executive and leadership focused resume"""
    
    def render(self) -> str:
        lines = [self.get_header_preamble()]
        lines.append("\\begin{document}\n")
        
        # Sophisticated header
        name = escape_latex(self.personal.get("name", "Your Name"))
        lines.append(f"{{\\LARGE \\textcolor{{darkblue}}{{\\textbf{{{name}}}}}}}\\\\[0.5ex]\n")
        
        title = escape_latex(self.personal.get("title", ""))
        if title:
            lines.append(f"{{\\Large \\textit{{{title}}}}}\\\\[1ex]\n")
        
        # Refined contact
        email = self.personal.get("email", "")
        phone = self.personal.get("phone", "")
        location = self.personal.get("location", "")
        
        if email or phone or location:
            lines.append("\\noindent ")
            contact = []
            if email:
                contact.append(f"\\href{{mailto:{email}}}{{{email}}}")
            if phone:
                contact.append(escape_latex(phone))
            if location:
                contact.append(escape_latex(location))
            lines.append(" $\\cdot$ ".join(contact))
            lines.append("\\\\[1ex]\n")
        
        # Executive Summary
        if self.summary:
            lines.append("\\noindent \\textbf{\\textcolor{darkblue}{EXECUTIVE PROFILE}}\\\\")
            lines.append(f"{self.summary}\\\\[1ex]\n")
        
        # Leadership Experience (highlighted)
        if self.experience:
            lines.append("\\noindent \\textbf{\\textcolor{darkblue}{PROFESSIONAL EXPERIENCE}}\\\\")
            for exp in self.experience:
                title = escape_latex(exp.get("title", ""))
                company = escape_latex(exp.get("company", ""))
                dates = f"{escape_latex(exp.get('start', ''))} -- {escape_latex(exp.get('end', 'Present'))}"
                
                lines.append(f"\\noindent \\textbf{{{title}}} | {company} \\hfill \\textit{{{dates}}}\\\\")
                
                if exp.get("bullets"):
                    lines.append("\\begin{itemize}[leftmargin=1.5em]")
                    for bullet in exp.get("bullets", []):
                        text = escape_latex(bullet.get("text", ""))
                        lines.append(f"  \\item {text}")
                    lines.append("\\end{itemize}\n")
        
        # Key Competencies
        if self.skills:
            lines.append("\\noindent \\textbf{\\textcolor{darkblue}{COMPETENCIES}}\\\\")
            for group in self.skills:
                category = escape_latex(group.get("category", ""))
                items = ", ".join([escape_latex(item) for item in group.get("items", [])])
                lines.append(f"\\textbf{{{category}:}} {items}\\\\")
            lines.append("\n")
        
        # Education
        if self.education:
            lines.append("\\noindent \\textbf{\\textcolor{darkblue}{EDUCATION}}\\\\")
            for edu in self.education:
                degree = escape_latex(edu.get("degree", ""))
                field = escape_latex(edu.get("field", ""))
                institution = escape_latex(edu.get("institution", ""))
                year = escape_latex(edu.get("start", ""))
                
                lines.append(f"\\textbf{{{degree} in {field}}}, {institution} -- {year}\\\\")
        
        lines.append("\n\\end{document}")
        return "\n".join(lines)


# Template mapping
LATEX_TEMPLATES = {
    "ATS Classic": ATSClassicTemplate,
    "Modern Minimal": ModernMinimalTemplate,
    "Technical Stack": TechnicalStackTemplate,
    "Research CV": ResearchCVTemplate,
    "Academic Profile": AcademicProfileTemplate,
    "Executive": ExecutiveTemplate,
}


def get_latex_for_template(resume: dict, template_name: str) -> str:
    """Generate LaTeX code for a specific template"""
    template_class = LATEX_TEMPLATES.get(template_name, ATSClassicTemplate)
    return template_class(resume).render()
