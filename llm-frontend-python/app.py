from __future__ import annotations

import json
import os
import sys
from typing import Any

from flask import Flask, jsonify, render_template, request

from config import DEBUG, FLASK_PORT

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


def _import_careerpilot() -> tuple[Any, Any, Any]:
    """
    Import CareerPilot modules from the repo root.
    This keeps llm-frontend-python runnable as a standalone folder.
    """
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)

    try:
        from agents import orchestrator, participant, summarizer  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "Failed to import CareerPilot modules. Make sure you're running from the repo and dependencies are installed."
        ) from e

    return orchestrator, participant, summarizer


def _run_pipeline(state: dict) -> dict:
    orchestrator, participant, summarizer = _import_careerpilot()

    # Minimal loop: orchestrator decides next_agent; participant executes; repeat until done.
    steps = 0
    state = dict(state)
    state.setdefault("stage", "intake")
    state.setdefault("messages", [])

    while steps < 20:
        steps += 1
        orch_out = orchestrator(state) or {}
        state.update(orch_out)

        next_agent = state.get("next_agent") or "human"
        if next_agent == "human":
            break

        part_out = participant(next_agent, state) or {}
        state.update(part_out)

    report_text = summarizer(state)
    return {"state": state, "report_text": report_text}


@app.route("/api/careerpilot/run", methods=["POST"])
def run_careerpilot():
    """
    multipart/form-data:
      - resume_file: .txt (required)
      - target_roles: comma-separated string (optional)
    """
    try:
        f = request.files.get("resume_file")
        if not f:
            return jsonify({"error": "Missing resume_file"}), 400

        filename = (f.filename or "").lower()
        if filename and not filename.endswith(".txt"):
            return jsonify({"error": "Only .txt resume files are supported right now"}), 400

        raw_bytes = f.read() or b""
        try:
            resume_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            resume_text = raw_bytes.decode(errors="ignore")

        roles_raw = (request.form.get("target_roles") or "").strip()
        target_roles = [r.strip() for r in roles_raw.split(",") if r.strip()] if roles_raw else []

        result = _run_pipeline(
            {
                "resume_text": resume_text,
                "resume_path": None,
                "target_roles": target_roles or None,
            }
        )

        # Keep the response small-ish and friendly to render.
        state = result.get("state") or {}
        report_text = result.get("report_text") or ""

        payload = {
            "candidate_profile": state.get("candidate_profile"),
            "recommended_jobs": state.get("job_matches"),
            "skill_gaps": state.get("skill_gaps"),
            "study_plan": state.get("study_plan"),
            "report_text": report_text,
        }
        return app.response_class(
            response=json.dumps(payload, ensure_ascii=False),
            status=200,
            mimetype="application/json",
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=FLASK_PORT, debug=DEBUG)
