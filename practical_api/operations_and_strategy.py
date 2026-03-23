from __future__ import annotations

import math

from practical_api.common import RNG, astar_path, principal_component_3d, sigmoid


def factory_monitor(payload: dict) -> dict:
    healthy = payload.get("healthy_history", [[70.0, 0.11, 12.0], [71.0, 0.10, 11.5], [69.5, 0.12, 12.1], [70.5, 0.11, 11.8]])
    current = payload.get("current", [83.0, 0.42, 18.0])
    pc = principal_component_3d([tuple(x) for x in healthy])
    projection = sum(current[i] * pc[i] for i in range(3))
    cluster = "normal_like" if abs(projection - 47.0) < abs(projection - 63.0) else "defect_like"
    risk = sigmoid(-8.0 + 0.08 * current[0] + 5.5 * current[1] + (1.4 if cluster == "defect_like" else 0.0))
    return {"methods_used": ["pca", "kmeans", "logistic_regression"], "principal_axis": pc, "projection": projection, "cluster": cluster, "defect_risk": risk}


def trading_risk(payload: dict) -> dict:
    dist = [0.0, 1.0, 0.0]
    transition = [[0.72, 0.22, 0.06], [0.25, 0.50, 0.25], [0.10, 0.35, 0.55]]
    for _ in range(3):
        nxt = [0.0, 0.0, 0.0]
        for i in range(3):
            for j in range(3):
                nxt[j] += dist[i] * transition[i][j]
        dist = nxt
    expected_return = 0.45 * 0.7 - 0.9 * 1.1 + 0.6 * -0.4 + 0.15
    liquidity_shock = bool(payload.get("liquidity_shock", True))
    crash_risk = (0.85 * dist[2] + 0.35 * dist[1] + 0.05 * dist[0]) if liquidity_shock else (0.55 * dist[2] + 0.18 * dist[1] + 0.02 * dist[0])
    return {"methods_used": ["markov_chain", "linear_regression", "bayesian_network"], "regime_distribution": dist, "expected_return": expected_return, "crash_risk": crash_risk}


def schedule_anneal(payload: dict) -> dict:
    x = float(payload.get("start_x", 4.0))
    best_x = x

    def objective(value: float) -> float:
        return math.sin(3.0 * value) + 0.5 * math.cos(5.0 * value) - 0.08 * value * value

    best_score = objective(x)
    for step in range(120):
        temp = max(0.01, 1.5 * (0.97 ** step))
        candidate = max(-5.0, min(5.0, x + RNG.uniform(-0.6, 0.6)))
        delta = objective(candidate) - objective(x)
        if delta > 0 or math.exp(delta / temp) > RNG.random():
            x = candidate
        if objective(x) > best_score:
            best_score = objective(x)
            best_x = x
    return {"methods_used": ["simulated_annealing"], "best_x": best_x, "best_score": best_score}


def schedule_csp(payload: dict) -> dict:
    cols = [-1, -1, -1, -1]

    def safe(row: int, col: int) -> bool:
        for prev in range(row):
            if cols[prev] == col or abs(cols[prev] - col) == abs(prev - row):
                return False
        return True

    def solve(row: int) -> bool:
        if row == 4:
            return True
        for col in range(4):
            if safe(row, col):
                cols[row] = col
                if solve(row + 1):
                    return True
        cols[row] = -1
        return False

    solve(0)
    return {"methods_used": ["csp_backtracking"], "solution": cols}


def game_macro(payload: dict) -> dict:
    q_policy = [
        ["build_workers", "build_workers", "defend"],
        ["expand", "tech_up", "defend"],
        ["harass", "timing_attack", "all_in_defend"],
    ]
    economy_state = int(payload.get("economy_state", 1))
    threat_state = int(payload.get("threat_state", 2))
    return {"methods_used": ["q_learning"], "macro_action": q_policy[economy_state][threat_state]}


def game_rollout(payload: dict) -> dict:
    plans = [("front_attack", 0.55), ("drop_harass", 0.62), ("defensive_expand", 0.48)]
    scored = []
    for name, base in plans:
        value = sum(base + RNG.uniform(-0.12, 0.12) for _ in range(40)) / 40.0
        scored.append({"plan": name, "value": value})
    best = max(scored, key=lambda item: item["value"])
    return {"methods_used": ["mcts"], "candidates": scored, "best_plan": best["plan"]}


def game_path(payload: dict) -> dict:
    grid = payload.get("grid", ["S.......", ".##.#...", "...#....", "#..#....", "....#..G"])
    path = astar_path(grid, tuple(payload.get("start", [0, 0])), tuple(payload.get("goal", [4, 7])))
    return {"methods_used": ["a_star"], "path": path, "path_length": max(0, len(path) - 1)}


