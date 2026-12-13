from __future__ import annotations

import io
import json
import os
import re
from typing import Any, Dict, List

import requests
from docx import Document
from pypdf import PdfReader


TECH_SKILLS = {
    "python", "sql", "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "pytorch", "tensorflow", "keras", "sklearn", "pandas", "numpy", "spark", "hadoop",
    "llm", "rag", "langchain", "langgraph", "faiss", "vector database", "redis",
    "javascript", "typescript", "react", "nodejs", "java", "c++", "go", "rust",
    "mlflow", "airflow", "dbt", "snowflake", "postgres", "mysql", "mongodb",
    "nlp", "computer vision", "deep learning", "data science", "statistics", "product analytics"
}


def normalize_text(raw: str) -> str:
    return re.sub(r"\s+", " ", raw or "").strip()


def extract_email(text: str) -> str:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    match = re.search(r"(?:\+?\d[\d\s().-]{7,}\d)", text)
    return match.group(0).strip() if match else ""


def extract_links(text: str) -> Dict[str, str]:
    links = {"linkedin": "", "github": "", "website": ""}
    patterns = {
        "linkedin": r"https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_./?=]+",
        "github": r"https?://(?:www\.)?github\.com/[A-Za-z0-9\-_./?=]+",
        "website": r"https?://[^\s]+",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            links[key] = match.group(0)
    return links


def extract_name(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in lines[:20]:
        if re.search(r"@|\d|https?://", line):
            continue
        if len(line.split()) <= 10:
            if not line.lower().startswith(("experience", "education", "skills", "projects", "summary")):
                return line
    return ""


def extract_summary(text: str) -> str:
    blocks = re.split(r"\n\s*\n", text)
    for block in blocks:
        short = normalize_text(block)
        if len(short) > 40 and len(short) < 500:
            if not re.search(r"(?:experience|education|skills|projects|contact)", short.lower()):
                return short
    return ""


def extract_skills(text: str) -> List[str]:
    found = []
    lower_text = text.lower()
    for skill in sorted(TECH_SKILLS, key=len, reverse=True):
        if skill in lower_text:
            found.append(skill)
    if not found:
        extra = re.findall(r"\b[A-Z][A-Za-z0-9+./#-]{2,}\b", text)
        found = [item.strip() for item in extra[:10]]
    return list(dict.fromkeys(found))


def parse_experience_from_text(text: str) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    blocks = re.split(
        r"(?=\b(?:[A-Z][A-Za-z]+|[A-Z]{2,})\s+(?:Engineer|Developer|Manager|Analyst|Scientist|Lead|Researcher|Consultant|Intern|Associate)\b)",
        text,
    )
    for block in blocks:
        block = block.strip()
        if not block or len(block.split()) < 5:
            continue
        company = ""
        title = ""
        date = ""
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if lines:
            first = lines[0]
            date_match = re.search(r"(\d{4}|\d{4}-\d{2}|Present|Current|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\n]*", first)
            if date_match:
                date = date_match.group(0)
            title_match = re.search(r"([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,4})", first)
            if title_match:
                title = title_match.group(1)
            if "@" in first:
                company = first.split("@")[-1].strip() if "@" in first else ""
            else:
                company = re.sub(r"\b(?:Engineer|Developer|Manager|Analyst|Scientist|Lead|Researcher|Consultant|Intern|Associate)\b.*", "", first).strip()

        bullets = []
        for ln in lines[1:]:
            if len(ln) < 15:
                continue
            bullet = re.sub(r"^[\-•*\d\.\)]\s*", "", ln)
            if bullet:
                bullets.append({"text": bullet, "technologies": []})

        if title or company or bullets:
            entries.append({
                "company": company or "Organization",
                "title": title or "Professional",
                "location": "",
                "start": date or "",
                "end": "Present",
                "bullets": bullets[:5],
            })
    return entries[:5]


def parse_education_from_text(text: str) -> List[Dict[str, str]]:
    entries = []
    for line in text.splitlines():
        line = line.strip()
        if re.search(r"(B\.Tech|B\.E|M\.Tech|MS|MBA|BS|PhD|M\.Sc|Bachelor|Master|Doctorate|University|College|Institute)", line, re.IGNORECASE):
            entries.append({
                "institution": line,
                "degree": "",
                "field": "",
                "start": "",
                "end": "",
            })
    return entries[:5]


def parse_resume_text(text: str) -> Dict[str, Any]:
    if not text:
        return {"personal": {}, "summary": "", "skills": [], "experience": [], "education": [], "projects": []}

    links = extract_links(text)
    personal = {
        "name": extract_name(text) or "Your Name",
        "title": "Technical Professional",
        "email": extract_email(text),
        "phone": extract_phone(text),
        "location": "",
        "website": links.get("website", ""),
        "linkedin": links.get("linkedin", ""),
        "github": links.get("github", ""),
    }

    skills = extract_skills(text)
    summary = extract_summary(text)
    experience = parse_experience_from_text(text)
    education = parse_education_from_text(text)

    return {
        "personal": personal,
        "summary": summary or "Experienced technical professional with a strong background in solving real-world engineering and product problems.",
        "skills": [{"category": "Core Skills", "items": skills[:15]}],
        "experience": experience or [{
            "company": "Organization",
            "title": "Technical Professional",
            "location": "",
            "start": "",
            "end": "Present",
            "bullets": [{"text": "Describe the role and measurable impact in more detail.", "technologies": []}],
        }],
        "education": education or [{
            "institution": "University",
            "degree": "",
            "field": "",
            "start": "",
            "end": "",
        }],
        "projects": [],
        "certifications": [],
        "languages": [],
    }


def extract_text_from_file(uploaded_file) -> str:
    name = getattr(uploaded_file, "name", "")
    suffix = name.lower().split(".")[-1] if "." in name else ""
    raw = uploaded_file.read()

    if suffix == "txt":
        return raw.decode("utf-8", errors="ignore")

    if suffix == "pdf":
        reader = PdfReader(io.BytesIO(raw))
        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)
        return "\n".join(pages)

    if suffix == "docx":
        file_obj = io.BytesIO(raw)
        doc = Document(file_obj)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    if suffix in {"md", "rst", "html"}:
        try:
            return raw.decode("utf-8", errors="ignore")
        except Exception:
            return str(raw)

    return raw.decode("utf-8", errors="ignore")


def score_candidate_resume(resume: Dict[str, Any]) -> float:
    score = 0.0
    personal = resume.get("personal", {})
    if personal.get("name"):
        score += 12
    if personal.get("email"):
        score += 8
    if personal.get("phone"):
        score += 6
    if personal.get("linkedin") or personal.get("github") or personal.get("website"):
        score += 6
    if resume.get("summary"):
        score += 12
    skills = resume.get("skills", [])
    if isinstance(skills, list):
        score += min(len(skills) * 3, 18)
        for group in skills:
            if isinstance(group, dict):
                score += min(len(group.get("items", [])) * 0.5, 8)
    experience = resume.get("experience", [])
    if isinstance(experience, list):
        score += min(len(experience) * 8, 30)
    education = resume.get("education", [])
    if isinstance(education, list):
        score += min(len(education) * 5, 18)
    if resume.get("projects"):
        score += 10
    if resume.get("certifications"):
        score += 5
    if resume.get("languages"):
        score += 3
    return round(score, 2)


def _clean_json_response(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]
    return text


def _llm_call(messages: List[Dict[str, str]]) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": 0.1,
                "response_format": {"type": "json_object"},
            },
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]
    except Exception:
        return None


