@echo off
REM Resume Engineering Platform - Quick Start (Windows)

REM 1. Create Python environment (optional)
REM python -m venv venv
REM venv\Scripts\activate

REM 2. Install dependencies
pip install -r requirements.txt

REM 3. Configure LLM (optional but recommended)
REM set OPENAI_API_KEY=sk-your-key-here
REM Or use Anthropic:
REM set OPENAI_BASE_URL=https://api.anthropic.com/v1
REM set OPENAI_MODEL=claude-opus-4-1

REM 4. Run the app
python -m streamlit run app.py

REM App will open at http://localhost:8501
