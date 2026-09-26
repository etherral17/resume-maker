from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class PersonalInfo(BaseModel):
    name: str = "Amit Pratap"
    title: str = "Senior Machine Learning Engineer"
    email: str = "amit@example.com"
    phone: str = "+91 98765 43210"
    location: str = "Bengaluru, India"
    website: str = "https://portfolio.example.com"
    linkedin: str = "https://linkedin.com/in/amit-pratap"
    github: str = "https://github.com/amit"


class Bullet(BaseModel):
    text: str = "Built and shipped a machine learning product end-to-end."
    technologies: List[str] = Field(default_factory=list)


class Experience(BaseModel):
    company: str = "Acme AI"
    title: str = "Machine Learning Engineer"
    location: str = "Bengaluru, India"
    start: str = "2023-01"
    end: str = "Present"
    bullets: List[Bullet] = Field(
        default_factory=lambda: [
            Bullet(
                text="Designed and deployed retrieval-augmented generation workflows for enterprise knowledge search, reducing time-to-insight for support teams.",
                technologies=["Python", "LangChain", "AWS", "FAISS"],
            ),
            Bullet(
                text="Built evaluation pipelines to compare embeddings, chunking strategies, and reranking methods, improving retrieval quality on production queries.",
                technologies=["Python", "PyTorch", "BERT", "MLflow"],
            ),
        ]
    )


class Education(BaseModel):
    institution: str = "Indian Institute of Technology"
    degree: str = "B.Tech, Computer Science"
    field: str = "Computer Science & Engineering"
    start: str = "2014"
    end: str = "2018"


class Project(BaseModel):
    name: str = "Compliance RAG Agent"
    description: str = "Developed a multi-agent document Q&A system for enterprise compliance workflows."
    technologies: List[str] = Field(default_factory=lambda: ["Python", "RAG", "FAISS", "AWS"])


class SkillGroup(BaseModel):
    category: str = "Programming"
    items: List[str] = Field(default_factory=lambda: ["Python", "SQL", "C++"])


class Resume(BaseModel):
    personal: PersonalInfo = Field(default_factory=PersonalInfo)
    summary: str = (
        "Machine learning engineer with 4+ years of experience building production AI systems, end-to-end retrieval pipelines, and evaluation-driven product features."
    )
    skills: List[SkillGroup] = Field(
        default_factory=lambda: [
            SkillGroup(category="Programming", items=["Python", "SQL", "JavaScript", "C++"]),
            SkillGroup(category="Machine Learning", items=["PyTorch", "scikit-learn", "XGBoost", "LLM Evaluation"]),
            SkillGroup(category="AI / RAG", items=["RAG", "LangGraph", "FAISS", "Vector Search", "Prompt Engineering"]),
            SkillGroup(category="Cloud", items=["AWS", "Docker", "Kubernetes", "Terraform"]),
        ]
    )
    experience: List[Experience] = Field(default_factory=lambda: [Experience(), Experience()])
    education: List[Education] = Field(default_factory=lambda: [Education()])
    projects: List[Project] = Field(default_factory=lambda: [Project()])
    certifications: List[str] = Field(default_factory=lambda: ["AWS Certified Machine Learning - Specialty"])
    languages: List[str] = Field(default_factory=lambda: ["English", "Hindi"])


def sample_resume() -> dict:
    return Resume().model_dump(mode="json")
