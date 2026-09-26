from __future__ import annotations

TEMPLATE_CATALOG = {
    "ATS Classic": {
        "family": "ats",
        "style": "classic",
        "engine": "latex",
        "audience": "corporate",
        "suitable_for": ["software engineer", "data engineer", "ml engineer"],
    },
    "Modern Minimal": {
        "family": "modern",
        "style": "minimal",
        "engine": "latex",
        "audience": "tech",
        "suitable_for": ["software engineer", "product engineer", "startup"],
    },
    "Technical Stack": {
        "family": "technical",
        "style": "stacked",
        "engine": "latex",
        "audience": "engineering",
        "suitable_for": ["ml engineer", "ai engineer", "platform engineer"],
    },
    "Research CV": {
        "family": "academic",
        "style": "research",
        "engine": "latex",
        "audience": "academia",
        "suitable_for": ["research scientist", "phd", "postdoc"],
    },
    "Academic Profile": {
        "family": "academic",
        "style": "profile",
        "engine": "latex",
        "audience": "academia",
        "suitable_for": ["researcher", "faculty", "scientist"],
    },
    "Executive": {
        "family": "executive",
        "style": "leadership",
        "engine": "latex",
        "audience": "leadership",
        "suitable_for": ["manager", "director", "lead"],
    },
}