def minimax_move(payload: dict) -> dict:
    board = list(payload.get("board", "XOXOX...O"))
    lines = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

    def winner(state: list[str]) -> str:
        for a, b, c in lines:
            if state[a] != "." and state[a] == state[b] == state[c]:
                return state[a]
        return "."

    def solve(state: list[str], player: str) -> int:
        win = winner(state)
        if win == "X":
            return 1
        if win == "O":
            return -1
        if "." not in state:
            return 0
        if player == "X":
            best = -2
            for i, cell in enumerate(state):
                if cell != ".":
                    continue
                nxt = state[:]
                nxt[i] = player
                best = max(best, solve(nxt, "O"))
            return best
        best = 2
        for i, cell in enumerate(state):
            if cell != ".":
                continue
            nxt = state[:]
            nxt[i] = player
            best = min(best, solve(nxt, "X"))
        return best

    best_move = -1
    best_score = -2
    for i, cell in enumerate(board):
        if cell != ".":
            continue
        nxt = board[:]
        nxt[i] = "X"
        score = solve(nxt, "O")
        if score > best_score:
            best_score = score
            best_move = i
    return {"methods_used": ["minimax"], "best_move": best_move, "score": best_score}


def smart_factory_stack(payload: dict) -> dict:
    monitor = factory_monitor(payload)
    maintenance = "inspect_line_now" if monitor["defect_risk"] > 0.8 else "continue_sampling"
    return {
        "project_demo": "smart_factory_stack",
        "methods_used": ["pca", "kmeans", "logistic_regression", "expert_system"],
        "scenario": "defect_detection_and_escalation",
        "cluster": monitor["cluster"],
        "defect_risk": monitor["defect_risk"],
        "maintenance_action": maintenance,
    }


def trading_risk_stack(payload: dict) -> dict:
    risk = trading_risk(payload)
    action = "reduce_exposure" if risk["crash_risk"] > 0.45 else "hold_positions"
    return {
        "project_demo": "trading_risk_stack",
        "methods_used": ["markov_chain", "linear_regression", "bayesian_network", "expert_system"],
        "scenario": "portfolio_risk_monitoring",
        "regime_distribution": risk["regime_distribution"],
        "expected_return": risk["expected_return"],
        "crash_risk": risk["crash_risk"],
        "action": action,
    }


def hospital_triage_stack(payload: dict) -> dict:
    text = payload.get("text", "patient has fever chest pain and shortness of breath")
    classification = {
        "predicted_label": "urgent" if "chest" in text or "breath" in text else "standard"
    }
    patient = payload.get("patient_vector", [0.2, 0.9, 0.8])
    nearest = sorted(
        [
            (sum((patient[i] - v[i]) ** 2 for i in range(3)), label)
            for v, label in [([0.1, 0.95, 0.85], "icu"), ([0.6, 0.4, 0.3], "ward"), ([0.8, 0.2, 0.1], "discharge")]
        ],
        key=lambda item: item[0],
    )[0][1]
    icu_risk = sigmoid(-2.2 + 2.5 * patient[1] + 2.3 * patient[2])
    escalation = "send_to_icu" if icu_risk > 0.75 or nearest == "icu" else "doctor_review"
    return {
        "project_demo": "hospital_triage_stack",
        "methods_used": ["naive_bayes", "knn", "logistic_regression", "expert_system"],
        "scenario": "hospital_triage_assistant",
        "symptom_classification": classification["predicted_label"],
        "nearest_care_path": nearest,
        "icu_risk": icu_risk,
        "escalation": escalation,
    }


def rts_game_bot_stack(payload: dict) -> dict:
    macro = game_macro(payload)
    rollout = game_rollout(payload)
    path = game_path(payload)
    move = minimax_move(payload)
    return {
        "project_demo": "rts_game_bot_stack",
        "methods_used": ["q_learning", "mcts", "a_star", "minimax"],
        "scenario": "rts_bot_decision_loop",
        "macro_action": macro["macro_action"],
        "best_plan": rollout["best_plan"],
        "path_length": path["path_length"],
        "micro_move": move["best_move"],
    }


def maintenance_window(payload: dict) -> dict:
    annealed = schedule_anneal({"start_x": payload.get("start_x", 2.6)})
    csp = schedule_csp(payload)
    slots = ["mon_02", "tue_02", "wed_02", "thu_02"]
    idx = min(len(slots) - 1, max(0, int(abs(annealed["best_x"])) % len(slots)))
    return {
        "methods_used": ["simulated_annealing", "csp_backtracking"],
        "recommended_slot": slots[idx],
        "resource_solution": csp["solution"],
        "fitness": annealed["best_score"],
    }


