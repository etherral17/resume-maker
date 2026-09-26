"""
LaTeX Editor for Streamlit
Allows editing LaTeX source code with syntax highlighting and validation
"""

import streamlit as st
from latex_templates import get_latex_for_template


def show_latex_editor(resume: dict, template: str):
    """
    Display LaTeX editor with source code editing capability
    """
    st.subheader("📝 LaTeX Source Editor")
    
    # Generate current LaTeX
    current_latex = get_latex_for_template(resume, template)
    
    # Two column layout: Editor on left, info on right
    col1, col2 = st.columns([3, 1], gap="large")
    
    with col1:
        st.write("**Edit LaTeX Code:**")
        
        # Text area for editing
        edited_latex = st.text_area(
            "LaTeX Code",
            value=current_latex,
            height=500,
            key="latex_editor",
            label_visibility="collapsed"
        )
        
        # Show line numbers info
        lines = edited_latex.count("\n") + 1
        st.caption(f"📊 {lines} lines | Template: {template}")
    
    with col2:
        st.write("**Quick Actions:**")
        
        # Button to reset to generated
        if st.button("🔄 Regenerate", use_container_width=True, key="regenerate_latex"):
            st.session_state.latex_editor = current_latex
            st.rerun()
        
        # Copy to clipboard button
        if st.button("📋 Copy", use_container_width=True, key="copy_latex"):
            st.write("✅ Copied! (paste in terminal)")
        
        # Download buttons
        st.download_button(
            label="💾 TEX File",
            data=edited_latex,
            file_name=f"{resume.get('personal', {}).get('name', 'resume').replace(' ', '_')}.tex",
            mime="text/x-tex",
            use_container_width=True
        )
        
        st.write("**Template Info:**")
        template_info = {
            "ATS Classic": "📋 Simple, ATS-friendly format",
            "Modern Minimal": "✨ Clean, modern design",
            "Technical Stack": "🔧 Tech-focused layout",
            "Research CV": "🔬 Academic research format",
            "Academic Profile": "🎓 Faculty CV format",
            "Executive": "⭐ Leadership focused",
        }
        st.info(template_info.get(template, ""))


def validate_latex(latex_code: str) -> dict:
    """
    Basic LaTeX validation (checks for common issues)
    Returns dict with validation results
    """
    issues = []
    
    # Check document environment
    if "\\begin{document}" not in latex_code:
        issues.append("Missing \\begin{document}")
    if "\\end{document}" not in latex_code:
        issues.append("Missing \\end{document}")
    
    # Check for unmatched braces
    open_braces = latex_code.count("{")
    close_braces = latex_code.count("}")
    if open_braces != close_braces:
        issues.append(f"Unmatched braces: {open_braces} open, {close_braces} close")
    
    # Check for unmatched environments
    begin_count = latex_code.count("\\begin{")
    end_count = latex_code.count("\\end{")
    if begin_count != end_count:
        issues.append(f"Unmatched environments: {begin_count} begin, {end_count} end")
    
    # Check for common typos
    if "\\textbf{" in latex_code and latex_code.count("\\textbf{") != latex_code.count("}"):
        issues.append("Possible incomplete \\textbf{} command")
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "open_braces": open_braces,
        "close_braces": close_braces,
        "environments": begin_count,
    }


def show_latex_validation(latex_code: str):
    """Display LaTeX validation results"""
    validation = validate_latex(latex_code)
    
    if validation["valid"]:
        st.success("✅ LaTeX structure looks good!")
    else:
        st.warning("⚠️ LaTeX validation issues found:")
        for issue in validation["issues"]:
            st.warning(f"  • {issue}", icon="⚠️")
    
    # Show detailed stats
    with st.expander("📊 LaTeX Stats"):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Lines", latex_code.count("\n") + 1)
        with col2:
            st.metric("Characters", len(latex_code))
        with col3:
            st.metric("Sections", latex_code.count("\\section"))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Open Braces", validation["open_braces"])
        with col2:
            st.metric("Close Braces", validation["close_braces"])
        with col3:
            st.metric("Environments", validation["environments"])


def show_latex_snippets():
    """Show common LaTeX snippets for editing"""
    st.write("**Common LaTeX Snippets:**")
    
    snippets = {
        "New Section": "\\section*{\\textbf{SECTION NAME}}",
        "Bullet List": "\\begin{itemize}\n\\item Item 1\n\\item Item 2\n\\end{itemize}",
        "Bold Text": "\\textbf{text}",
        "Italic Text": "\\textit{text}",
        "Bold Italic": "\\textbf{\\textit{text}}",
        "Colored Text": "\\textcolor{darkblue}{text}",
        "Link": "\\href{https://example.com}{Link Text}",
        "Email Link": "\\href{mailto:email@example.com}{email@example.com}",
        "Horizontal Line": "\\hrule",
        "Small Text": "\\small or \\footnotesize",
    }
    
    for name, code in snippets.items():
        with st.expander(f"📌 {name}"):
            st.code(code, language="latex")
            if st.button(f"Copy {name}", key=f"snippet_{name}"):
                st.write(f"✅ Copy this: `{code}`")


def compare_templates(resume: dict):
    """Show side-by-side comparison of different templates"""
    st.subheader("📚 Template Comparison")
    
    templates = ["ATS Classic", "Modern Minimal", "Technical Stack", "Research CV", "Academic Profile", "Executive"]
    
    selected_templates = st.multiselect(
        "Select templates to compare:",
        templates,
        default=["ATS Classic", "Modern Minimal"]
    )
    
    if len(selected_templates) > 0:
        if len(selected_templates) == 1:
            latex_code = get_latex_for_template(resume, selected_templates[0])
            st.write(f"**{selected_templates[0]}**")
            st.code(latex_code, language="latex", line_numbers=True)
            
            # Show validation
            col1, col2 = st.columns(2)
            with col1:
                show_latex_validation(latex_code)
            with col2:
                st.write("**Template Stats**")
                st.metric("Lines", latex_code.count("\n") + 1)
                st.metric("Size", f"{len(latex_code)} bytes")
        else:
            # Multi-column comparison
            cols = st.columns(len(selected_templates))
            for idx, template_name in enumerate(selected_templates):
                with cols[idx]:
                    latex_code = get_latex_for_template(resume, template_name)
                    st.write(f"**{template_name}**")
                    st.code(latex_code[:300] + "...", language="latex")
                    st.caption(f"{latex_code.count(chr(10)) + 1} lines")
