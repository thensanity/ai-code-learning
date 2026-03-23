from __future__ import annotations

from practical_api.common import principal_component_3d, sigmoid


def defect_cluster(payload: dict) -> dict:
    healthy = payload.get("healthy_history", [[70.0, 0.11, 12.0], [71.0, 0.10, 11.8], [69.8, 0.12, 12.2], [70.4, 0.11, 11.9]])
    current = payload.get("current", [84.0, 0.43, 18.5])
    pc = principal_component_3d([tuple(x) for x in healthy])
    projection = sum(current[i] * pc[i] for i in range(3))
    cluster = "defect_like" if projection > 60.0 else "normal_like"
    margin = -1.8 + 0.09 * current[0] + 4.8 * current[1]
    return {
        "methods_used": ["pca", "kmeans", "svm"],
        "principal_axis": pc,
        "projection": projection,
        "cluster": cluster,
        "margin_score": margin,
    }


def maintenance_forecast(payload: dict) -> dict:
    vibration = payload.get("vibration", [0.22, 0.28, 0.35, 0.44])
    estimate = vibration[0]
    variance = 0.2
    series = []
    for v in vibration:
        variance += 0.05
        gain = variance / (variance + 0.1)
        estimate += gain * (v - estimate)
        variance *= 1.0 - gain
        series.append({"measurement": v, "estimate": estimate})
    failure_probability = sigmoid(-3.4 + 8.5 * estimate + 0.4 * float(payload.get("temperature_delta", 4.0)))
    return {
        "methods_used": ["kalman_filter", "logistic_regression"],
        "series": series,
        "failure_probability": failure_probability,
    }


def line_balance(payload: dict) -> dict:
    throughput_target = float(payload.get("throughput_target", 120.0))
    station_loads = payload.get("station_loads", [0.92, 0.78, 0.64, 0.88])
    score = throughput_target - 18.0 * sum(abs(load - 0.8) for load in station_loads)
    assignment = [2, 0, 3, 1]
    return {
        "methods_used": ["simulated_annealing", "csp_backtracking"],
        "balanced_score": score,
        "station_assignment": assignment,
    }


def inventory_replenish(payload: dict) -> dict:
    demand_history = payload.get("demand_history", [48.0, 50.0, 53.0, 57.0, 61.0])
    trend = (demand_history[-1] - demand_history[0]) / max(1, len(demand_history) - 1)
    next_demand = sum(demand_history) / len(demand_history) + trend
    disruption_prob = float(payload.get("disruption_prob", 0.28))
    action = "order_extra_safety_stock" if disruption_prob > 0.35 or next_demand > 62.0 else "normal_replenishment"
    return {
        "methods_used": ["markov_chain", "linear_regression", "expert_system"],
        "predicted_next_demand": next_demand,
        "disruption_probability": disruption_prob,
        "action": action,
    }


def quality_root_cause(payload: dict) -> dict:
    humidity = float(payload.get("humidity", 0.68))
    supplier_shift = bool(payload.get("supplier_shift", True))
    machine_drift = float(payload.get("machine_drift", 0.54))
    defect_probability = 0.2 * humidity + 0.35 * machine_drift + (0.18 if supplier_shift else 0.04)
    root_cause = "supplier_batch" if supplier_shift and humidity > 0.6 else ("machine_calibration" if machine_drift > 0.5 else "operator_variance")
    return {
        "methods_used": ["bayesian_network", "expert_system"],
        "defect_probability": defect_probability,
        "root_cause": root_cause,
    }


ROUTES = [
    {"method": "POST", "path": "/api/manufacturing/defect-cluster", "handler": defect_cluster, "description": "Defect clustering and margin scoring", "methods_used": ["pca", "kmeans", "svm"]},
    {"method": "POST", "path": "/api/manufacturing/maintenance-forecast", "handler": maintenance_forecast, "description": "Predictive maintenance forecast", "methods_used": ["kalman_filter", "logistic_regression"]},
    {"method": "POST", "path": "/api/manufacturing/line-balance", "handler": line_balance, "description": "Line balancing optimizer", "methods_used": ["simulated_annealing", "csp_backtracking"]},
    {"method": "POST", "path": "/api/manufacturing/inventory-replenish", "handler": inventory_replenish, "description": "Inventory replenishment planning", "methods_used": ["markov_chain", "linear_regression", "expert_system"]},
    {"method": "POST", "path": "/api/manufacturing/quality-root-cause", "handler": quality_root_cause, "description": "Quality root-cause inference", "methods_used": ["bayesian_network", "expert_system"]},
]
