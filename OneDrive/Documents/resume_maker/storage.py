from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


DB_PATH = Path(__file__).parent / "resume_storage.db"


def init_db():
    """Initialize or migrate SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            title TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            version INTEGER DEFAULT 1,
            data JSON NOT NULL,
            template TEXT DEFAULT 'ATS Classic',
            tags TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    conn.close()


def save_resume(resume_data: Dict[str, Any], template: str = "ATS Classic", tags: str = "") -> int:
    """Save a new resume or update existing one. Returns resume ID."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    name = resume_data.get("personal", {}).get("name", "Untitled Resume")
    title = resume_data.get("personal", {}).get("title", "")
    email = resume_data.get("personal", {}).get("email", "")
    
    cursor.execute("""
        INSERT INTO resumes (name, title, email, data, template, tags)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, title, email, json.dumps(resume_data), template, tags))
    
    resume_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return resume_id


def update_resume(resume_id: int, resume_data: Dict[str, Any], template: str = "") -> bool:
    """Update an existing resume."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    name = resume_data.get("personal", {}).get("name", "Untitled Resume")
    title = resume_data.get("personal", {}).get("title", "")
    email = resume_data.get("personal", {}).get("email", "")
    
    cursor.execute("""
        UPDATE resumes
        SET name = ?, title = ?, email = ?, data = ?, template = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (name, title, email, json.dumps(resume_data), template, resume_id))
    
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    
    return success


def load_resume(resume_id: int) -> Optional[Dict[str, Any]]:
    """Load a resume by ID."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT data FROM resumes WHERE id = ?", (resume_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return json.loads(row[0])
    return None


def list_resumes(limit: int = 10) -> List[Dict[str, Any]]:
    """List the most recent resumes."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, name, title, email, created_at, updated_at, template, tags
        FROM resumes
        ORDER BY updated_at DESC
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def delete_resume(resume_id: int) -> bool:
    """Delete a resume by ID."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    
    return success


def search_resumes(query: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Search resumes by name, title, email, or tags."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    search_term = f"%{query}%"
    cursor.execute("""
        SELECT id, name, title, email, created_at, updated_at, template, tags
        FROM resumes
        WHERE name LIKE ? OR title LIKE ? OR email LIKE ? OR tags LIKE ?
        ORDER BY updated_at DESC
        LIMIT ?
    """, (search_term, search_term, search_term, search_term, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def get_resume_count() -> int:
    """Get total count of saved resumes."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM resumes")
    count = cursor.fetchone()[0]
    conn.close()
    
    return count


def tag_resume(resume_id: int, tags: str) -> bool:
    """Add or update tags for a resume."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE resumes
        SET tags = ?
        WHERE id = ?
    """, (tags, resume_id))
    
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    
    return success


def export_resume_as_json(resume_id: int) -> str:
    """Export resume as JSON string."""
    data = load_resume(resume_id)
    if data:
        return json.dumps(data, indent=2)
    return "{}"


def import_from_json(json_str: str) -> Optional[int]:
    """Import a resume from JSON string."""
    try:
        data = json.loads(json_str)
        resume_id = save_resume(data)
        return resume_id
    except Exception:
        return None
