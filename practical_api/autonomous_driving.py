from __future__ import annotations

import math

from practical_api.common import astar_path, sigmoid, triangle_membership


def track_lead(payload: dict) -> dict:
    measured = payload.get("measured_distances", [29.5, 27.9, 25.8, 24.1, 22.0])
    estimate = 30.0
    variance = 1.5
    states = []
    for m in measured:
        variance += 0.4
        gain = variance / (variance + 0.8)
        estimate += gain * (m - estimate)
        variance *= 1.0 - gain
        states.append({"measured": m, "estimate": estimate})
    return {"methods_used": ["kalman_filter"], "states": states, "final_estimate": estimate}


def collision_risk(payload: dict) -> dict:
    ego_speed = float(payload.get("ego_speed", 24.0))
    lead_speed = float(payload.get("lead_speed", 18.0))
    lane_offset = float(payload.get("lane_offset", 0.35))
    distance_estimate = float(payload.get("distance_estimate", 23.82))
    relative_speed = ego_speed - lead_speed
    ttc = distance_estimate / max(0.1, relative_speed)
    risk = sigmoid(-1.2 * ttc + 2.2 * relative_speed / 10.0 + 1.7 * lane_offset)
    return {"methods_used": ["logistic_regression"], "time_to_collision": ttc, "risk_probability": risk}


def intent_state(payload: dict) -> dict:
    observations = payload.get("observations", ["centered", "drift_left", "signal_left"])
    states = ["keep_lane", "merge_left"]
    start = [0.75, 0.25]
    transition = [[0.8, 0.2], [0.3, 0.7]]
    emission = {
        "centered": [0.7, 0.2],
        "drift_left": [0.2, 0.5],
        "signal_left": [0.1, 0.8],
    }
    dp = [[-1e18] * 2 for _ in observations]
    back = [[-1] * 2 for _ in observations]
    for s in range(2):
        dp[0][s] = math.log(start[s]) + math.log(emission[observations[0]][s])
    for t in range(1, len(observations)):
        for s in range(2):
            for prev in range(2):
                candidate = dp[t - 1][prev] + math.log(transition[prev][s]) + math.log(emission[observations[t]][s])
                if candidate > dp[t][s]:
                    dp[t][s] = candidate
                    back[t][s] = prev
    last = 0 if dp[-1][0] > dp[-1][1] else 1
    path = [None] * len(observations)
    for t in range(len(observations) - 1, -1, -1):
        path[t] = states[last]
        last = back[t][last]
        if last < 0 and t > 0:
            break
    return {"methods_used": ["hmm_viterbi"], "observations": observations, "decoded_state_path": path}


def maneuver_plan(payload: dict) -> dict:
    risk = float(payload.get("risk_probability", 0.12))
    transitions = {
        "start": [("keep_lane", -risk * 2.0), ("soft_brake", 0.4), ("change_lane_left", 0.2)],
        "keep_lane": [("keep_lane", -risk * 2.6), ("soft_brake", 0.2), ("change_lane_left", 0.1)],
        "soft_brake": [("soft_brake", 0.7), ("keep_lane", 0.2), ("change_lane_left", 0.4)],
        "change_lane_left": [("stabilize", 0.8), ("soft_brake", 0.3)],
        "stabilize": [("stabilize", 0.4)],
    }
    beams = [(["start"], 0.0)]
    for _ in range(3):
        expanded = []
        for actions, score in beams:
            for action, gain in transitions[actions[-1]]:
                expanded.append((actions + [action], score + gain))
        expanded.sort(key=lambda item: item[1], reverse=True)
        beams = expanded[:3]
    return {"methods_used": ["beam_search"], "candidates": [{"actions": a, "score": s} for a, s in beams]}


def route(payload: dict) -> dict:
    grid = payload.get("grid", ["S....", ".##..", "...#.", ".#...", "....G"])
    start = tuple(payload.get("start", [0, 0]))
    goal = tuple(payload.get("goal", [4, 4]))
    path = astar_path(grid, start, goal)
    return {"methods_used": ["a_star"], "path": path}


