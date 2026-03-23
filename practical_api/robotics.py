from __future__ import annotations

from practical_api.common import RNG, astar_path, kmeans_2, sigmoid, triangle_membership


def localize(payload: dict) -> dict:
    measurements = payload.get("measurements", [[0.1, 0.0], [0.9, 0.3], [2.1, 1.0], [2.8, 2.1], [4.2, 3.0]])
    estimate = [0.0, 0.0]
    variance = [1.0, 1.0]
    states = []
    for measurement in measurements:
        for axis in range(2):
            variance[axis] += 0.2
            gain = variance[axis] / (variance[axis] + 0.25)
            estimate[axis] += gain * (measurement[axis] - estimate[axis])
            variance[axis] *= 1.0 - gain
        states.append({"measurement": measurement, "estimate": estimate[:]})
    return {"methods_used": ["kalman_filter"], "trajectory": states, "final_estimate": estimate}


def plan_path(payload: dict) -> dict:
    grid = payload.get("grid", ["......", ".##...", ".##.#.", "...#..", ".#....", ".....G"])
    start = tuple(payload.get("start", [0, 0]))
    goal = tuple(payload.get("goal", [5, 5]))
    path = astar_path(grid, start, goal)
    return {"methods_used": ["a_star"], "path": path, "path_length": max(0, len(path) - 1)}


def control_speed(payload: dict) -> dict:
    obstacle_distance = float(payload.get("obstacle_distance", 1.4))
    corner_sharpness = float(payload.get("corner_sharpness", 0.65))
    near = triangle_membership(obstacle_distance, 0.0, 0.8, 2.0)
    medium_turn = triangle_membership(corner_sharpness, 0.2, 0.5, 0.8)
    sharp_turn = triangle_membership(corner_sharpness, 0.6, 1.0, 1.3)
    slow = max(near, sharp_turn)
    medium = medium_turn
    fast = max(0.0, 1.0 - max(slow, medium))
    speed = (slow * 0.25 + medium * 0.55 + fast * 0.9) / (slow + medium + fast)
    return {"methods_used": ["fuzzy_logic"], "memberships": {"slow": slow, "medium": medium, "fast": fast}, "recommended_speed": speed}


def task_clusters(payload: dict) -> dict:
    points = payload.get("points", [[1.0, 1.2], [1.3, 0.8], [0.8, 1.0], [1.1, 1.5], [5.1, 4.8], [4.9, 5.2], [5.4, 5.0], [4.7, 4.6]])
    result = kmeans_2([tuple(p) for p in points])
    return {"methods_used": ["kmeans"], **result}


def evolve_route(payload: dict) -> dict:
    target = payload.get("target_signature", "101101011010")
    population = ["".join("1" if RNG.random() < 0.5 else "0" for _ in target) for _ in range(30)]

    def fitness(bits: str) -> int:
        return sum(1 for a, b in zip(bits, target) if a == b)

    def select_parent(pop: list[str]) -> str:
        best = pop[int(RNG.random() * len(pop))]
        for _ in range(2):
            challenger = pop[int(RNG.random() * len(pop))]
            if fitness(challenger) > fitness(best):
                best = challenger
        return best

    best = population[0]
    for _ in range(40):
        current_best = max(population, key=fitness)
        if fitness(current_best) > fitness(best):
            best = current_best
        next_generation = [current_best]
        while len(next_generation) < len(population):
            p1 = select_parent(population)
            p2 = select_parent(population)
            cut = 1 + int(RNG.random() * (len(target) - 2))
            child = list(p1[:cut] + p2[cut:])
            for i in range(len(child)):
                if RNG.random() < 0.02:
                    child[i] = "0" if child[i] == "1" else "1"
            next_generation.append("".join(child))
        population = next_generation
    return {"methods_used": ["genetic_algorithm"], "best_signature": best, "fitness": fitness(best)}


def diagnose(payload: dict) -> dict:
    facts = set(payload.get("facts", ["battery_low", "lidar_noisy", "path_blocked"]))
    suggestions = []
    if {"battery_low", "path_blocked"}.issubset(facts):
        suggestions.append("return_to_charge")
    if {"lidar_noisy", "path_blocked"}.issubset(facts):
        suggestions.append("slow_and_relocalize")
    return {"methods_used": ["expert_system"], "facts": sorted(facts), "suggestions": suggestions}


def robotics_stack(payload: dict) -> dict:
    localization = localize(payload)
    path_plan = plan_path(payload)
    speed_plan = control_speed(payload)
    diagnosis = diagnose(payload)
    return {
        "project_demo": "robotics_stack",
        "methods_used": ["kalman_filter", "a_star", "fuzzy_logic", "expert_system"],
        "scenario": "warehouse_robot_navigation",
        "localization": localization["final_estimate"],
        "path": path_plan["path"],
        "recommended_speed": speed_plan["recommended_speed"],
        "safety_actions": diagnosis["suggestions"],
    }


