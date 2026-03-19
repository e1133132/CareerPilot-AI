from __future__ import annotations

from tools import load_resume_text

from .llm_utils import extract_json_block, safe_json_loads


AGENT_ID = "resume_analysis"
AGENT_NAME = "Resume Analysis Agent"
DEFAULT_MODEL = "gpt-5-mini"
TOOLS = ["load_resume_text"]


def run(state: dict, *, model: str = DEFAULT_MODEL) -> dict:
    resume_text = state.get("resume_text")
    resume_path = state.get("resume_path")

    if not resume_text:
        if resume_path:
            resume_text = load_resume_text(resume_path)
        else:
            raise ValueError("No resume provided. Please input a resume path or paste resume text.")

    # Try LLM-based extraction when deps are available; otherwise fall back to a minimal parser.
    try:
        from langchain.schema import HumanMessage, SystemMessage  # type: ignore
        from langchain_openai import ChatOpenAI  # type: ignore
    except ModuleNotFoundError:
        text = resume_text or ""
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        headline = lines[0][:120] if lines else ""
        skills: list[str] = []
        evidence_items: list[dict] = []

        for ln in lines:
            if ln.lower().startswith("skills:"):
                raw = ln.split(":", 1)[1]
                skills = [s.strip() for s in raw.split(",") if s.strip()]
                break

        if skills:
            evidence_items = [{"skill": s, "snippets": ["Skills: " + ", ".join(skills)]} for s in skills]

        return {
            "candidate_profile": {
                "headline": headline,
                "education": [],
                "experience": [],
                "skills": skills,
                "certifications": [],
                "links": [],
            },
            "resume_evidence": {"skills": evidence_items},
            "messages": [
                {
                    "role": "assistant",
                    "name": AGENT_NAME,
                    "content": "Resume parsed (fallback mode). Candidate profile created.",
                }
            ],
        }

    system = """You are the Resume Analysis Agent for CareerPilot AI.

Your job:
- Extract a structured candidate profile from the resume text.
- Extract skills, education, and experience (structured).
- Identify relevant technical competencies.
- Include evidence snippets for each extracted skill (explainability).
- Do NOT infer sensitive attributes (gender, age, nationality, race, religion).
- If such attributes exist in text, ignore them.
- Minimize exposure of sensitive personal identifiers: do not output phone numbers, exact addresses, or full IDs.

Output ONLY valid JSON with this schema:
{
  "profile": {
    "headline": string,
    "education": [ { "school": string, "degree": string, "field": string, "dates": string } ],
    "experience": [ { "company": string, "role": string, "dates": string, "highlights": [string] } ],
    "skills": [string],
    "certifications": [string],
    "links": [string]
  },
  "evidence": {
    "skills": [ { "skill": string, "snippets": [string] } ]
  }
}
"""

    llm = ChatOpenAI(model=model, temperature=1)
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=resume_text[:20000])])
    raw = str(resp.content).strip()

    payload = safe_json_loads(raw)
    if payload is None:
        jb = extract_json_block(raw)
        payload = safe_json_loads(jb or "") or {"profile": {}, "evidence": {}, "raw": raw}

    return {
        "candidate_profile": payload.get("profile"),
        "resume_evidence": payload.get("evidence"),
        "messages": [
            {
                "role": "assistant",
                "name": AGENT_NAME,
                "content": "Resume parsed. Candidate profile created.",
            }
        ],
    }

