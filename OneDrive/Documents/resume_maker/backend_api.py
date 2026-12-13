from __future__ import annotations

import io
import json
from typing import Annotated, Any

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from renderers import generate_latex_resume, render_pdf_bytes
from resume_parser import parse_multiple_resumes, normalize_resume

app = FastAPI(title="Resume Studio API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ParsedUpload:
    def __init__(self, name: str, data: bytes):
        self.name = name
        self._stream = io.BytesIO(data)

    def read(self):
        return self._stream.read()

    def seek(self, offset: int):
        return self._stream.seek(offset)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/extract")
async def extract_resumes(
    files: Annotated[list[UploadFile] | None, File()] = None,
    text: Annotated[str, Form()] = "",
    include_current: Annotated[str, Form()] = "true",
    current_resume: Annotated[str, Form()] = "{}",
) -> dict[str, Any]:
    current: dict[str, Any] | None = None
    if include_current.lower() == "true":
        try:
            parsed = json.loads(current_resume)
            if isinstance(parsed, dict) and parsed:
                current = normalize_resume(parsed)
        except json.JSONDecodeError:
            current = None

    parsed_uploads: list[ParsedUpload] = []
    if files:
        if len(files) > 10:
            raise HTTPException(status_code=413, detail="Maximum 10 resume files can be uploaded at once.")
        for uploaded in files:
            data = await uploaded.read()
            if len(data) > 10 * 1024 * 1024:
                raise HTTPException(status_code=413, detail=f"{uploaded.filename or 'File'} exceeds the 10 MB limit.")
            parsed_uploads.append(ParsedUpload(uploaded.filename or "resume", data))

    result = parse_multiple_resumes(parsed_uploads, text[:30000], current)
    result["candidates"] = {
        key: normalize_resume(candidate)
        for key, candidate in result.get("candidates", {}).items()
    }
    if result.get("selected_key") in result["candidates"]:
        result["best"] = result["candidates"][result["selected_key"]]
    return result


@app.post("/api/pdf")
async def create_pdf(payload: dict[str, Any]) -> Response:
    resume = payload.get("resume") if isinstance(payload.get("resume"), dict) else payload
    resume = normalize_resume(resume)
    template = payload.get("template", "ATS Classic")
    pdf = render_pdf_bytes(resume, template)
    name = resume.get("personal", {}).get("name", "resume") or "resume"
    safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in name).strip("-") or "resume"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'},
    )


@app.post("/api/latex")
async def create_latex(payload: dict[str, Any]) -> Response:
    resume = payload.get("resume") if isinstance(payload.get("resume"), dict) else payload
    resume = normalize_resume(resume)
    template = payload.get("template", "ATS Classic")
    latex = generate_latex_resume(resume, template)
    name = resume.get("personal", {}).get("name", "resume") or "resume"
    safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in name).strip("-") or "resume"
    return Response(
        content=latex,
        media_type="text/plain",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}.tex"'},
    )
