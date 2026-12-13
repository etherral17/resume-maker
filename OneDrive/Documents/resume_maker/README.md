# Resume Studio

Resume Studio is a local resume editor built with a Vite frontend and a FastAPI/Python backend. It supports editing resume sections, extracting data from one or multiple resume files, comparing extraction candidates, job-description keyword matching, browser persistence, JSON export, LaTeX export, and PDF download.

## Architecture

| Component | Technology | Default address |
|---|---|---|
| Frontend | Vite + vanilla JavaScript | `http://localhost:5173` |
| Backend API | FastAPI + Uvicorn | `http://127.0.0.1:8000` |
| Resume parsing | Python, `pypdf`, `python-docx`, optional OpenAI-compatible LLM | Backend |
| PDF rendering | ReportLab | Backend |
| Resume storage | SQLite in the Streamlit app; browser local storage in the Vite editor | Local |

The Vite development server proxies `/api/*` requests to the backend, so the browser only needs to use `http://localhost:5173`.

## Prerequisites

- Windows, macOS, or Linux
- Python 3.10 or newer
- Node.js 20 or newer
- npm 10 or newer
- A LaTeX engine only if you compile the exported `.tex` source outside the app

## Recommended setup

### Windows

From PowerShell or Command Prompt:

```powershell
cd "C:\Users\Amit Pratap\OneDrive\Documents\resume_maker"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
npm install
.
start.bat
```

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### macOS/Linux

```bash
cd /path/to/resume_maker
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
npm install
chmod +x start.sh
./start.sh
```

The launch scripts install dependencies and start both servers.

## Run the frontend and backend separately

Use this mode when you need separate terminal output or want to restart one service without restarting the other.

### Terminal 1: Python backend

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend_api:app --host 127.0.0.1 --port 8000 --reload
```

macOS/Linux:

```bash
source .venv/bin/activate
python -m uvicorn backend_api:app --host 127.0.0.1 --port 8000 --reload
```

Verify the backend:

```text
http://127.0.0.1:8000/api/health
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2: Vite frontend

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

## Optional AI extraction

The parser works without external services. Optional OpenAI-compatible extraction can be enabled with:

```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-4o-mini"
$env:OPENAI_BASE_URL="https://api.openai.com/v1"
```

macOS/Linux:

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4o-mini"
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

Restart the backend after changing environment variables. AI extraction is supplemental: resume data is normalized and heuristic extraction remains available if the LLM is absent or fails.

## Features

### Import resumes

Open the **Import** tab to:

- Upload one or multiple `.txt`, `.pdf`, `.docx`, `.md`, or `.json` files.
- Paste resume text directly.
- Include or exclude the resume currently open in the editor.
- Review individual extraction candidates and apply one.

Limits:

- Maximum 10 uploaded files per request.
- Maximum 10 MB per uploaded file.
- Pasted text is limited to 30,000 characters for extraction.

Scanned PDFs without an embedded text layer require OCR before text extraction. The current parser does not provide OCR by itself.

### Download PDF

The PDF button is available from the persistent top toolbar. It sends the current editor state to the FastAPI `/api/pdf` endpoint and downloads a generated PDF immediately.

The PDF includes:

- Personal details
- Summary
- Skills
- Experience and bullets
- Projects
- Education
- Certifications
- Languages

ReportLab markup is escaped, so names and text containing `&`, `<`, `%`, `_`, or similar characters do not corrupt PDF rendering.

### Export JSON and LaTeX

- **Export JSON** downloads the browser editor state.
- **Download `.tex`** creates escaped LaTeX source from the current editor state.
- Resume content is stored in browser local storage in `resume-studio-v1`.

## Production build

Build the frontend:

```bash
npm run build
```

The production files are written to `dist/`. The backend is also required for PDF and extraction operations.

Preview the frontend build:

```bash
npm run preview
```

For a deployed environment, serve `dist/` through a static host or reverse proxy and expose `/api/*` to the FastAPI service. Configure the CORS origins and proxy rules for your public frontend URL.

## Streamlit interface

The repository also contains a separate Streamlit application:

```bash
python -m streamlit run app.py
```

It opens at `http://localhost:8501`. It uses the SQLite resume history and is separate from the Vite editor. The primary integrated workflow is Vite plus FastAPI.

## Performance and reliability checks

Before using the app for a job application:

1. Verify extracted facts manually; do not assume every parsed candidate is correct.
2. Review names, dates, job titles, bullets, and education fields after importing.
3. Add only metrics and keywords you can truthfully support.
4. Use PDF or LaTeX export to inspect page length and formatting.
5. Treat the ATS readiness and keyword coverage values as drafting aids, not ATS predictions.

## Troubleshooting

### Port 5173 is already in use

Stop the existing Vite process or run:

```bash
npm run dev -- --port 5174
```

If you use a port other than 5173, update the CORS configuration or use the Vite proxy so API requests remain local.

### Port 8000 is already in use

Stop the existing API process or select another port:

```bash
python -m uvicorn backend_api:app --host 127.0.0.1 --port 8001 --reload
```

Then update `vite.config.js` so `/api` proxies to port 8001.

### Upload extraction returns no useful data

- Check whether the PDF has a selectable text layer.
- Confirm the file extension is supported.
- Try pasted text or a JSON export.
- Install OCR tooling separately for scanned PDFs.

### PDF export fails

- Confirm FastAPI is running and `http://127.0.0.1:8000/api/health` responds successfully.
- Restart Uvicorn after backend or dependency changes.
- Run `python -m pip install -r requirements.txt` again.

### Frontend cannot reach the backend

- Start the backend before interacting with Import or PDF controls.
- Keep Vite at `localhost:5173` so the `/api` proxy works.
- Inspect terminal output for CORS or proxy errors.

## Code quality and validation

```bash
npm run build
python -m compileall -q .
python -m pytest -q
```

For a clean frontend install:

```bash
npm ci
npm run build
```
