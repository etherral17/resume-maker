"""
Resume State Manager
Handles automatic population and synchronization of resume fields with Streamlit UI
"""

from __future__ import annotations
from typing import Any, Callable
import streamlit as st


class ResumeStateManager:
    """
    Manages two-way binding between resume data and Streamlit session state
    Ensures all fields auto-populate from parsed data and stay synchronized
    """
    
    def __init__(self):
        self.ensure_session_state()
    
    @staticmethod
    def ensure_session_state():
        """Initialize all required session state variables"""
        if "resume" not in st.session_state:
            from resume_schema import sample_resume
            st.session_state.resume = sample_resume()
        
        if "template" not in st.session_state:
            st.session_state.template = "ATS Classic"
        
        if "imported_resume" not in st.session_state:
            st.session_state.imported_resume = {}
        
        if "selected_import_choice" not in st.session_state:
            st.session_state.selected_import_choice = "heuristic"
        
        if "resume_id" not in st.session_state:
            st.session_state.resume_id = None
        
        # Form state tracking
        if "form_submitted" not in st.session_state:
            st.session_state.form_submitted = False
    
    @staticmethod
    def load_resume(resume_data: dict) -> None:
        """Load resume data into session state and trigger UI refresh"""
        if resume_data:
            st.session_state.resume = resume_data
            st.session_state.form_submitted = True
            st.rerun()
    
    @staticmethod
    def sync_field(path: str, value: Any) -> None:
        """
        Sync a single field to session state
        
        Args:
            path: Dot-notation path (e.g. 'personal.name', 'experience.0.title')
            value: Value to set
        """
        parts = path.split(".")
        current = st.session_state.resume
        
        # Navigate to parent
        for part in parts[:-1]:
            if part.isdigit():
                current = current[int(part)]
            else:
                current = current.setdefault(part, {})
        
        # Set final value
        if parts[-1].isdigit():
            current[int(parts[-1])] = value
        else:
            current[parts[-1]] = value
    
    @staticmethod
    def get_field(path: str, default: Any = None) -> Any:
        """
        Get field value from resume
        
        Args:
            path: Dot-notation path (e.g. 'personal.name')
            default: Default value if not found
        
        Returns:
            Field value or default
        """
        parts = path.split(".")
        current = st.session_state.resume
        
        for part in parts:
            if part.isdigit():
                try:
                    current = current[int(part)]
                except (IndexError, KeyError, TypeError):
                    return default
            else:
                if isinstance(current, dict):
                    current = current.get(part, default)
                else:
                    return default
        
        return current if current != st.session_state.resume else default
    
    @staticmethod
    def create_input_field(
        label: str,
        path: str,
        field_type: str = "text_input",
        **kwargs
    ) -> Any:
        """
        Create a Streamlit input field that auto-syncs with resume data
        
        Args:
            label: Field label
            path: Path in resume dict (e.g., 'personal.name')
            field_type: Type of Streamlit widget ('text_input', 'text_area', 'number_input', etc.)
            **kwargs: Additional arguments to pass to Streamlit widget
        
        Returns:
            Updated value
        """
        current_value = ResumeStateManager.get_field(path, "")
        
        widget_func = getattr(st, field_type)
        new_value = widget_func(
            label,
            value=current_value,
            key=f"field_{path}",
            on_change=lambda: ResumeStateManager.sync_field(path, st.session_state[f"field_{path}"]),
            **kwargs
        )
        
        return new_value
    
    @staticmethod
    def populate_personal_info(resume: dict) -> dict:
        """Auto-populate personal information section"""
        personal = resume.get("personal", {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            personal["name"] = st.text_input(
                "Full Name",
                value=personal.get("name", ""),
                key="personal_name"
            )
            personal["title"] = st.text_input(
                "Professional Title",
                value=personal.get("title", ""),
                key="personal_title"
            )
            personal["email"] = st.text_input(
                "Email",
                value=personal.get("email", ""),
                key="personal_email"
            )
            personal["phone"] = st.text_input(
                "Phone",
                value=personal.get("phone", ""),
                key="personal_phone"
            )
        
        with col2:
            personal["location"] = st.text_input(
                "Location",
                value=personal.get("location", ""),
                key="personal_location"
            )
            personal["website"] = st.text_input(
                "Portfolio Website",
                value=personal.get("website", ""),
                key="personal_website"
            )
            personal["linkedin"] = st.text_input(
                "LinkedIn URL",
                value=personal.get("linkedin", ""),
                key="personal_linkedin"
            )
            personal["github"] = st.text_input(
                "GitHub URL",
                value=personal.get("github", ""),
                key="personal_github"
            )
        
        resume["personal"] = personal
        
        # Summary
        resume["summary"] = st.text_area(
            "Professional Summary",
            value=resume.get("summary", ""),
            height=120,
            key="personal_summary"
        )
        
        return resume
    
    @staticmethod
    def populate_experience(resume: dict) -> dict:
        """Auto-populate and manage experience section"""
        if st.button("➕ Add Experience", use_container_width=True, key="add_exp_btn"):
            resume.setdefault("experience", []).append({
                "company": "Company Name",
                "title": "Job Title",
                "location": "Location",
                "start": "2024-01",
                "end": "Present",
                "bullets": [{"text": "Achievement description", "technologies": []}],
            })
            st.rerun()
        
        experience = resume.get("experience", [])
        
        if experience:
            experience = st.data_editor(
                experience,
                num_rows="dynamic",
                use_container_width=True,
                key="experience_editor",
                column_config={
                    "company": st.column_config.TextColumn("Company", width="medium"),
                    "title": st.column_config.TextColumn("Job Title", width="medium"),
                    "location": st.column_config.TextColumn("Location", width="small"),
                    "start": st.column_config.TextColumn("Start Date", width="small"),
                    "end": st.column_config.TextColumn("End Date", width="small"),
                    "bullets": st.column_config.Column("Achievements", width="large"),
                },
            )
            resume["experience"] = experience
        else:
            st.info("No experience added yet. Click 'Add Experience' to get started.")
        
        return resume
    
    @staticmethod
    def populate_skills(resume: dict) -> dict:
        """Auto-populate and manage skills section"""
        if st.button("➕ Add Skill Group", use_container_width=True, key="add_skill_btn"):
            resume.setdefault("skills", []).append({
                "category": "Category",
                "items": ["Skill 1", "Skill 2"]
            })
            st.rerun()
        
        skills = resume.get("skills", [])
        
        if skills:
            skills = st.data_editor(
                skills,
                num_rows="dynamic",
                use_container_width=True,
                key="skills_editor",
                column_config={
                    "category": st.column_config.TextColumn("Category", width="medium"),
                    "items": st.column_config.Column("Skills", width="large"),
                },
            )
            resume["skills"] = skills
        else:
            st.info("No skills added yet. Click 'Add Skill Group' to start.")
        
        return resume
    
    @staticmethod
    def populate_projects(resume: dict) -> dict:
        """Auto-populate and manage projects section"""
        if st.button("➕ Add Project", use_container_width=True, key="add_proj_btn"):
            resume.setdefault("projects", []).append({
                "name": "Project Name",
                "description": "Project description",
                "technologies": ["Tech 1", "Tech 2"],
            })
            st.rerun()
        
        projects = resume.get("projects", [])
        
        if projects:
            projects = st.data_editor(
                projects,
                num_rows="dynamic",
                use_container_width=True,
                key="projects_editor",
                column_config={
                    "name": st.column_config.TextColumn("Project Name", width="medium"),
                    "description": st.column_config.TextColumn("Description", width="large"),
                    "technologies": st.column_config.Column("Technologies", width="medium"),
                },
            )
            resume["projects"] = projects
        else:
            st.info("No projects added yet. Click 'Add Project' to get started.")
        
        return resume
    
    @staticmethod
    def populate_education(resume: dict) -> dict:
        """Auto-populate and manage education section"""
        if st.button("➕ Add Education", use_container_width=True, key="add_edu_btn"):
            resume.setdefault("education", []).append({
                "institution": "University Name",
                "degree": "Degree",
                "field": "Field of Study",
                "start": "2020",
                "end": "2024",
            })
            st.rerun()
        
        education = resume.get("education", [])
        
        if education:
            education = st.data_editor(
                education,
                num_rows="dynamic",
                use_container_width=True,
                key="education_editor",
                column_config={
                    "institution": st.column_config.TextColumn("Institution", width="medium"),
                    "degree": st.column_config.TextColumn("Degree", width="medium"),
                    "field": st.column_config.TextColumn("Field of Study", width="medium"),
                    "start": st.column_config.TextColumn("Start Year", width="small"),
                    "end": st.column_config.TextColumn("End Year", width="small"),
                },
            )
            resume["education"] = education
        else:
            st.info("No education added yet. Click 'Add Education' to get started.")
        
        return resume
    
    @staticmethod
    def sync_all_changes(resume: dict) -> None:
        """Sync all changes back to session state"""
        st.session_state.resume = resume


# Convenience functions
def get_resume() -> dict:
    """Get current resume from session state"""
    manager = ResumeStateManager()
    return st.session_state.resume


def update_resume(resume: dict) -> None:
    """Update resume in session state"""
    st.session_state.resume = resume


def populate_resume_fields(resume: dict, section: str) -> dict:
    """
    Populate specific resume section in UI
    
    Args:
        resume: Resume dictionary
        section: Section name ('personal', 'experience', 'skills', 'projects', 'education')
    
    Returns:
        Updated resume dictionary
    """
    manager = ResumeStateManager()
    
    section_handlers = {
        "personal": manager.populate_personal_info,
        "experience": manager.populate_experience,
        "skills": manager.populate_skills,
        "projects": manager.populate_projects,
        "education": manager.populate_education,
    }
    
    handler = section_handlers.get(section)
    if handler:
        return handler(resume)
    
    return resume
