# Langchain AI Agent Demo

## Setup

1. Create virtual environment and install deps:

```bash
cd /Users/rxv/Documents/Coding/Projects/LangchainAiAgentDemo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
```

2. Activate later:

```bash
source .venv/bin/activate
```

3. Deactivate:

```bash
deactivate
```

## Claude modules and API key

This project uses three Claude modules (Planner, Coder, Reviewer). Configure your Anthropic API key:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
# or use a .env file (pydantic-settings will load it)
```

Coder writes code locally using `write_file` and `apply_patch`, while Planner and Reviewer guide and gate changes.