def object_margin(payload: dict) -> dict:
    x = payload.get("features", [4.2, 3.9])
    w = [0.385, 0.437]
    b = -1.90
    score = w[0] * x[0] + w[1] * x[1] + b
    label = "hazard" if score > 0 else "benign"
    return {"methods_used": ["svm"], "margin_score": score, "label": label}


def safety_override(payload: dict) -> dict:
    risk = float(payload.get("risk_probability", 0.3))
    pedestrian_detected = bool(payload.get("pedestrian_detected", False))
    lane_confidence_low = bool(payload.get("lane_confidence_low", False))
    action = "keep_lane"
    if risk > 0.8 or pedestrian_detected:
        action = "hard_brake"
    elif lane_confidence_low:
        action = "soft_brake"
    return {"methods_used": ["expert_system"], "final_action": action}


def autonomous_stack(payload: dict) -> dict:
    tracking = track_lead(payload)
    risk = collision_risk(
        {
            "ego_speed": payload.get("ego_speed", 24.0),
            "lead_speed": payload.get("lead_speed", 18.0),
            "lane_offset": payload.get("lane_offset", 0.35),
            "distance_estimate": tracking["final_estimate"],
        }
    )
    intent = intent_state(payload)
    plan = maneuver_plan({"risk_probability": risk["risk_probability"]})
    override = safety_override(
        {
            "risk_probability": risk["risk_probability"],
            "pedestrian_detected": payload.get("pedestrian_detected", False),
            "lane_confidence_low": payload.get("lane_confidence_low", False),
        }
    )
    route_plan = route(payload)
    return {
        "project_demo": "autonomous_driving_stack",
        "methods_used": ["kalman_filter", "logistic_regression", "hmm_viterbi", "beam_search", "a_star", "expert_system"],
        "scenario": "highway_assist_decision_loop",
        "lead_distance_estimate": tracking["final_estimate"],
        "risk_probability": risk["risk_probability"],
        "decoded_intent": intent["decoded_state_path"],
        "maneuver_candidates": plan["candidates"],
        "route": route_plan["path"],
        "override_action": override["final_action"],
    }


def lane_merge_check(payload: dict) -> dict:
    margin = object_margin({"features": payload.get("features", [4.0, 3.8])})
    blind_spot_vehicle = bool(payload.get("blind_spot_vehicle", True))
    relative_speed = float(payload.get("relative_speed", 5.0))
    can_merge = margin["label"] == "benign" and (not blind_spot_vehicle) and relative_speed < 7.0
    return {
        "methods_used": ["svm", "expert_system"],
        "margin_score": margin["margin_score"],
        "blind_spot_vehicle": blind_spot_vehicle,
        "merge_decision": "merge_now" if can_merge else "hold_lane",
    }


def parking_plan(payload: dict) -> dict:
    grid = payload.get("grid", ["S....", ".##..", "...#.", "...#.", "....G"])
    route_plan = route({"grid": grid, "start": payload.get("start", [0, 0]), "goal": payload.get("goal", [4, 4])})
    slot_clearance = float(payload.get("slot_clearance", 0.72))
    options = {
        "start": [("reverse_into_slot", 0.5 + slot_clearance), ("forward_into_slot", 0.35 + 0.4 * slot_clearance)],
        "reverse_into_slot": [("straighten", 0.5), ("micro_adjust", 0.4)],
        "forward_into_slot": [("micro_adjust", 0.45), ("straighten", 0.35)],
        "micro_adjust": [("straighten", 0.3)],
        "straighten": [("hold", 0.2)],
        "hold": [("hold", 0.1)],
    }
    beams = [(["start"], 0.0)]
    for _ in range(3):
        expanded = []
        for actions, score in beams:
            for action, gain in options[actions[-1]]:
                expanded.append((actions + [action], score + gain))
        expanded.sort(key=lambda item: item[1], reverse=True)
        beams = expanded[:3]
    return {
        "methods_used": ["a_star", "beam_search"],
        "approach_path": route_plan["path"],
        "maneuver_candidates": [{"actions": actions, "score": score} for actions, score in beams],
    }


