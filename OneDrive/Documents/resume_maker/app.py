from __future__ import annotations

import json

import streamlit as st
import yaml

from ai_optimizer import improve_bullet, optimize_summary
from jd_matcher import compare_resume_to_job
from latex_editor import compare_templates, show_latex_editor, show_latex_snippets, show_latex_validation
from renderers import build_template_summary, generate_latex_resume, render_pdf_bytes
from resume_parser import parse_multiple_resumes
from resume_schema import sample_resume
from storage import (
    delete_resume,
    export_resume_as_json,
    get_resume_count,
    init_db,
    list_resumes,
    load_resume,
    save_resume,
    search_resumes,
    tag_resume,
    update_resume,
)
from templates_catalog import TEMPLATE_CATALOG

st.set_page_config(page_title="Resume Engineering Platform", page_icon="📄", layout="wide")

TEMPLATE_MAP = list(TEMPLATE_CATALOG.keys())
init_db()


@st.cache_data
def get_sample_resume() -> dict:
    return sample_resume()


if "resume" not in st.session_state:
    st.session_state.resume = get_sample_resume()

if "template" not in st.session_state:
    st.session_state.template = "ATS Classic"

if "imported_resume" not in st.session_state:
    st.session_state.imported_resume = {}

if "selected_import_choice" not in st.session_state:
    st.session_state.selected_import_choice = "heuristic"

if "resume_id" not in st.session_state:
    st.session_state.resume_id = None

st.title("📄 Resume Engineering Platform")
st.caption("Build, optimize, and manage professional resumes with AI-powered extraction")

with st.sidebar:
    st.header("⚙️ Workspace")
    
    col_a, col_b = st.columns(2)
    with col_a:
        if st.session_state.resume_id:
            st.metric("Resume ID", st.session_state.resume_id)
    with col_b:
        total = get_resume_count()
        st.metric("Saved", total)
    
    st.divider()
    
    st.session_state.template = st.selectbox("Template", TEMPLATE_MAP, key="template_select")
    if TEMPLATE_CATALOG.get(st.session_state.template):
        metadata = TEMPLATE_CATALOG[st.session_state.template]
        st.caption(f"👥 {metadata['family'].title()} · {metadata['audience'].title()}")
    
    st.divider()
    
    current_pdf = render_pdf_bytes(st.session_state.resume, st.session_state.template)
    current_name = st.session_state.resume.get("personal", {}).get("name", "resume") or "resume"
    st.download_button(
        "Download PDF",
        current_pdf,
        file_name=f"{current_name}.pdf",
        mime="application/pdf",
        width="stretch",
        icon=":material/download:",
    )

    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save", width="stretch"):
            resume_id = save_resume(st.session_state.resume, st.session_state.template)
            st.session_state.resume_id = resume_id
            st.success(f"✅ Saved (ID: {resume_id})")
    
    with col2:
        if st.button("🔄 New", width="stretch"):
            st.session_state.resume = get_sample_resume()
            st.session_state.resume_id = None
            st.info("Started new resume")
    
    st.divider()
    
    with st.expander("📚 Resume History", expanded=False):
        search_term = st.text_input("🔍 Search", key="search_box")
        
        if search_term.strip():
            history = search_resumes(search_term, limit=10)
        else:
            history = list_resumes(limit=10)
        
        if history:
            for res in history:
                col_h1, col_h2 = st.columns([3, 1])
                with col_h1:
                    display_text = f"{res['name']} — {res['title'][:20] if res['title'] else 'N/A'}"
                    if st.button(display_text, key=f"load_{res['id']}", use_container_width=True):
                        loaded = load_resume(res['id'])
                        if loaded:
                            st.session_state.resume = loaded
                            st.session_state.resume_id = res['id']
                            st.success(f"✅ Loaded: {res['name']}")
                with col_h2:
                    if st.button("🗑️", key=f"delete_{res['id']}"):
                        delete_resume(res['id'])
                        if st.session_state.resume_id == res['id']:
                            st.session_state.resume = get_sample_resume()
                            st.session_state.resume_id = None
                        st.rerun()
                st.caption(f"📅 {res['updated_at'][:10]} · {res['template']}")
        else:
            if search_term.strip():
                st.info("No resumes found")
            else:
                st.info("No resumes saved yet")
    
    st.divider()
    
    with st.expander("📋 Templates", expanded=False):
        for name, metadata in TEMPLATE_CATALOG.items():
            st.markdown(f"**{name}**  \n{metadata['family']} • {metadata['audience']}", help=metadata['family'])

resume = st.session_state.resume