def llm_extract_resume(resume_text: str) -> Dict[str, Any] | None:
    if not resume_text or not os.getenv("OPENAI_API_KEY"):
        return None

    prompt = """
You are a resume extraction engine. Extract the most complete and accurate structured resume JSON possible from the provided resume text.

Return ONLY valid JSON in this shape:
{
  "personal": {
    "name": "",
    "title": "",
    "email": "",
    "phone": "",
    "location": "",
    "website": "",
    "linkedin": "",
    "github": ""
  },
  "summary": "",
  "skills": [{"category": "", "items": ["..."]}],
  "experience": [{"company": "", "title": "", "location": "", "start": "", "end": "", "bullets": [{"text": "", "technologies": []}]}],
  "education": [{"institution": "", "degree": "", "field": "", "start": "", "end": ""}],
  "projects": [{"name": "", "description": "", "technologies": []}],
  "certifications": [""],
  "languages": [""],
  "achievements": [""],
  "publications": [""]
}

Rules:
- Do not invent facts not present in the resume.
- Keep dates, titles, and skills as they appear.
- Prefer concise but useful bullet points.
- If some fields are missing, use empty strings or empty arrays rather than guessed content.
- Use only standard JSON, no markdown blocks.
"""

    message = _llm_call([
        {"role": "system", "content": "You are a precise resume parser and JSON extractor."},
        {"role": "user", "content": f"{prompt}\n\nRESUME TEXT:\n{resume_text[:30000]}"},
    ])
    if not message:
        return None

    try:
        cleaned = _clean_json_response(message)
        payload = json.loads(cleaned)
        return payload
    except Exception:
        return None


