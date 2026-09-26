#!/bin/bash

# Resume Engineering Platform - Quick Start

# 1. Create Python environment (optional)
# python -m venv venv
# source venv/bin/activate (on macOS/Linux)
# .\venv\Scripts\activate (on Windows)

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure LLM (optional but recommended)
export OPENAI_API_KEY=sk-your-key-here
# Or use Anthropic:
# export OPENAI_BASE_URL=https://api.anthropic.com/v1
# export OPENAI_MODEL=claude-opus-4-1

# 4. Run the app
streamlit run app.py

# App will open at http://localhost:8501
