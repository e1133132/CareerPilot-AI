from utils import debug


STAGES = ["intake", "resume", "match", "gap", "plan", "done"]


def orchestrator(state):
    """
    Routes the workflow through the four agents sequentially.
    """
    stage = state.get("stage") or "intake"
    debug(f"stage={stage}", "ORCH")

    if stage == "intake":
        return {"next_agent": "resume_analysis", "stage": "resume"}
    if stage == "resume":
        return {"next_agent": "job_matching", "stage": "match"}
    if stage == "match":
        return {"next_agent": "skill_gap", "stage": "gap"}
    if stage == "gap":
        return {"next_agent": "study_planning", "stage": "plan"}
    if stage == "plan":
        return {"next_agent": "human", "stage": "done"}

    return {"next_agent": "human", "stage": "done"}