def parse_multiple_resumes(files: List[Any], raw_text: str = "", current_resume: Dict[str, Any] | None = None) -> Dict[str, Any]:
    combined = []
    candidates: Dict[str, Any] = {}

    for index, file in enumerate(files or [], start=1):
        if file is None:
            continue

        name = getattr(file, "name", f"resume-{index}")
        suffix = name.lower().split(".")[-1] if "." in name else ""
        raw = file.read()

        if suffix == "json":
            try:
                payload = json.loads(raw.decode("utf-8", errors="ignore"))
                if isinstance(payload, dict):
                    key = re.sub(r"[^A-Za-z0-9_-]+", "-", name.rsplit(".", 1)[0]).strip("-") or f"resume-{index}"
                    key = f"json:{key}"
                    candidates[key] = payload
                    continue
            except Exception:
                pass

        file.seek(0)
        text = extract_text_from_file(file)
        if not text.strip():
            continue

        combined.append(text)
        base_key = re.sub(r"[^A-Za-z0-9_-]+", "-", name.rsplit(".", 1)[0]).strip("-") or f"resume-{index}"
        source_key = f"source:{base_key}"
        heuristic = parse_resume_text(text)
        candidates[source_key] = heuristic

        llm_result = llm_extract_resume(text)
        if llm_result:
            candidates[f"llm:{base_key}"] = llm_result

    if raw_text.strip():
        combined.append(raw_text)
        candidates["pasted"] = parse_resume_text(raw_text)

    if current_resume:
        candidates["current"] = current_resume

    if not combined and not candidates:
        empty = parse_resume_text("")
        return {"best": empty, "candidates": {"heuristic": empty}, "selected_key": "heuristic", "scores": {"heuristic": 0.0}}

    if combined:
        merged = "\n\n".join(combined)
        heuristic = parse_resume_text(merged)
        candidates.setdefault("heuristic", heuristic)
        llm_result = llm_extract_resume(merged)
        if llm_result:
            candidates.setdefault("llm", llm_result)

    candidates = {key: normalize_resume(value) for key, value in candidates.items()}
    scores = {key: score_candidate_resume(value) for key, value in candidates.items()}
    selected_key = max(scores, key=scores.get)

    return {
        "best": candidates[selected_key],
        "candidates": candidates,
        "selected_key": selected_key,
        "scores": scores,
    }


def normalize_resume(resume: Dict[str, Any] | None) -> Dict[str, Any]:
    """Normalize arbitrary heuristic, LLM, or JSON candidate data into the canonical resume shape."""
    resume = resume if isinstance(resume, dict) else {}

    def mapping(value: Any) -> Dict[str, Any]:
        return value if isinstance(value, dict) else {}

    def string_list(value: Any) -> List[Any]:
        return value if isinstance(value, list) else []

    personal = mapping(resume.get("personal"))
    normalized_personal = {
        "name": str(personal.get("name") or ""),
        "title": str(personal.get("title") or ""),
        "email": str(personal.get("email") or ""),
        "phone": str(personal.get("phone") or ""),
        "location": str(personal.get("location") or ""),
        "website": str(personal.get("website") or ""),
        "linkedin": str(personal.get("linkedin") or ""),
        "github": str(personal.get("github") or ""),
    }

    skills: List[Dict[str, Any]] = []
    for group in string_list(resume.get("skills")):
        if isinstance(group, dict):
            items = group.get("items", [])
            if not isinstance(items, list):
                items = []
            skills.append({"category": str(group.get("category") or "Skills"), "items": [str(item) for item in items]})

    experience: List[Dict[str, Any]] = []
    for entry in string_list(resume.get("experience")):
        if not isinstance(entry, dict):
            continue
        bullets: List[Dict[str, Any]] = []
        for bullet in string_list(entry.get("bullets")):
            if isinstance(bullet, dict):
                tech = bullet.get("technologies", [])
                if not isinstance(tech, list):
                    tech = []
                bullets.append({"text": str(bullet.get("text") or ""), "technologies": [str(item) for item in tech]})
            elif isinstance(bullet, str) and bullet.strip():
                bullets.append({"text": bullet.strip(), "technologies": []})
        experience.append({
            "company": str(entry.get("company") or ""),
            "title": str(entry.get("title") or ""),
            "location": str(entry.get("location") or ""),
            "start": str(entry.get("start") or ""),
            "end": str(entry.get("end") or ""),
            "bullets": bullets,
        })

    education: List[Dict[str, Any]] = []
    for entry in string_list(resume.get("education")):
        if not isinstance(entry, dict):
            continue
        education.append({
            "institution": str(entry.get("institution") or entry.get("school") or ""),
            "degree": str(entry.get("degree") or ""),
            "field": str(entry.get("field") or ""),
            "start": str(entry.get("start") or ""),
            "end": str(entry.get("end") or ""),
        })

    projects: List[Dict[str, Any]] = []
    for entry in string_list(resume.get("projects")):
        if not isinstance(entry, dict):
            continue
        tech = entry.get("technologies", [])
        if not isinstance(tech, list):
            tech = []
        projects.append({
            "name": str(entry.get("name") or ""),
            "description": str(entry.get("description") or ""),
            "technologies": [str(item) for item in tech],
        })

    return {
        "personal": normalized_personal,
        "summary": str(resume.get("summary") or ""),
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "certifications": [str(item) for item in string_list(resume.get("certifications"))],
        "languages": [str(item) for item in string_list(resume.get("languages"))],
        "achievements": [str(item) for item in string_list(resume.get("achievements"))],
        "publications": [str(item) for item in string_list(resume.get("publications"))],
    }