def fleet_assign(payload: dict) -> dict:
    grid = payload.get("grid", ["........", ".##..#..", "........", "...#....", ".....#..", "........"])
    robots = payload.get("robots", [[0, 0], [5, 0]])
    pickups = payload.get("pickups", [[1.0, 5.0], [1.0, 6.0], [4.0, 4.0], [5.0, 6.0]])
    clustered = kmeans_2([tuple(point) for point in pickups])

    def nearest_open_cell(goal: list[int]) -> list[int]:
        candidates = []
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] == "#":
                    continue
                distance = abs(r - goal[0]) + abs(c - goal[1])
                candidates.append((distance, [r, c]))
        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]

    assignments = []
    for centroid in clustered["centroids"]:
        goal = [max(0, min(len(grid) - 1, int(round(centroid[0])))), max(0, min(len(grid[0]) - 1, int(round(centroid[1]))))]
        if grid[goal[0]][goal[1]] == "#":
            goal = nearest_open_cell(goal)
        robot = min(robots, key=lambda pos: abs(pos[0] - goal[0]) + abs(pos[1] - goal[1]))
        path = astar_path(grid, tuple(robot), tuple(goal))
        assignments.append({"robot": robot, "goal": goal, "path": path, "path_length": max(0, len(path) - 1)})
    return {
        "methods_used": ["kmeans", "a_star"],
        "cluster_centroids": clustered["centroids"],
        "assignments": assignments,
    }


def collision_watch(payload: dict) -> dict:
    distance = float(payload.get("distance", 1.1))
    closing_speed = float(payload.get("closing_speed", 0.8))
    visibility = float(payload.get("visibility", 0.55))
    margin = 1.2 - 0.9 * distance + 1.4 * closing_speed - 0.7 * visibility
    near = triangle_membership(distance, 0.0, 0.7, 1.8)
    medium_closing = triangle_membership(closing_speed, 0.2, 0.7, 1.2)
    poor_visibility = triangle_membership(1.0 - visibility, 0.1, 0.5, 0.9)
    brake_pressure = max(near, medium_closing, poor_visibility)
    return {
        "methods_used": ["svm", "fuzzy_logic"],
        "margin_score": margin,
        "collision_label": "unsafe" if margin > 0 else "safe",
        "brake_pressure": brake_pressure,
    }


def mission_planner(payload: dict) -> dict:
    facts = set(payload.get("facts", ["battery_ok", "priority_delivery", "aisle_busy"]))
    route_code = payload.get("route_code", "101011011001")
    evolved = evolve_route({"target_signature": route_code})
    route_plan = plan_path(payload)
    urgency = 1.0 if "priority_delivery" in facts else 0.4
    congestion = 1.0 if "aisle_busy" in facts else 0.2
    delay_risk = sigmoid(-2.5 + 1.8 * urgency + 1.4 * congestion + 0.15 * route_plan["path_length"])
    actions = []
    if delay_risk > 0.7:
        actions.append("dispatch_backup_robot")
    if "battery_low" in facts:
        actions.append("insert_charge_stop")
    return {
        "methods_used": ["genetic_algorithm", "a_star", "logistic_regression", "expert_system"],
        "best_route_signature": evolved["best_signature"],
        "path_length": route_plan["path_length"],
        "delay_risk": delay_risk,
        "actions": actions or ["continue_mission"],
    }


ROUTES = [
    {"method": "POST", "path": "/api/robotics/localize", "handler": localize, "description": "Kalman-style localization", "methods_used": ["kalman_filter"]},
    {"method": "POST", "path": "/api/robotics/plan-path", "handler": plan_path, "description": "A* path planning", "methods_used": ["a_star"]},
    {"method": "POST", "path": "/api/robotics/control-speed", "handler": control_speed, "description": "Fuzzy speed control", "methods_used": ["fuzzy_logic"]},
    {"method": "POST", "path": "/api/robotics/task-clusters", "handler": task_clusters, "description": "Task clustering", "methods_used": ["kmeans"]},
    {"method": "POST", "path": "/api/robotics/evolve-route", "handler": evolve_route, "description": "Genetic route optimization", "methods_used": ["genetic_algorithm"]},
    {"method": "POST", "path": "/api/robotics/diagnose", "handler": diagnose, "description": "Rule-based diagnostics", "methods_used": ["expert_system"]},
    {"method": "POST", "path": "/api/robotics/warehouse-stack", "handler": robotics_stack, "description": "Warehouse robot mixed-method stack", "methods_used": ["kalman_filter", "a_star", "fuzzy_logic", "expert_system"]},
    {"method": "POST", "path": "/api/robotics/fleet-assign", "handler": fleet_assign, "description": "Fleet assignment and dispatch", "methods_used": ["kmeans", "a_star"]},
    {"method": "POST", "path": "/api/robotics/collision-watch", "handler": collision_watch, "description": "Robot collision risk and brake suggestion", "methods_used": ["svm", "fuzzy_logic"]},
    {"method": "POST", "path": "/api/robotics/mission-planner", "handler": mission_planner, "description": "Mission planning with delay-risk control", "methods_used": ["genetic_algorithm", "a_star", "logistic_regression", "expert_system"]},
]
