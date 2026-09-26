# Resume Engineering Platform: LLM-Enhanced Resume Extraction

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set OpenAI API key (or compatible provider)
export OPENAI_API_KEY=sk-...
# Optional: Use different LLM provider
export OPENAI_BASE_URL=https://api.anthropic.com/v1
export OPENAI_MODEL=claude-opus-4-1

# 3. Run the app
streamlit run app.py
```

## Features

### Resume Ingestion & Extraction
- **Multi-format upload**: .txt, .pdf, .docx, .md
- **Dual extraction**: Heuristic (rule-based) + LLM-powered parsing
- **Comparison panel**: See both extractions side-by-side with quality scores
- **Smart selection**: App auto-recommends the best result
- **Manual override**: Choose the extraction that works best for you

### Heuristic Extraction
- Regex-based name, email, phone extraction
- Keyword matching for technical skills (60+ predefined)
- Experience and education section splitting
- Date and company detection

### LLM Extraction (Optional)
- Full-context resume understanding
- Structured JSON output
- Constraint-based: No fabrication of facts
- Scoring system to compare against heuristic

### Score Function
Evaluates each extracted resume on:
- Personal info completeness (name, email, phone, social links)
- Summary quality
- Skills categorization
- Experience entries and bullets
- Education
- Projects, certifications, languages
- Achievements and publications

### Resume Builder
- **Live editing**: Profile, experience, skills, projects, education
- **Data grid UI**: `st.data_editor` for easy bulk edits
- **Template selection**: ATS, Modern, Technical, Academic, Executive

### AI & Matching
- **Job Description matching**: Keyword extraction and coverage analysis
- **Bullet optimization**: Heuristic-based text improvement
- **Summary enhancement**: Quick improvements to professional summary

### Export
- **PDF** via ReportLab
- **LaTeX** (raw template)
- **JSON** (canonical schema)
- **YAML** (for version control)

## Architecture

```
resume_parser.py
├── Heuristic extraction (regex, keyword matching)
├── LLM extraction (OpenAI/Claude)
├── Score function
└── Multi-candidate selection

app.py (Streamlit UI)
├── Import & Parse tab
│   ├── File upload
│   ├── Text paste
│   ├── Run both parsers
│   └── Compare + select best
├── Profile, Experience, Skills, Projects, Education tabs
├── AI & JD matching
└── Preview & Export

renderers.py
├── Template preview (markdown)
├── PDF generation (ReportLab)
├── LaTeX generation

jd_matcher.py
├── Keyword extraction
└── Resume ↔ JD comparison

ai_optimizer.py
├── Bullet rewrites
└── Summary improvements
```

## Environment Variables

```bash
# Required for LLM extraction
OPENAI_API_KEY=sk-...

# Optional
OPENAI_BASE_URL=https://api.openai.com/v1  # Default
OPENAI_MODEL=gpt-4o-mini                   # Default
```

## Supported LLM Providers

- **OpenAI**: gpt-4o, gpt-4, gpt-3.5-turbo, gpt-4o-mini
- **Anthropic**: Use `OPENAI_BASE_URL=https://api.anthropic.com/v1` + claude-opus-4-1, etc.
- **Azure OpenAI**: Set `OPENAI_BASE_URL=https://{resource}.openai.azure.com/v1`
- **Local/Self-hosted**: Point `OPENAI_BASE_URL` to any OpenAI-compatible endpoint
- **Fallback**: If no API key, heuristic extraction still works

## Next Steps

- [ ] Typst rendering support
- [ ] HTML/CSS preview
- [ ] Secure LaTeX Docker sandbox
- [ ] Research/academic CV layouts
- [ ] Job application workspace
- [ ] Cover letter generation
- [ ] Master profile with variants
- [ ] Resume versioning