def road_behavior_forecast(payload: dict) -> dict:
    intent = intent_state(payload)
    observation_strength = intent["decoded_state_path"].count("merge_left") / max(1, len(intent["decoded_state_path"]))
    lane_offset = float(payload.get("lane_offset", 0.55))
    risk = sigmoid(-1.6 + 2.1 * observation_strength + 1.3 * lane_offset)
    return {
        "methods_used": ["hmm_viterbi", "logistic_regression"],
        "decoded_state_path": intent["decoded_state_path"],
        "cut_in_risk": risk,
    }


def eco_speed_policy(payload: dict) -> dict:
    grade = float(payload.get("grade", 0.3))
    battery = float(payload.get("battery", 0.62))
    traffic = float(payload.get("traffic", 0.7))
    predicted_efficiency = 6.2 - 1.1 * grade - 0.7 * traffic + 0.5 * battery
    q_table = {
        "light": {"maintain": 0.65, "coast": 0.72, "brake": 0.40},
        "moderate": {"maintain": 0.50, "coast": 0.63, "brake": 0.58},
        "heavy": {"maintain": 0.35, "coast": 0.45, "brake": 0.74},
    }
    traffic_band = "light" if traffic < 0.35 else ("moderate" if traffic < 0.7 else "heavy")
    chosen = max(q_table[traffic_band], key=q_table[traffic_band].get)
    comfort = triangle_membership(1.0 - grade, 0.1, 0.6, 1.2)
    return {
        "methods_used": ["linear_regression", "q_learning", "fuzzy_logic"],
        "predicted_efficiency": predicted_efficiency,
        "traffic_band": traffic_band,
        "policy_action": chosen,
        "comfort_score": comfort,
    }


ROUTES = [
    {"method": "POST", "path": "/api/driving/track-lead", "handler": track_lead, "description": "Lead vehicle tracking", "methods_used": ["kalman_filter"]},
    {"method": "POST", "path": "/api/driving/collision-risk", "handler": collision_risk, "description": "Collision risk scoring", "methods_used": ["logistic_regression"]},
    {"method": "POST", "path": "/api/driving/intent-state", "handler": intent_state, "description": "Intent decoding", "methods_used": ["hmm_viterbi"]},
    {"method": "POST", "path": "/api/driving/maneuver-plan", "handler": maneuver_plan, "description": "Beam-search maneuver planning", "methods_used": ["beam_search"]},
    {"method": "POST", "path": "/api/driving/route", "handler": route, "description": "Route planning", "methods_used": ["a_star"]},
    {"method": "POST", "path": "/api/driving/object-margin", "handler": object_margin, "description": "SVM-style hazard margin", "methods_used": ["svm"]},
    {"method": "POST", "path": "/api/driving/safety-override", "handler": safety_override, "description": "Rule-based safety override", "methods_used": ["expert_system"]},
    {"method": "POST", "path": "/api/driving/autonomous-stack", "handler": autonomous_stack, "description": "Autonomous driving mixed-method stack", "methods_used": ["kalman_filter", "logistic_regression", "hmm_viterbi", "beam_search", "a_star", "expert_system"]},
    {"method": "POST", "path": "/api/driving/lane-merge-check", "handler": lane_merge_check, "description": "Lane-merge feasibility check", "methods_used": ["svm", "expert_system"]},
    {"method": "POST", "path": "/api/driving/parking-plan", "handler": parking_plan, "description": "Parking approach and maneuver planning", "methods_used": ["a_star", "beam_search"]},
    {"method": "POST", "path": "/api/driving/road-behavior-forecast", "handler": road_behavior_forecast, "description": "Observed behavior to risk forecast", "methods_used": ["hmm_viterbi", "logistic_regression"]},
    {"method": "POST", "path": "/api/driving/eco-speed-policy", "handler": eco_speed_policy, "description": "Efficiency-oriented speed policy", "methods_used": ["linear_regression", "q_learning", "fuzzy_logic"]},
]
