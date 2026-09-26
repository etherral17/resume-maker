#!/usr/bin/env python
"""Test LLM-based resume extraction"""

import os
import json
from resume_parser import llm_extract_resume, parse_resume_text, score_candidate_resume

# Sample resume text for testing
SAMPLE_RESUME = """
JOHN SMITH
john.smith@email.com | (555) 123-4567 | LinkedIn: linkedin.com/in/johnsmith | GitHub: github.com/johnsmith

PROFESSIONAL SUMMARY
Experienced Full-Stack Software Engineer with 5+ years of expertise in building scalable web applications 
using Python, JavaScript, and cloud technologies. Proven track record of delivering high-quality solutions 
that improve user engagement and reduce operational costs.

TECHNICAL SKILLS
Programming Languages: Python, JavaScript, TypeScript, Go, SQL
Frontend: React, Vue.js, HTML5, CSS3, Tailwind CSS
Backend: Django, FastAPI, Node.js, Express.js
Databases: PostgreSQL, MongoDB, Redis, Elasticsearch
Cloud & DevOps: AWS (EC2, S3, Lambda), Docker, Kubernetes, GitHub Actions, CI/CD
Tools & Frameworks: Git, Docker, Terraform, Jenkins, Grafana, Prometheus

PROFESSIONAL EXPERIENCE

Senior Software Engineer | TechCorp Inc. (2021 - Present)
- Led development of microservices architecture serving 2M+ monthly active users
- Reduced API response time by 40% through database optimization and caching strategies
- Mentored 3 junior developers and conducted code reviews for 15+ team members
- Implemented automated CI/CD pipeline using GitHub Actions, reducing deployment time by 60%

Software Engineer | StartupXYZ (2019 - 2021)
- Developed full-stack web applications using Django and React
- Built real-time collaborative features using WebSockets
- Designed and implemented RESTful APIs processing 100K+ requests/day
- Reduced customer support tickets by 30% through proactive bug detection

Junior Developer | WebAgency Ltd. (2018 - 2019)
- Created responsive web applications for 20+ enterprise clients
- Implemented automated testing suite increasing code coverage from 40% to 85%
- Collaborated with UX/UI designers to implement pixel-perfect designs

EDUCATION
Bachelor of Science in Computer Science
University of Technology, 2018
GPA: 3.8/4.0 | Honors: Magna Cum Laude

CERTIFICATIONS
- AWS Certified Solutions Architect (2022)
- Google Cloud Professional Cloud Architect (2021)

PROJECTS
Open Source Contributions
- Contributed to PyTorch project (50+ merged PRs)
- Maintained popular Python CLI tool with 5K+ stars on GitHub

Personal Projects
- Built AI-powered workout tracking app (Python, React, PostgreSQL)
- Created real-time collaborative code editor using WebSockets
"""

def main():
    print("=" * 80)
    print("TESTING LLM-BASED RESUME EXTRACTION")
    print("=" * 80)
    print()
    
    # Check API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY not set")
        print("Please set: $env:OPENAI_API_KEY='your-key'")
        return
    
    print("✅ API Key configured")
    print()
    
    # Test 1: Heuristic Extraction
    print("-" * 80)
    print("1. HEURISTIC EXTRACTION (Regex-based, offline)")
    print("-" * 80)
    try:
        heuristic_result = parse_resume_text(SAMPLE_RESUME)
        heuristic_score = score_candidate_resume(heuristic_result)
        print(f"Score: {heuristic_score}/100")
        print(f"Name: {heuristic_result.personal.name}")
        print(f"Email: {heuristic_result.personal.email}")
        print(f"Phone: {heuristic_result.personal.phone}")
        print(f"Skills Count: {len(heuristic_result.skills)}")
        print(f"Experience Count: {len(heuristic_result.experience)}")
        print(f"Education Count: {len(heuristic_result.education)}")
        if heuristic_result.summary:
            print(f"Summary: {heuristic_result.summary[:100]}...")
        print()
    except Exception as e:
        print(f"❌ Heuristic extraction failed: {e}")
        print()
    
    # Test 2: LLM Extraction
    print("-" * 80)
    print("2. LLM-BASED EXTRACTION (AI-powered, using OpenAI)")
    print("-" * 80)
    try:
        print("Calling LLM API... (this may take 10-20 seconds)")
        llm_result = llm_extract_resume(SAMPLE_RESUME)
        llm_score = score_candidate_resume(llm_result)
        print(f"✅ LLM Extraction successful!")
        print(f"Score: {llm_score}/100")
        print(f"Name: {llm_result.personal.name}")
        print(f"Email: {llm_result.personal.email}")
        print(f"Phone: {llm_result.personal.phone}")
        print(f"Title: {llm_result.personal.title}")
        print(f"Skills Count: {len(llm_result.skills)}")
        print(f"Experience Count: {len(llm_result.experience)}")
        print(f"Education Count: {len(llm_result.education)}")
        if llm_result.summary:
            print(f"Summary: {llm_result.summary[:100]}...")
        print()
        
        # Show extracted skills
        print("Extracted Skills:")
        for skill_group in llm_result.skills:
            skills = ", ".join(skill_group.skills[:5])
            if len(skill_group.skills) > 5:
                skills += f", ... (+{len(skill_group.skills)-5} more)"
            print(f"  - {skill_group.category}: {skills}")
        print()
        
        # Show extracted experience
        print("Extracted Experience:")
        for exp in llm_result.experience:
            dates = f"{exp.start_date}"
            if exp.end_date and exp.end_date != "Present":
                dates += f" - {exp.end_date}"
            print(f"  - {exp.title} at {exp.company} ({dates})")
            if exp.bullets:
                for bullet in exp.bullets[:2]:
                    print(f"    • {bullet.text[:60]}...")
        print()
        
    except Exception as e:
        print(f"❌ LLM extraction failed: {e}")
        print("Make sure your API key is valid and you have credits")
        print()
    
    print("=" * 80)
    print("COMPARISON COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
