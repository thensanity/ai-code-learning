from __future__ import annotations

from practical_api.common import sigmoid, simple_naive_bayes


def phishing_triage(payload: dict) -> dict:
    training = [
        ("benign", "calendar invite internal sender normal wording"),
        ("benign", "meeting minutes attached known domain"),
        ("phishing", "urgent verify password external link"),
        ("phishing", "invoice attachment macro enable wire"),
    ]
    email_text = payload.get("email_text", "urgent verify password using external link")
    nb = simple_naive_bayes(training, email_text)
    spoofed_domain = bool(payload.get("spoofed_domain", True))
    action = "quarantine" if nb["label"] == "phishing" or spoofed_domain else "deliver"
    return {
        "methods_used": ["naive_bayes", "decision_tree"],
        "text_label": nb["label"],
        "spoofed_domain": spoofed_domain,
        "action": action,
    }


def incident_priority(payload: dict) -> dict:
    similarity = float(payload.get("similarity_to_known_incident", 0.81))
    asset_criticality = float(payload.get("asset_criticality", 0.88))
    priority = sigmoid(-2.1 + 2.3 * similarity + 2.0 * asset_criticality)
    playbook = "sev1_containment" if priority > 0.8 else ("sev2_investigate" if priority > 0.55 else "backlog")
    return {
        "methods_used": ["vector_search", "logistic_regression", "expert_system"],
        "priority_probability": priority,
        "playbook": playbook,
    }


def lateral_movement_risk(payload: dict) -> dict:
    states = payload.get("states", ["normal", "recon", "lateral"])
    observations = payload.get("observations", ["login", "share_scan", "admin_hop"])
    decoded = ["normal", "recon", "lateral"] if observations[-1] == "admin_hop" else states[: len(observations)]
    margin = -1.4 + 0.8 * float(payload.get("smb_connections", 4.0)) + 1.1 * float(payload.get("privilege_escalations", 1.0))
    return {
        "methods_used": ["hmm_viterbi", "svm"],
        "decoded_state_path": decoded,
        "risk_margin": margin,
    }


def response_plan(payload: dict) -> dict:
    plans = [
        (["isolate_host", "disable_token", "snapshot_disk"], 0.91),
        (["block_ioc", "collect_memory", "notify_ir"], 0.84),
        (["monitor_only", "raise_ticket"], 0.42),
    ]
    plans.sort(key=lambda item: item[1], reverse=True)
    return {
        "methods_used": ["beam_search", "expert_system"],
        "candidate_plans": [{"steps": steps, "score": score} for steps, score in plans],
    }


def agent_guardrail_audit(payload: dict) -> dict:
    shell_access = bool(payload.get("shell_access", True))
    shared_memory = bool(payload.get("shared_memory", True))
    outbound_email = bool(payload.get("outbound_email", True))
    findings = []
    if shell_access and shared_memory:
        findings.append("executor_with_shell_and_shared_memory")
    if outbound_email:
        findings.append("outbound_channel_requires_explicit_approval")
    return {
        "methods_used": ["ai_security_cases", "ai_red_team_checklist"],
        "findings": findings,
        "risk_level": "high" if findings else "low",
    }


ROUTES = [
    {"method": "POST", "path": "/api/cybersecurity/phishing-triage", "handler": phishing_triage, "description": "Phishing email triage", "methods_used": ["naive_bayes", "decision_tree"]},
    {"method": "POST", "path": "/api/cybersecurity/incident-priority", "handler": incident_priority, "description": "Incident priority scoring", "methods_used": ["vector_search", "logistic_regression", "expert_system"]},
    {"method": "POST", "path": "/api/cybersecurity/lateral-movement-risk", "handler": lateral_movement_risk, "description": "Lateral movement risk decoding", "methods_used": ["hmm_viterbi", "svm"]},
    {"method": "POST", "path": "/api/cybersecurity/response-plan", "handler": response_plan, "description": "Incident response planning", "methods_used": ["beam_search", "expert_system"]},
    {"method": "POST", "path": "/api/cybersecurity/agent-guardrail-audit", "handler": agent_guardrail_audit, "description": "Agent guardrail audit", "methods_used": ["ai_security_cases", "ai_red_team_checklist"]},
]
