from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple


def normalize_keyword(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9+\-/\s]", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


def extract_keywords(text: str) -> List[str]:
    if not text:
        return []
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+./-]{1,}", text)
    stopwords = {
        "the", "a", "an", "for", "with", "from", "and", "or", "to", "of", "in",
        "on", "at", "by", "as", "is", "are", "be", "this", "that", "these", "those",
        "your", "you", "they", "them", "their", "our", "we", "has", "have", "had",
        "into", "about", "should", "would", "could", "will", "can", "using", "used",
        "within", "through", "across", "over", "under", "around", "between", "after",
        "before", "during", "including", "required", "experience", "resume", "candidate"
    }
    keywords = []
    for token in tokens:
        norm = normalize_keyword(token)
        if len(norm) >= 2 and norm not in stopwords:
            keywords.append(norm)
    return keywords


def build_resume_keyword_index(resume: Dict[str, Any]) -> List[str]:
    skills = []
    for skill_group in resume.get("skills", []):
        skills.extend(skill_group.get("items", []))
    for value in resume.get("certifications", []):
        skills.append(value)
    for value in resume.get("languages", []):
        skills.append(value)
    for project in resume.get("projects", []):
        skills.extend(project.get("technologies", []))
    for exp in resume.get("experience", []):
        for bullet in exp.get("bullets", []):
            skills.extend(extract_keywords(bullet.get("text", "")))
    return [normalize_keyword(item) for item in skills if item and normalize_keyword(item)]


def compare_resume_to_job(resume: Dict[str, Any], job_description: str) -> Dict[str, Any]:
    jd_keywords = extract_keywords(job_description)
    resume_keywords = build_resume_keyword_index(resume)
    resume_set = set(resume_keywords)
    job_set = set(jd_keywords)

    matched = sorted(resume_set & job_set)
    missing = sorted(job_set - resume_set)
    coverage = (len(matched) / len(job_set)) * 100 if job_set else 0.0

    outcome = {
        "matched_keywords": matched,
        "missing_keywords": missing[:20],
        "keyword_coverage_percent": round(coverage, 1),
        "priority_keywords": sorted(job_set, key=lambda x: (x not in resume_set, x))[:15],
        "resume_skill_count": len(resume_set),
        "job_keyword_count": len(job_set),
    }
    return outcome
