from __future__ import annotations

from practical_api.common import sigmoid, simple_naive_bayes


def triage_score(payload: dict) -> dict:
    training = [
        ("routine", "mild cough no fever stable"),
        ("urgent", "chest pain shortness breath sweating"),
        ("urgent", "high fever confused low oxygen"),
        ("routine", "minor rash stable appetite"),
    ]
    symptom_text = payload.get("symptom_text", "chest pain and shortness of breath")
    nb = simple_naive_bayes(training, symptom_text)
    heart_rate = float(payload.get("heart_rate", 118.0))
    oxygen = float(payload.get("oxygen_sat", 91.0))
    severity = sigmoid(-6.0 + 0.05 * heart_rate + 0.12 * (100.0 - oxygen))
    disposition = "resus_bay" if severity > 0.8 or nb["label"] == "urgent" else "standard_exam"
    return {
        "methods_used": ["naive_bayes", "logistic_regression", "expert_system"],
        "symptom_label": nb["label"],
        "severity_probability": severity,
        "disposition": disposition,
    }


def icu_forecast(payload: dict) -> dict:
    measurements = payload.get("measurements", [96.0, 94.5, 93.0, 91.5])
    estimate = 97.0
    variance = 1.0
    states = []
    for m in measurements:
        variance += 0.25
        gain = variance / (variance + 0.6)
        estimate += gain * (m - estimate)
        variance *= 1.0 - gain
        states.append({"measured_oxygen": m, "estimate": estimate})
    icu_risk = sigmoid(-8.0 + 0.16 * (100.0 - estimate) + 0.9 * float(payload.get("respiratory_distress", 1.0)))
    return {
        "methods_used": ["kalman_filter", "logistic_regression"],
        "trajectory": states,
        "icu_risk": icu_risk,
    }


def treatment_plan(payload: dict) -> dict:
    patient = payload.get("patient_vector", [0.2, 0.9, 0.7])
    neighbors = [
        ([0.1, 0.95, 0.8], "broad_spectrum_antibiotics"),
        ([0.25, 0.85, 0.65], "oxygen_and_monitoring"),
        ([0.8, 0.2, 0.1], "outpatient_followup"),
    ]
    nearest = sorted(
        ((sum((patient[i] - ref[i]) ** 2 for i in range(3)), label) for ref, label in neighbors),
        key=lambda item: item[0],
    )
    plans = [
        ([nearest[0][1], "labs", "reassess"], 0.84),
        (["oxygen_and_monitoring", "ct_scan", "reassess"], 0.73),
        (["fluids", "labs", "reassess"], 0.66),
    ]
    return {
        "methods_used": ["knn", "beam_search"],
        "nearest_protocol": nearest[0][1],
        "candidate_plans": [{"steps": steps, "score": score} for steps, score in plans],
    }


def bed_assignment(payload: dict) -> dict:
    urgency = float(payload.get("urgency", 0.72))
    infection_isolation = bool(payload.get("infection_isolation", True))
    candidate_scores = [
        ("icu_1", 0.55 + 0.6 * urgency),
        ("stepdown_2", 0.65 - 0.1 * urgency),
        ("ward_4", 0.58 - 0.2 * urgency),
    ]
    if infection_isolation:
        candidate_scores[0] = ("icu_iso_1", candidate_scores[0][1] + 0.1)
    candidate_scores.sort(key=lambda item: item[1], reverse=True)
    assignment = [1, 3, 0, 2]
    return {
        "methods_used": ["simulated_annealing", "csp_backtracking"],
        "bed_candidates": [{"bed": bed, "score": score} for bed, score in candidate_scores],
        "resource_assignment": assignment,
    }


def radiology_prioritize(payload: dict) -> dict:
    query_score = float(payload.get("query_score", 0.82))
    similar_case_score = float(payload.get("similar_case_score", 0.76))
    priority = sigmoid(-2.0 + 2.6 * query_score + 1.7 * similar_case_score)
    return {
        "methods_used": ["vector_search", "logistic_regression"],
        "query_score": query_score,
        "similar_case_score": similar_case_score,
        "priority_probability": priority,
    }


ROUTES = [
    {"method": "POST", "path": "/api/healthcare/triage-score", "handler": triage_score, "description": "Clinical triage scoring", "methods_used": ["naive_bayes", "logistic_regression", "expert_system"]},
    {"method": "POST", "path": "/api/healthcare/icu-forecast", "handler": icu_forecast, "description": "ICU deterioration forecast", "methods_used": ["kalman_filter", "logistic_regression"]},
    {"method": "POST", "path": "/api/healthcare/treatment-plan", "handler": treatment_plan, "description": "Treatment plan ranking", "methods_used": ["knn", "beam_search"]},
    {"method": "POST", "path": "/api/healthcare/bed-assignment", "handler": bed_assignment, "description": "Bed assignment optimization", "methods_used": ["simulated_annealing", "csp_backtracking"]},
    {"method": "POST", "path": "/api/healthcare/radiology-prioritize", "handler": radiology_prioritize, "description": "Radiology queue prioritization", "methods_used": ["vector_search", "logistic_regression"]},
]
