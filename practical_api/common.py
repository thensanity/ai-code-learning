from __future__ import annotations

import math
import random
from heapq import heappop, heappush

RNG = random.Random(42)


def sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def split_words(text: str) -> list[str]:
    words = []
    current = []
    for ch in text.lower():
        if ch.isalpha():
            current.append(ch)
        elif current:
            words.append("".join(current))
            current = []
    if current:
        words.append("".join(current))
    return words


def triangle_membership(x: float, a: float, b: float, c: float) -> float:
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)


def astar_path(grid: list[str], start: tuple[int, int], goal: tuple[int, int]) -> list[tuple[int, int]]:
    def manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    rows, cols = len(grid), len(grid[0])
    frontier = [(manhattan(start, goal), 0, start)]
    best = [[10**9] * cols for _ in range(rows)]
    parent = [[(-1, -1) for _ in range(cols)] for _ in range(rows)]
    best[start[0]][start[1]] = 0

    while frontier:
        _, g, cur = heappop(frontier)
        r, c = cur
        if g != best[r][c]:
            continue
        if cur == goal:
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if nr < 0 or nc < 0 or nr >= rows or nc >= cols or grid[nr][nc] == "#":
                continue
            ng = g + 1
            if ng < best[nr][nc]:
                best[nr][nc] = ng
                parent[nr][nc] = (r, c)
                heappush(frontier, (ng + manhattan((nr, nc), goal), ng, (nr, nc)))

    path = []
    cur = goal
    while cur != start and cur != (-1, -1):
        path.append(cur)
        cur = parent[cur[0]][cur[1]]
    if cur == (-1, -1):
        return []
    path.append(start)
    return list(reversed(path))


def principal_component_3d(points: list[tuple[float, float, float]]) -> tuple[float, float, float]:
    mean = [sum(p[i] for p in points) / len(points) for i in range(3)]
    cov = [[0.0] * 3 for _ in range(3)]
    for p in points:
        centered = [p[i] - mean[i] for i in range(3)]
        for i in range(3):
            for j in range(3):
                cov[i][j] += centered[i] * centered[j]
    for i in range(3):
        for j in range(3):
            cov[i][j] /= max(1, len(points) - 1)
    v = [1.0, 1.0, 1.0]
    for _ in range(25):
        nxt = [
            cov[0][0] * v[0] + cov[0][1] * v[1] + cov[0][2] * v[2],
            cov[1][0] * v[0] + cov[1][1] * v[1] + cov[1][2] * v[2],
            cov[2][0] * v[0] + cov[2][1] * v[1] + cov[2][2] * v[2],
        ]
        norm = math.sqrt(sum(x * x for x in nxt))
        v = [x / norm for x in nxt]
    return v[0], v[1], v[2]


def kmeans_2(points: list[tuple[float, float]], iterations: int = 5) -> dict:
    centroids = [points[0], points[-1]]
    assignment = [0] * len(points)
    for _ in range(iterations):
        for i, point in enumerate(points):
            dists = [((point[0] - c[0]) ** 2 + (point[1] - c[1]) ** 2) for c in centroids]
            assignment[i] = dists.index(min(dists))
        centroids = []
        for k in range(2):
            cluster = [p for p, a in zip(points, assignment) if a == k]
            centroids.append(
                (
                    sum(p[0] for p in cluster) / len(cluster),
                    sum(p[1] for p in cluster) / len(cluster),
                )
            )
    return {"centroids": centroids, "assignment": assignment}


def simple_naive_bayes(training: list[tuple[str, str]], text: str) -> dict:
    vocab = set()
    class_count = {}
    word_count = {}
    total_words = {}
    for label, doc in training:
        class_count[label] = class_count.get(label, 0) + 1
        word_count.setdefault(label, {})
        total_words[label] = total_words.get(label, 0)
        for token in split_words(doc):
            vocab.add(token)
            word_count[label][token] = word_count[label].get(token, 0) + 1
            total_words[label] += 1
    scores = {}
    for label, count in class_count.items():
        score = math.log(count / len(training))
        for token in split_words(text):
            score += math.log((word_count[label].get(token, 0) + 1) / (total_words[label] + len(vocab)))
        scores[label] = score
    best = max(scores, key=scores.get)
    return {"label": best, "scores": scores}
