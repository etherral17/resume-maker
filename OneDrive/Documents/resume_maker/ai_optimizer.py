from __future__ import annotations

import re
from typing import Dict, List


def improve_bullet(bullet_text: str) -> str:
    text = bullet_text.strip()
    if not text:
        return "Add specific impact and metrics to this bullet."
    if len(text.split()) <= 8:
        return f"Built and optimized {text.lower()} with measurable impact, clear ownership, and production-scale execution."
    if re.search(r"worked on|helped with|responsible for|managed", text.lower()):
        return text.replace("worked on", "led")
    return text


def optimize_summary(summary: str) -> str:
    if not summary:
        return "Results-driven technical professional with strong execution across engineering, systems design, and applied AI product development."
    if len(summary.split()) < 20:
        return f"Experienced technical professional with a strong record of building data-driven systems, delivering production-grade solutions, and translating complex requirements into measurable business outcomes. {summary}"
    return summary


def extract_achievement_anchors(bullet_text: str) -> Dict[str, str]:
    return {
        "action": "Improved system design" if "improved" in bullet_text.lower() else "Delivered engineering solution",
        "problem": "Complex production and scaling constraints",
        "technology": "Python, cloud-native systems, data pipelines",
        "scale": "Production workload with measurable performance requirements",
        "metric": "Impact measured through throughput, quality, latency, or reliability",
        "business_impact": "Improved reliability and operational effectiveness",
    }