with st.container():
    tabs = st.tabs(["📥 Import", "👤 Profile", "💼 Experience", "🛠️ Skills", "🚀 Projects", "🎓 Education", "🤖 AI & JD", "� LaTeX", "�👁️ Preview"])

    with tabs[0]:
        st.subheader("Resume Ingestion & Extraction")
        col_upload, col_paste = st.columns([1, 1])
        
        with col_upload:
            st.write("**Upload Files**")
            uploaded_files = st.file_uploader("Upload one resume or a set", type=["txt", "pdf", "docx", "md", "json"], accept_multiple_files=True)
        
        with col_paste:
            st.write("**Or Paste Text**")
            raw_resume_text = st.text_area("Resume content", height=220)

        include_current = st.checkbox("Include the resume currently open in the editor", value=True)
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Parse & Extract", icon=":material/search:", width="stretch"):
                with st.spinner("Extracting resumes..."):
                    extracted = parse_multiple_resumes(
                        uploaded_files,
                        raw_resume_text,
                        st.session_state.resume if include_current else None,
                    )
                    st.session_state.imported_resume = extracted
                    st.session_state.selected_import_choice = extracted.get("selected_key", "heuristic")
                    st.session_state.resume = extracted["best"]
                    st.success("Extraction complete")

        if st.session_state.imported_resume:
            st.divider()
            st.subheader("Extraction Comparison")
            
            scores = st.session_state.imported_resume.get("scores", {})
            score_cols = st.columns(len(scores))
            for i, (key, score) in enumerate(scores.items()):
                with score_cols[i]:
                    st.metric(key.upper(), f"{score} pts")
            
            st.divider()
            
            candidates = list(st.session_state.imported_resume.get("candidates", {}).keys())
            default_idx = 0
            if st.session_state.selected_import_choice in candidates:
                default_idx = candidates.index(st.session_state.selected_import_choice)
            
            choice = st.radio(
                "Select extraction result",
                candidates,
                index=default_idx,
                horizontal=True,
            )
            st.session_state.selected_import_choice = choice
            
            with st.expander("📋 Preview selected"):
                st.json(st.session_state.imported_resume["candidates"][choice])
            
            if st.button("✅ Apply selected", use_container_width=True):
                resume = st.session_state.imported_resume["candidates"][choice]
                st.session_state.resume = resume
                st.success(f"Applied {choice} extraction")

    with tabs[1]:
        st.subheader("Personal Profile")
        col1, col2 = st.columns(2)
        with col1:
            resume["personal"]["name"] = st.text_input("Full Name", resume["personal"].get("name", ""))
            resume["personal"]["title"] = st.text_input("Professional Title", resume["personal"].get("title", ""))
            resume["personal"]["email"] = st.text_input("Email", resume["personal"].get("email", ""))
            resume["personal"]["phone"] = st.text_input("Phone", resume["personal"].get("phone", ""))
        with col2:
            resume["personal"]["location"] = st.text_input("Location", resume["personal"].get("location", ""))
            resume["personal"]["website"] = st.text_input("Portfolio Website", resume["personal"].get("website", ""))
            resume["personal"]["linkedin"] = st.text_input("LinkedIn URL", resume["personal"].get("linkedin", ""))
            resume["personal"]["github"] = st.text_input("GitHub URL", resume["personal"].get("github", ""))
        
        resume["summary"] = st.text_area("Professional Summary", resume.get("summary", ""), height=120)

    with tabs[2]:
        st.subheader("Experience")
        if st.button("➕ Add Experience", use_container_width=True):
            resume.setdefault("experience", []).append({
                "company": "New Company",
                "title": "New Role",
                "location": "Remote",
                "start": "2024-01",
                "end": "Present",
                "bullets": [{"text": "Describe impact here.", "technologies": []}],
            })

        resume["experience"] = st.data_editor(
            resume.get("experience", []),
            num_rows="dynamic",
            use_container_width=True,
            key="experience_editor",
            column_config={
                "company": st.column_config.TextColumn("Company", width="medium"),
                "title": st.column_config.TextColumn("Job Title", width="medium"),
                "start": st.column_config.TextColumn("Start", width="small"),
                "end": st.column_config.TextColumn("End", width="small"),
            },
        )

    with tabs[3]:
        st.subheader("Skills")
        if st.button("➕ Add Skill Group", use_container_width=True):
            resume.setdefault("skills", []).append({"category": "New Category", "items": ["Skill 1", "Skill 2"]})

        resume["skills"] = st.data_editor(
            resume.get("skills", []),
            num_rows="dynamic",
            use_container_width=True,
            key="skills_editor",
        )

    with tabs[4]:
        st.subheader("Projects")
        if st.button("➕ Add Project", use_container_width=True):
            resume.setdefault("projects", []).append({
                "name": "Project Name",
                "description": "Project description",
                "technologies": ["Tech1", "Tech2"],
            })

        resume["projects"] = st.data_editor(
            resume.get("projects", []),
            num_rows="dynamic",
            use_container_width=True,
            key="projects_editor",
        )

    with tabs[5]:
        st.subheader("Education")
        if st.button("➕ Add Education", use_container_width=True):
            resume.setdefault("education", []).append({
                "institution": "University",
                "degree": "Bachelor's",
                "field": "Computer Science",
                "start": "2018",
                "end": "2022",
            })

        resume["education"] = st.data_editor(
            resume.get("education", []),
            num_rows="dynamic",
            use_container_width=True,
            key="education_editor",
        )

    with tabs[6]:
        st.subheader("Job Description Matching")
        jd_text = st.text_area(
            "Paste job description",
            height=200,
            value="Senior ML Engineer\nRequirements: Python, AWS, LLM, RAG, LangGraph, MLOps, evaluation, production-scale AI systems",
        )
        
        if jd_text:
            match_summary = compare_resume_to_job(resume, jd_text)
            
            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.metric("Coverage", f"{match_summary['keyword_coverage_percent']}%")
            with col_m2:
                st.metric("Matched", len(match_summary["matched_keywords"]))
            with col_m3:
                st.metric("Missing", len(match_summary["missing_keywords"]))
            
            col_a, col_b = st.columns(2)
            with col_a:
                with st.expander("✅ Matched Keywords"):
                    st.write(match_summary["matched_keywords"][:30])
            with col_b:
                with st.expander("❌ Missing Keywords"):
                    st.write(match_summary["missing_keywords"][:30])
        
        st.divider()
        st.subheader("AI Optimization")
        col_opt1, col_opt2 = st.columns(2)
        
        with col_opt1:
            st.write("**Optimize Bullet Point**")
            sample_bullet = resume["experience"][0]["bullets"][0]["text"] if resume.get("experience") and resume["experience"][0].get("bullets") else "Worked on AI systems."
            bullet_input = st.text_area("Input bullet", value=sample_bullet, height=100, key="bullet_opt")
            if st.button("🚀 Improve", use_container_width=True):
                improved = improve_bullet(bullet_input)
                st.info(improved)
        
        with col_opt2:
            st.write("**Optimize Summary**")
            if st.button("📝 Enhance Summary", use_container_width=True):
                enhanced = optimize_summary(resume.get("summary", ""))
                st.info(enhanced)

    with tabs[7]:
        st.subheader("📝 LaTeX Document Editor")
        
        # Sub-tabs for LaTeX editor features
        latex_subtabs = st.tabs(["✏️ Editor", "🔍 Validation", "📚 Snippets", "📊 Comparison"])
        
        with latex_subtabs[0]:
            show_latex_editor(resume, st.session_state.template)
        
        with latex_subtabs[1]:
            st.write("**LaTeX Code Validation**")
            latex_code = generate_latex_resume(resume, st.session_state.template)
            show_latex_validation(latex_code)
        
        with latex_subtabs[2]:
            show_latex_snippets()
        
        with latex_subtabs[3]:
            compare_templates(resume)
    
    with tabs[8]:
        st.subheader("Live Preview")
        
        col_preview_opts = st.columns([1, 1, 1])
        with col_preview_opts[0]:
            preview_type = st.radio("Preview as", ["Markdown", "JSON"], horizontal=True)
        
        if preview_type == "Markdown":
            preview_markdown = build_template_summary(resume, st.session_state.template)
            st.markdown(preview_markdown)
        else:
            st.json(resume)
        
        st.divider()
        st.subheader("Export & Download")
        
        latex_source = generate_latex_resume(resume, st.session_state.template)
        pdf_bytes = render_pdf_bytes(resume, st.session_state.template)
        
        col_dl1, col_dl2, col_dl3 = st.columns(3)
        with col_dl1:
            st.download_button(
                "📄 PDF",
                pdf_bytes,
                file_name=f"{resume['personal'].get('name', 'resume')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        with col_dl2:
            st.download_button(
                "📋 JSON",
                json.dumps(resume, indent=2),
                file_name="resume.json",
                mime="application/json",
                use_container_width=True,
            )
        with col_dl3:
            st.download_button(
                "📝 YAML",
                yaml.safe_dump(resume, sort_keys=False),
                file_name="resume.yaml",
                mime="application/x-yaml",
                use_container_width=True,
            )
        
        col_dl4, col_dl5 = st.columns(2)
        with col_dl4:
            st.download_button(
                "💾 LaTeX",
                latex_source,
                file_name="resume.tex",
                mime="text/plain",
                use_container_width=True,
            )
        with col_dl5:
            if st.button("💾 Save to History", use_container_width=True):
                resume_id = save_resume(resume, st.session_state.template)
                st.session_state.resume_id = resume_id
                st.success(f"✅ Saved to history (ID: {resume_id})")

st.session_state.resume = resume
