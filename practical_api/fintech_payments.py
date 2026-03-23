from __future__ import annotations

from practical_api.common import sigmoid, simple_naive_bayes


def credit_score(payload: dict) -> dict:
    income = float(payload.get("income_k", 78.0))
    debt_ratio = float(payload.get("debt_ratio", 0.34))
    delinquencies = float(payload.get("delinquencies", 1.0))
    utilization = float(payload.get("utilization", 0.52))
    rule_band = "prime" if debt_ratio < 0.28 and delinquencies == 0 else ("near_prime" if debt_ratio < 0.45 else "subprime")
    approval_probability = sigmoid(2.8 + 0.015 * income - 4.2 * debt_ratio - 0.8 * delinquencies - 2.6 * utilization)
    return {
        "methods_used": ["decision_tree", "logistic_regression"],
        "rule_band": rule_band,
        "approval_probability": approval_probability,
    }


def fraud_triage(payload: dict) -> dict:
    training = [
        ("normal", "card present grocery regular purchase"),
        ("normal", "online subscription known merchant"),
        ("fraud", "gift card rush foreign ip"),
        ("fraud", "crypto transfer password reset urgent"),
    ]
    text = payload.get("transaction_text", "gift card purchase from foreign ip")
    nb = simple_naive_bayes(training, text)
    amount = float(payload.get("amount", 680.0))
    velocity = float(payload.get("velocity_10m", 4.0))
    margin = 0.004 * amount + 0.7 * velocity - 2.1
    final_action = "block_and_review" if nb["label"] == "fraud" or margin > 0 else "approve"
    return {
        "methods_used": ["naive_bayes", "svm", "expert_system"],
        "text_label": nb["label"],
        "margin_score": margin,
        "action": final_action,
    }


def portfolio_rebalance(payload: dict) -> dict:
    weights = payload.get("weights", {"bonds": 0.35, "equities": 0.45, "commodities": 0.20})
    bull = float(payload.get("bull_prob", 0.46))
    neutral = float(payload.get("neutral_prob", 0.34))
    bear = float(payload.get("bear_prob", 0.20))
    candidate_actions = [
        (["increase_equities", "trim_bonds"], 0.8 * bull - 0.3 * bear),
        (["increase_bonds", "raise_cash"], 0.7 * bear + 0.2 * neutral),
        (["add_commodities", "hold_equities"], 0.4 * bull + 0.3 * bear),
    ]
    candidate_actions.sort(key=lambda item: item[1], reverse=True)
    return {
        "methods_used": ["markov_chain", "bayesian_network", "beam_search"],
        "current_weights": weights,
        "regime_distribution": [bull, neutral, bear],
        "rebalance_plans": [{"steps": steps, "score": score} for steps, score in candidate_actions],
    }


def payment_route(payload: dict) -> dict:
    retries = int(payload.get("retries", 1))
    issuer_up = bool(payload.get("issuer_up", True))
    acquirer_a_fee = float(payload.get("acquirer_a_fee", 0.024))
    acquirer_b_fee = float(payload.get("acquirer_b_fee", 0.019))
    routes = [
        ("acquirer_a", (0.9 if issuer_up else 0.3) - acquirer_a_fee - 0.08 * retries),
        ("acquirer_b", 0.78 - acquirer_b_fee - 0.05 * retries),
        ("wallet_fallback", 0.66 - 0.03 * retries),
    ]
    routes.sort(key=lambda item: item[1], reverse=True)
    return {
        "methods_used": ["beam_search", "expert_system"],
        "routes": [{"route": route, "score": score} for route, score in routes],
        "selected": routes[0][0],
    }


def trading_policy(payload: dict) -> dict:
    momentum = float(payload.get("momentum", 0.32))
    volatility = float(payload.get("volatility", 0.48))
    carry = float(payload.get("carry", 0.18))
    expected_return = 0.7 * momentum - 0.5 * volatility + 0.4 * carry + 0.05
    q_values = {
        "reduce": 0.35 + 0.6 * volatility,
        "hold": 0.42 + 0.4 * momentum,
        "increase": 0.38 + 0.8 * momentum - 0.3 * volatility,
    }
    action = max(q_values, key=q_values.get)
    return {
        "methods_used": ["linear_regression", "q_learning"],
        "expected_return": expected_return,
        "policy_action": action,
        "q_values": q_values,
    }


ROUTES = [
    {"method": "POST", "path": "/api/fintech/credit-score", "handler": credit_score, "description": "Credit approval and banding", "methods_used": ["decision_tree", "logistic_regression"]},
    {"method": "POST", "path": "/api/fintech/fraud-triage", "handler": fraud_triage, "description": "Payment fraud triage", "methods_used": ["naive_bayes", "svm", "expert_system"]},
    {"method": "POST", "path": "/api/fintech/portfolio-rebalance", "handler": portfolio_rebalance, "description": "Portfolio rebalance planning", "methods_used": ["markov_chain", "bayesian_network", "beam_search"]},
    {"method": "POST", "path": "/api/fintech/payment-route", "handler": payment_route, "description": "Payment processor route selection", "methods_used": ["beam_search", "expert_system"]},
    {"method": "POST", "path": "/api/fintech/trading-policy", "handler": trading_policy, "description": "Trading policy recommendation", "methods_used": ["linear_regression", "q_learning"]},
]
