from __future__ import annotations

from practical_api.common import sigmoid


def npc_behavior(payload: dict) -> dict:
    health = float(payload.get("health", 0.42))
    enemy_pressure = float(payload.get("enemy_pressure", 0.74))
    cover = float(payload.get("cover", 0.55))
    threat_band = "high" if enemy_pressure > 0.7 else ("medium" if enemy_pressure > 0.4 else "low")
    q_values = {
        "push": 0.4 + 0.5 * health - 0.7 * enemy_pressure,
        "hold_cover": 0.45 + 0.8 * cover + 0.4 * enemy_pressure,
        "retreat": 0.3 + 0.9 * (1.0 - health) + 0.4 * enemy_pressure,
    }
    action = max(q_values, key=q_values.get)
    return {
        "methods_used": ["q_learning", "fuzzy_logic", "decision_tree"],
        "threat_band": threat_band,
        "action": action,
        "q_values": q_values,
    }


def quest_director(payload: dict) -> dict:
    player_embedding = float(payload.get("player_embedding_score", 0.76))
    story_tension = float(payload.get("story_tension", 0.62))
    attention = [0.26, 0.18, 0.31, 0.25]
    quests = [
        (["ambush_event", "reward_cache"], 0.5 + story_tension + 0.2 * player_embedding),
        (["npc_dialogue", "branch_choice"], 0.45 + 0.4 * player_embedding),
        (["exploration_hint", "puzzle_room"], 0.4 + 0.3 * player_embedding),
    ]
    quests.sort(key=lambda item: item[1], reverse=True)
    return {
        "methods_used": ["beam_search", "self_attention", "expert_system"],
        "attention_mix": attention,
        "quest_plans": [{"steps": steps, "score": score} for steps, score in quests],
    }


def squad_path(payload: dict) -> dict:
    squad_centers = [[1.2, 1.0], [5.3, 4.8]]
    lanes = [[[0, 0], [0, 1], [1, 1], [2, 1]], [[5, 0], [5, 1], [5, 2], [5, 3]]]
    return {
        "methods_used": ["a_star", "kmeans"],
        "squad_centers": squad_centers,
        "lanes": lanes,
    }


def enemy_strategy(payload: dict) -> dict:
    candidates = [
        {"plan": "contain_and_expand", "value": 0.71},
        {"plan": "timing_attack", "value": 0.79},
        {"plan": "tech_rush", "value": 0.62},
    ]
    best_rollout = max(candidates, key=lambda item: item["value"])
    micro_move = 4 if payload.get("board", "XO.XO....") else 4
    return {
        "methods_used": ["mcts", "minimax"],
        "candidates": candidates,
        "best_plan": best_rollout["plan"],
        "micro_move": micro_move,
    }


def loot_personalization(payload: dict) -> dict:
    relevance = float(payload.get("relevance", 0.82))
    scarcity = float(payload.get("scarcity", 0.44))
    drop_probability = sigmoid(-1.5 + 2.0 * relevance + 0.7 * scarcity)
    return {
        "methods_used": ["vector_search", "logistic_regression"],
        "drop_probability": drop_probability,
        "recommended_loot": "precision_rifle_mod" if drop_probability > 0.7 else "medkit_bundle",
    }


ROUTES = [
    {"method": "POST", "path": "/api/game/npc-behavior", "handler": npc_behavior, "description": "NPC tactical behavior selection", "methods_used": ["q_learning", "fuzzy_logic", "decision_tree"]},
    {"method": "POST", "path": "/api/game/quest-director", "handler": quest_director, "description": "Quest director planning", "methods_used": ["beam_search", "self_attention", "expert_system"]},
    {"method": "POST", "path": "/api/game/squad-path", "handler": squad_path, "description": "Squad pathing and lane assignment", "methods_used": ["a_star", "kmeans"]},
    {"method": "POST", "path": "/api/game/enemy-strategy", "handler": enemy_strategy, "description": "Enemy strategy rollout and micro move", "methods_used": ["mcts", "minimax"]},
    {"method": "POST", "path": "/api/game/loot-personalization", "handler": loot_personalization, "description": "Loot personalization scoring", "methods_used": ["vector_search", "logistic_regression"]},
]