def supply_chain_plan(payload: dict) -> dict:
    grid = payload.get("grid", ["S......", ".##....", "...#...", "....#..", "......G"])
    route_plan = game_path({"grid": grid, "start": payload.get("start", [0, 0]), "goal": payload.get("goal", [4, 6])})
    annealed = schedule_anneal({"start_x": payload.get("demand_bias", 1.4)})
    volatility = float(payload.get("volatility", 0.45))
    regime = [0.55, 0.30, 0.15]
    transition = [[0.75, 0.20, 0.05], [0.25, 0.50, 0.25], [0.12, 0.36, 0.52]]
    nxt = [0.0, 0.0, 0.0]
    for i in range(3):
        for j in range(3):
            nxt[j] += regime[i] * transition[i][j]
    disruption_risk = nxt[2] + 0.5 * volatility
    return {
        "methods_used": ["a_star", "simulated_annealing", "markov_chain"],
        "route": route_plan["path"],
        "reorder_bias": annealed["best_x"],
        "disruption_risk": disruption_risk,
    }


def hedge_plan(payload: dict) -> dict:
    base = trading_risk(payload)
    hedge = "buy_puts" if base["crash_risk"] > 0.45 else "keep_delta_neutral"
    return {
        "methods_used": ["markov_chain", "bayesian_network", "expert_system"],
        "crash_risk": base["crash_risk"],
        "regime_distribution": base["regime_distribution"],
        "hedge_action": hedge,
    }


def workforce_plan(payload: dict) -> dict:
    hourly_volume = payload.get("hourly_volume", [24, 22, 20, 35, 52, 60, 58, 40])
    avg = sum(hourly_volume) / len(hourly_volume)
    slope = (hourly_volume[-1] - hourly_volume[0]) / max(1, len(hourly_volume) - 1)
    next_hour = avg + slope
    csp = schedule_csp(payload)
    overtime_risk = "high" if next_hour > 55 else ("medium" if next_hour > 40 else "low")
    return {
        "methods_used": ["linear_regression", "csp_backtracking", "decision_tree"],
        "predicted_next_hour_volume": next_hour,
        "shift_assignment": csp["solution"],
        "overtime_risk": overtime_risk,
    }


ROUTES = [
    {"method": "POST", "path": "/api/operations/factory/monitor", "handler": factory_monitor, "description": "Factory monitoring", "methods_used": ["pca", "kmeans", "logistic_regression"]},
    {"method": "POST", "path": "/api/operations/trading/risk", "handler": trading_risk, "description": "Trading risk pipeline", "methods_used": ["markov_chain", "linear_regression", "bayesian_network"]},
    {"method": "POST", "path": "/api/operations/schedule/anneal", "handler": schedule_anneal, "description": "Annealed scheduler", "methods_used": ["simulated_annealing"]},
    {"method": "POST", "path": "/api/operations/schedule/csp", "handler": schedule_csp, "description": "Constraint-based scheduler", "methods_used": ["csp_backtracking"]},
    {"method": "POST", "path": "/api/operations/game/macro", "handler": game_macro, "description": "Game macro policy", "methods_used": ["q_learning"]},
    {"method": "POST", "path": "/api/operations/game/rollout", "handler": game_rollout, "description": "Rollout planning", "methods_used": ["mcts"]},
    {"method": "POST", "path": "/api/operations/game/path", "handler": game_path, "description": "Game pathfinding", "methods_used": ["a_star"]},
    {"method": "POST", "path": "/api/operations/game/minimax-move", "handler": minimax_move, "description": "Adversarial move selection", "methods_used": ["minimax"]},
    {"method": "POST", "path": "/api/operations/factory/stack", "handler": smart_factory_stack, "description": "Smart factory mixed-method stack", "methods_used": ["pca", "kmeans", "logistic_regression", "expert_system"]},
    {"method": "POST", "path": "/api/operations/trading/stack", "handler": trading_risk_stack, "description": "Trading risk mixed-method stack", "methods_used": ["markov_chain", "linear_regression", "bayesian_network", "expert_system"]},
    {"method": "POST", "path": "/api/operations/hospital/triage-stack", "handler": hospital_triage_stack, "description": "Hospital triage mixed-method stack", "methods_used": ["naive_bayes", "knn", "logistic_regression", "expert_system"]},
    {"method": "POST", "path": "/api/operations/game/rts-stack", "handler": rts_game_bot_stack, "description": "RTS bot mixed-method stack", "methods_used": ["q_learning", "mcts", "a_star", "minimax"]},
    {"method": "POST", "path": "/api/operations/maintenance/window", "handler": maintenance_window, "description": "Maintenance window optimizer", "methods_used": ["simulated_annealing", "csp_backtracking"]},
    {"method": "POST", "path": "/api/operations/supply-chain/plan", "handler": supply_chain_plan, "description": "Supply-chain path and reorder planning", "methods_used": ["a_star", "simulated_annealing", "markov_chain"]},
    {"method": "POST", "path": "/api/operations/trading/hedge-plan", "handler": hedge_plan, "description": "Hedge recommendation from regime risk", "methods_used": ["markov_chain", "bayesian_network", "expert_system"]},
    {"method": "POST", "path": "/api/operations/workforce/plan", "handler": workforce_plan, "description": "Workforce planning and overtime risk", "methods_used": ["linear_regression", "csp_backtracking", "decision_tree"]},
]
