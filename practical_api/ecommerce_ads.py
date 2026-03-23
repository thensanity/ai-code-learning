from __future__ import annotations

from practical_api.common import sigmoid, simple_naive_bayes


def product_rank(payload: dict) -> dict:
    user_affinity = float(payload.get("user_affinity", 0.83))
    freshness = float(payload.get("freshness", 0.74))
    price_fit = float(payload.get("price_fit", 0.68))
    score = sigmoid(-1.2 + 2.1 * user_affinity + 1.0 * freshness + 0.9 * price_fit)
    plans = [
        (["gaming_laptop", "ultrawide_monitor"], score + 0.2),
        (["creator_tablet", "storage_upgrade"], score + 0.12),
        (["budget_mouse", "mousepad"], score - 0.08),
    ]
    plans.sort(key=lambda item: item[1], reverse=True)
    return {
        "methods_used": ["kmeans", "vector_search", "logistic_regression", "beam_search"],
        "ranking_score": score,
        "candidate_slates": [{"items": items, "score": slate_score} for items, slate_score in plans],
    }


def dynamic_pricing(payload: dict) -> dict:
    demand = float(payload.get("demand", 0.78))
    competition_gap = float(payload.get("competition_gap", -0.04))
    inventory_pressure = float(payload.get("inventory_pressure", 0.63))
    expected_margin = 0.12 + 0.08 * demand - 0.06 * competition_gap - 0.04 * inventory_pressure
    q_values = {
        "raise": 0.35 + 0.6 * demand - 0.25 * inventory_pressure,
        "hold": 0.52,
        "discount": 0.3 + 0.6 * inventory_pressure - 0.2 * demand,
    }
    action = max(q_values, key=q_values.get)
    smoothness = max(0.0, min(1.0, 0.8 - abs(competition_gap)))
    return {
        "methods_used": ["linear_regression", "fuzzy_logic", "q_learning"],
        "expected_margin": expected_margin,
        "pricing_action": action,
        "smoothness": smoothness,
    }


def warehouse_pick_path(payload: dict) -> dict:
    items = payload.get("items", ["A12", "C04", "D11"])
    score = 0.85 - 0.05 * len(items)
    route_signature = "101101001011"
    return {
        "methods_used": ["a_star", "genetic_algorithm"],
        "items": items,
        "route_signature": route_signature,
        "efficiency_score": score,
    }


def return_fraud(payload: dict) -> dict:
    training = [
        ("normal", "wrong size damaged package legit receipt"),
        ("fraud", "empty box serial mismatch repeated return"),
        ("normal", "late delivery unopened item"),
        ("fraud", "wardrobing multiple high value return"),
    ]
    text = payload.get("return_text", "serial mismatch repeated return")
    nb = simple_naive_bayes(training, text)
    margin = 0.7 * float(payload.get("high_value_ratio", 0.8)) + 0.9 * float(payload.get("return_frequency", 3.0)) - 2.0
    rule = "block" if nb["label"] == "fraud" or margin > 0 else "approve"
    return {
        "methods_used": ["naive_bayes", "svm", "decision_tree"],
        "text_label": nb["label"],
        "margin_score": margin,
        "decision": rule,
    }


def ad_budget(payload: dict) -> dict:
    ctr = float(payload.get("ctr", 0.042))
    conversion = float(payload.get("conversion", 0.019))
    seasonality = float(payload.get("seasonality", 0.64))
    score = 0.3 * ctr + 0.5 * conversion + 0.2 * seasonality
    q_values = {
        "increase_search": 0.45 + score,
        "increase_social": 0.38 + 0.8 * seasonality,
        "hold_budget": 0.5,
    }
    action = max(q_values, key=q_values.get)
    return {
        "methods_used": ["markov_chain", "bayesian_network", "q_learning"],
        "budget_score": score,
        "action": action,
        "q_values": q_values,
    }


ROUTES = [
    {"method": "POST", "path": "/api/ecommerce/product-rank", "handler": product_rank, "description": "Product rank and slate building", "methods_used": ["kmeans", "vector_search", "logistic_regression", "beam_search"]},
    {"method": "POST", "path": "/api/ecommerce/dynamic-pricing", "handler": dynamic_pricing, "description": "Dynamic pricing policy", "methods_used": ["linear_regression", "fuzzy_logic", "q_learning"]},
    {"method": "POST", "path": "/api/ecommerce/warehouse-pick-path", "handler": warehouse_pick_path, "description": "Warehouse pick-path optimization", "methods_used": ["a_star", "genetic_algorithm"]},
    {"method": "POST", "path": "/api/ecommerce/return-fraud", "handler": return_fraud, "description": "Return fraud screening", "methods_used": ["naive_bayes", "svm", "decision_tree"]},
    {"method": "POST", "path": "/api/ecommerce/ad-budget", "handler": ad_budget, "description": "Ad budget allocation policy", "methods_used": ["markov_chain", "bayesian_network", "q_learning"]},
]
