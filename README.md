# CareerPilot AI (Agentic AI Career Advisor)

CareerPilot AI is a multi-agent system that helps job seekers analyze a resume, match suitable jobs, detect skill gaps, and generate a personalized study plan.

## Set up

### Option A: uv (recommended)

```sh
uv sync
uv run python main.py
```

### Option B: pip

```sh
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## What it does (agents)

- Resume Analysis Agent: extracts skills/education/experience into a structured profile + evidence.
- Job Matching Agent: ranks jobs from a local dataset (semantic matching when possible).
- Skill Gap Agent: compares profile vs job requirements to identify gaps (prioritized).
- Study Planning Agent: produces a learning roadmap with timeline + project ideas.

## Data

- `data/jobs.jsonl` contains sample job descriptions you can extend.

