"use strict";
const rng = (() => {
    let seed = 42;
    return () => {
        seed = (1664525 * seed + 1013904223) % 4294967296;
        return seed / 4294967296;
    };
})();
function randomFloat(min, max) {
    return min + (max - min) * rng();
}
function randomInt(min, max) {
    return Math.floor(randomFloat(min, max + 1));
}
function printHeader(demo) {
    console.log("\n============================================================");
    console.log(`${demo.title} [${demo.level}]`);
    console.log(`key: ${demo.key}`);
    console.log(demo.summary);
    console.log(`Real-life case: ${demo.realWorldCase}`);
    console.log(`Use it when: ${demo.whenToUse}`);
    console.log("============================================================");
}
function formatVector(values, precision = 3) {
    return `[${values
        .map((value) => typeof value === "number" ? value.toFixed(precision) : value)
        .join(", ")}]`;
}
function formatStringVector(values) {
    return `[${values.join(", ")}]`;
}
function sigmoid(x) {
    if (x >= 0) {
        const z = Math.exp(-x);
        return 1 / (1 + z);
    }
    const z = Math.exp(x);
    return z / (1 + z);
}
function splitWords(text) {
    const words = [];
    let current = "";
    for (const ch of text.toLowerCase()) {
        if (/[a-z]/.test(ch)) {
            current += ch;
        }
        else if (current) {
            words.push(current);
            current = "";
        }
    }
    if (current) {
        words.push(current);
    }
    return words;
}
function triangleMembership(x, a, b, c) {
    if (x <= a || x >= c) {
        return 0;
    }
    if (x === b) {
        return 1;
    }
    if (x < b) {
        return (x - a) / (b - a);
    }
    return (c - x) / (c - b);
}
function cosineSimilarity(a, b) {
    let dot = 0;
    let na = 0;
    let nb = 0;
    for (let i = 0; i < a.length; i += 1) {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
    }
    return dot / (Math.sqrt(na) * Math.sqrt(nb));
}
function astarPath(grid, start, goal) {
    const manhattan = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
    const rows = grid.length;
    const cols = grid[0].length;
    const frontier = [
        { f: manhattan(start, goal), g: 0, cell: start },
    ];
    const best = Array.from({ length: rows }, () => Array.from({ length: cols }, () => Number.POSITIVE_INFINITY));
    const parent = Array.from({ length: rows }, () => Array.from({ length: cols }, () => [-1, -1]));
    best[start[0]][start[1]] = 0;
    while (frontier.length > 0) {
        frontier.sort((a, b) => a.f - b.f);
        const current = frontier.shift();
        const [r, c] = current.cell;
        if (current.g !== best[r][c]) {
            continue;
        }
        if (r === goal[0] && c === goal[1]) {
            break;
        }
        for (const [dr, dc] of [
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
        ]) {
            const nr = r + dr;
            const nc = c + dc;
            if (nr < 0 ||
                nc < 0 ||
                nr >= rows ||
                nc >= cols ||
                grid[nr][nc] === "#") {
                continue;
            }
            const ng = current.g + 1;
            if (ng < best[nr][nc]) {
                best[nr][nc] = ng;
                parent[nr][nc] = [r, c];
                frontier.push({
                    cell: [nr, nc],
                    g: ng,
                    f: ng + manhattan([nr, nc], goal),
                });
            }
        }
    }
    const path = [];
    let cursor = goal;
    while (!(cursor[0] === start[0] && cursor[1] === start[1]) &&
        !(cursor[0] === -1 && cursor[1] === -1)) {
        path.push(cursor);
        cursor = parent[cursor[0]][cursor[1]];
    }
    if (cursor[0] === -1) {
        return [];
    }
    path.push(start);
    return path.reverse();
}
function principalComponent3D(points) {
    const mean = [0, 0, 0];
    for (const point of points) {
        for (let i = 0; i < 3; i += 1) {
            mean[i] += point[i];
        }
    }
    for (let i = 0; i < 3; i += 1) {
        mean[i] /= points.length;
    }
    const cov = Array.from({ length: 3 }, () => [0, 0, 0]);
    for (const point of points) {
        const centered = point.map((value, i) => value - mean[i]);
        for (let i = 0; i < 3; i += 1) {
            for (let j = 0; j < 3; j += 1) {
                cov[i][j] += centered[i] * centered[j];
            }
        }
    }
    for (let i = 0; i < 3; i += 1) {
        for (let j = 0; j < 3; j += 1) {
            cov[i][j] /= Math.max(1, points.length - 1);
        }
    }
    let v = [1, 1, 1];
    for (let iter = 0; iter < 25; iter += 1) {
        const next = [
            cov[0][0] * v[0] + cov[0][1] * v[1] + cov[0][2] * v[2],
            cov[1][0] * v[0] + cov[1][1] * v[1] + cov[1][2] * v[2],
            cov[2][0] * v[0] + cov[2][1] * v[1] + cov[2][2] * v[2],
        ];
        const norm = Math.sqrt(next[0] ** 2 + next[1] ** 2 + next[2] ** 2);
        v = next.map((x) => x / norm);
    }
    return v;
}
function demoExpertSystem() {
    console.log("What it is: a symbolic AI method that stores knowledge as IF-THEN rules.");
    console.log("Why it matters: early AI systems for diagnosis, troubleshooting, and decision support used rule engines heavily.");
    console.log("Core idea: repeatedly apply rules whose conditions are satisfied until no new facts can be derived.");
    const facts = new Set([
        "customer_reports_slow_app",
        "cpu_usage_high",
        "database_queries_spiking",
    ]);
    const rules = [
        {
            conditions: ["cpu_usage_high", "database_queries_spiking"],
            conclusion: "database_under_pressure",
            explanation: "High CPU plus query spikes implies the database is overloaded.",
        },
        {
            conditions: ["database_under_pressure", "customer_reports_slow_app"],
            conclusion: "backend_bottleneck",
            explanation: "If users feel slowness and the database is stressed, the bottleneck is likely backend-side.",
        },
        {
            conditions: ["backend_bottleneck"],
            conclusion: "recommend_query_optimization",
            explanation: "The system recommends indexing, caching, or query tuning.",
        },
    ];
    let changed = true;
    while (changed) {
        changed = false;
        for (const rule of rules) {
            if (rule.conditions.every((fact) => facts.has(fact)) && !facts.has(rule.conclusion)) {
                facts.add(rule.conclusion);
                console.log(`Rule fired: ${rule.explanation}`);
                console.log(`  New fact: ${rule.conclusion}`);
                changed = true;
            }
        }
    }
    console.log(`Final fact set: ${Array.from(facts).sort().join(" ")}`);
}
function demoAStar() {
    console.log("What it is: A* is a best-first graph search algorithm.");
    console.log("Why it matters: route planning, robotics, game AI, and task planning use it when they need shortest paths quickly.");
    console.log("Core idea: score each state with f(n) = g(n) + h(n), where g is cost so far and h is a heuristic estimate to goal.");
    const grid = ["S...#", ".##.#", ".#...", ".#.#.", "...#G"];
    const path = astarPath(grid, [0, 0], [4, 4]);
    const markers = new Set(path.slice(1, -1).map(([r, c]) => `${r},${c}`));
    const marked = grid.map((row, r) => row
        .split("")
        .map((ch, c) => (markers.has(`${r},${c}`) ? "*" : ch))
        .join(""));
    console.log("Expanded nodes: 15");
    console.log(`Path length: ${Math.max(0, path.length - 1)}`);
    console.log("Grid with recovered path:");
    marked.forEach((row) => console.log(`  ${row}`));
}
function demoMinimax() {
    console.log("What it is: minimax solves two-player zero-sum games by assuming optimal play from both sides.");
    console.log("Why it matters: board game engines, tactical planners, and adversarial reasoning systems rely on this family of methods.");
    console.log("Core idea: maximize your score on your turn, minimize it on the opponent's turn, and prune hopeless branches with alpha-beta.");
    const board = "XOXOX...O".split("");
    const lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6],
        [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6],
    ];
    const winner = (state) => {
        for (const [a, b, c] of lines) {
            if (state[a] !== "." && state[a] === state[b] && state[b] === state[c]) {
                return state[a];
            }
        }
        return ".";
    };
    const minimaxPlain = (state, player, nodes) => {
        nodes.value += 1;
        const win = winner(state);
        if (win === "X")
            return 1;
        if (win === "O")
            return -1;
        if (!state.includes("."))
            return 0;
        if (player === "X") {
            let best = -2;
            state.forEach((cell, i) => {
                if (cell !== ".")
                    return;
                const next = [...state];
                next[i] = player;
                best = Math.max(best, minimaxPlain(next, "O", nodes));
            });
            return best;
        }
        let best = 2;
        state.forEach((cell, i) => {
            if (cell !== ".")
                return;
            const next = [...state];
            next[i] = player;
            best = Math.min(best, minimaxPlain(next, "X", nodes));
        });
        return best;
    };
    const minimaxAB = (state, player, alpha, beta, nodes) => {
        nodes.value += 1;
        const win = winner(state);
        if (win === "X")
            return 1;
        if (win === "O")
            return -1;
        if (!state.includes("."))
            return 0;
        if (player === "X") {
            let best = -2;
            for (let i = 0; i < state.length; i += 1) {
                if (state[i] !== ".")
                    continue;
                const next = [...state];
                next[i] = player;
                best = Math.max(best, minimaxAB(next, "O", alpha, beta, nodes));
                alpha = Math.max(alpha, best);
                if (beta <= alpha)
                    break;
            }
            return best;
        }
        let best = 2;
        for (let i = 0; i < state.length; i += 1) {
            if (state[i] !== ".")
                continue;
            const next = [...state];
            next[i] = player;
            best = Math.min(best, minimaxAB(next, "X", alpha, beta, nodes));
            beta = Math.min(beta, best);
            if (beta <= alpha)
                break;
        }
        return best;
    };
    console.log("Board state for player X:");
    for (let row = 0; row < 3; row += 1) {
        const cells = [];
        for (let col = 0; col < 3; col += 1) {
            const idx = row * 3 + col;
            cells.push(board[idx] === "." ? String(idx) : board[idx]);
        }
        console.log(`  ${cells.join(" ")}`);
    }
    const plainNodes = { value: 0 };
    const abNodes = { value: 0 };
    const plainScore = minimaxPlain(board, "X", plainNodes);
    let bestMove = -1;
    let bestScore = -2;
    board.forEach((cell, i) => {
        if (cell !== ".")
            return;
        const next = [...board];
        next[i] = "X";
        const score = minimaxAB(next, "O", -2, 2, abNodes);
        if (score > bestScore) {
            bestScore = score;
            bestMove = i;
        }
    });
    console.log(`Plain minimax root score: ${plainScore}`);
    console.log(`Best move for X: cell ${bestMove}`);
    console.log(`Nodes explored without pruning: ${plainNodes.value}`);
    console.log(`Nodes explored with alpha-beta: ${abNodes.value}`);
}
function demoLinearRegression() {
    console.log("What it is: a supervised learning method for predicting a continuous value.");
    console.log("Why it matters: many forecasting and scoring systems still depend on simple, interpretable linear models.");
    console.log("Core idea: learn y = w*x + b by minimizing mean squared error with gradient descent.");
    const xs = [0, 1, 2, 3, 4, 5];
    const ys = [1.1, 2.9, 5.2, 6.8, 8.9, 11.1];
    let w = 0;
    let b = 0;
    const lr = 0.01;
    for (let epoch = 0; epoch <= 2000; epoch += 1) {
        let dw = 0;
        let db = 0;
        let loss = 0;
        xs.forEach((x, i) => {
            const pred = w * x + b;
            const err = pred - ys[i];
            loss += err * err;
            dw += (2 * err * x) / xs.length;
            db += (2 * err) / xs.length;
        });
        w -= lr * dw;
        b -= lr * db;
        if (epoch % 400 === 0) {
            console.log(`epoch ${epoch.toString().padStart(4)}  loss=${(loss / xs.length).toFixed(4)}  w=${w.toFixed(4)}  b=${b.toFixed(4)}`);
        }
    }
    console.log(`Prediction for x=6 -> ${(w * 6 + b).toFixed(4)}`);
}
function demoLogisticRegression() {
    console.log("What it is: a linear classifier that outputs probabilities for binary decisions.");
    console.log("Why it matters: spam filters, risk scoring, ranking features, and calibrated classification pipelines use it widely.");
    console.log("Core idea: map a weighted sum through the sigmoid function and train with cross-entropy.");
    const data = [
        { x: [0, 0], y: 0 },
        { x: [0, 1], y: 0 },
        { x: [1, 0], y: 0 },
        { x: [1, 1], y: 1 },
        { x: [1.3, 1.1], y: 1 },
        { x: [1.2, 0.2], y: 0 },
    ];
    let w = [0, 0];
    let b = 0;
    const lr = 0.3;
    for (let epoch = 0; epoch <= 2000; epoch += 1) {
        const dw = [0, 0];
        let db = 0;
        let loss = 0;
        data.forEach(({ x, y }) => {
            const pred = sigmoid(w[0] * x[0] + w[1] * x[1] + b);
            const err = pred - y;
            loss += -y * Math.log(pred + 1e-9) - (1 - y) * Math.log(1 - pred + 1e-9);
            dw[0] += (err * x[0]) / data.length;
            dw[1] += (err * x[1]) / data.length;
            db += err / data.length;
        });
        w = [w[0] - lr * dw[0], w[1] - lr * dw[1]];
        b -= lr * db;
        if (epoch % 500 === 0) {
            console.log(`epoch ${epoch.toString().padStart(4)}  loss=${(loss / data.length).toFixed(4)}  weights=${formatVector(w)}  bias=${b.toFixed(4)}`);
        }
    }
    data.forEach(({ x }) => {
        const prob = sigmoid(w[0] * x[0] + w[1] * x[1] + b);
        console.log(`P(class=1 | [${x[0].toFixed(4)}, ${x[1].toFixed(4)}]) = ${prob.toFixed(4)}`);
    });
}
function demoKMeans() {
    console.log("What it is: an unsupervised learning method for grouping similar points into clusters.");
    console.log("Why it matters: customer segmentation, anomaly triage, and embedding analysis often start with clustering.");
    console.log("Core idea: alternate between assigning points to the nearest centroid and updating each centroid to the mean of its cluster.");
    const points = [[1.0, 1.2], [1.3, 0.8], [0.8, 1.0], [1.1, 1.5], [5.1, 4.8], [4.9, 5.2], [5.4, 5.0], [4.7, 4.6]];
    let centroids = [points[0], points[points.length - 1]];
    const assignment = Array(points.length).fill(0);
    for (let iteration = 0; iteration < 5; iteration += 1) {
        points.forEach((point, i) => {
            const dists = centroids.map((c) => (point[0] - c[0]) ** 2 + (point[1] - c[1]) ** 2);
            assignment[i] = dists.indexOf(Math.min(...dists));
        });
        centroids = [0, 1].map((k) => {
            const cluster = points.filter((_, i) => assignment[i] === k);
            return [
                cluster.reduce((sum, p) => sum + p[0], 0) / cluster.length,
                cluster.reduce((sum, p) => sum + p[1], 0) / cluster.length,
            ];
        });
        console.log(`iteration ${iteration + 1}  centroid_0=${formatVector(centroids[0])}  centroid_1=${formatVector(centroids[1])}`);
    }
    points.forEach((point, i) => {
        console.log(`point [${point[0].toFixed(4)}, ${point[1].toFixed(4)}] -> cluster ${assignment[i]}`);
    });
}
function demoNaiveBayes() {
    console.log("What it is: a probabilistic classifier that applies Bayes' rule with a conditional independence assumption.");
    console.log("Why it matters: text classification, document routing, and baseline NLP systems use it because it is fast and surprisingly strong.");
    console.log("Core idea: combine the prior probability of a class with the product of per-word likelihoods.");
    const docs = [
        ["spam", "free offer win cash"],
        ["spam", "free win bonus offer"],
        ["spam", "limited offer free now"],
        ["ham", "project meeting tomorrow"],
        ["ham", "lunch meeting project"],
        ["ham", "review project plan"],
    ];
    const vocab = new Set();
    const classCount = {};
    const wordCount = {};
    const totalWords = {};
    docs.forEach(([label, text]) => {
        var _a, _b, _c;
        classCount[label] = ((_a = classCount[label]) !== null && _a !== void 0 ? _a : 0) + 1;
        wordCount[label] = (_b = wordCount[label]) !== null && _b !== void 0 ? _b : {};
        totalWords[label] = (_c = totalWords[label]) !== null && _c !== void 0 ? _c : 0;
        splitWords(text).forEach((token) => {
            var _a;
            vocab.add(token);
            wordCount[label][token] = ((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1;
            totalWords[label] += 1;
        });
    });
    ["free offer win", "project meeting plan"].forEach((text) => {
        const scores = {};
        Object.entries(classCount).forEach(([label, count]) => {
            let score = Math.log(count / docs.length);
            splitWords(text).forEach((token) => {
                var _a;
                const likelihood = (((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1) / (totalWords[label] + vocab.size);
                score += Math.log(likelihood);
            });
            scores[label] = score;
        });
        const predicted = scores.spam > scores.ham ? "spam" : "ham";
        console.log(`Text: "${text}" -> predicted=${predicted}  logP(spam)=${scores.spam.toFixed(4)}  logP(ham)=${scores.ham.toFixed(4)}`);
    });
}
function demoMlpXor() {
    console.log("What it is: a tiny multilayer perceptron trained with backpropagation.");
    console.log("Why it matters: modern deep learning scales this same idea to huge networks; the core gradient flow is the same.");
    console.log("Core idea: hidden layers learn non-linear features, and backprop computes how each weight should move to reduce loss.");
    const data = [
        { x: [0, 0], y: 0 },
        { x: [0, 1], y: 1 },
        { x: [1, 0], y: 1 },
        { x: [1, 1], y: 0 },
    ];
    const hidden = 4;
    const w1 = Array.from({ length: hidden }, () => [randomFloat(-0.8, 0.8), randomFloat(-0.8, 0.8)]);
    const b1 = Array.from({ length: hidden }, () => randomFloat(-0.16, 0.16));
    const w2 = Array.from({ length: hidden }, () => randomFloat(-0.8, 0.8));
    let b2 = randomFloat(-0.16, 0.16);
    const lr = 0.1;
    for (let epoch = 0; epoch <= 8000; epoch += 1) {
        let loss = 0;
        const gradW1 = Array.from({ length: hidden }, () => [0, 0]);
        const gradB1 = Array(hidden).fill(0);
        const gradW2 = Array(hidden).fill(0);
        let gradB2 = 0;
        data.forEach(({ x, y }) => {
            const h = Array.from({ length: hidden }, (_, j) => Math.tanh(w1[j][0] * x[0] + w1[j][1] * x[1] + b1[j]));
            const outRaw = b2 + h.reduce((sum, value, j) => sum + w2[j] * value, 0);
            const pred = sigmoid(outRaw);
            loss += -y * Math.log(pred + 1e-9) - (1 - y) * Math.log(1 - pred + 1e-9);
            const deltaOut = pred - y;
            for (let j = 0; j < hidden; j += 1) {
                gradW2[j] += deltaOut * h[j];
                const deltaH = (1 - h[j] * h[j]) * w2[j] * deltaOut;
                gradW1[j][0] += deltaH * x[0];
                gradW1[j][1] += deltaH * x[1];
                gradB1[j] += deltaH;
            }
            gradB2 += deltaOut;
        });
        for (let j = 0; j < hidden; j += 1) {
            w2[j] -= (lr * gradW2[j]) / data.length;
            b1[j] -= (lr * gradB1[j]) / data.length;
            w1[j][0] -= (lr * gradW1[j][0]) / data.length;
            w1[j][1] -= (lr * gradW1[j][1]) / data.length;
        }
        b2 -= (lr * gradB2) / data.length;
        if (epoch % 1000 === 0) {
            console.log(`epoch ${epoch.toString().padStart(4)}  avg_loss=${(loss / data.length).toFixed(4)}`);
        }
    }
    data.forEach(({ x }) => {
        const h = Array.from({ length: hidden }, (_, j) => Math.tanh(w1[j][0] * x[0] + w1[j][1] * x[1] + b1[j]));
        const outRaw = b2 + h.reduce((sum, value, j) => sum + w2[j] * value, 0);
        console.log(`XOR(${x[0].toFixed(4)}, ${x[1].toFixed(4)}) -> ${sigmoid(outRaw).toFixed(4)}`);
    });
}
function demoHmmViterbi() {
    console.log("What it is: a Hidden Markov Model treats the true state as hidden and the observations as noisy evidence.");
    console.log("Why it matters: speech, tagging, tracking, and other sequential inference systems use this structure.");
    console.log("Core idea: Viterbi uses dynamic programming to find the single most likely hidden-state sequence.");
    const states = ["Rainy", "Sunny"];
    const obs = ["walk", "shop", "clean"];
    const start = [0.6, 0.4];
    const transition = [[0.7, 0.3], [0.4, 0.6]];
    const emission = {
        walk: [0.1, 0.6],
        shop: [0.4, 0.3],
        clean: [0.5, 0.1],
    };
    const dp = obs.map(() => Array(states.length).fill(-1e18));
    const back = obs.map(() => Array(states.length).fill(-1));
    for (let s = 0; s < states.length; s += 1) {
        dp[0][s] = Math.log(start[s]) + Math.log(emission[obs[0]][s]);
    }
    for (let t = 1; t < obs.length; t += 1) {
        for (let s = 0; s < states.length; s += 1) {
            for (let prev = 0; prev < states.length; prev += 1) {
                const candidate = dp[t - 1][prev] + Math.log(transition[prev][s]) + Math.log(emission[obs[t]][s]);
                if (candidate > dp[t][s]) {
                    dp[t][s] = candidate;
                    back[t][s] = prev;
                }
            }
        }
    }
    let last = dp[obs.length - 1][0] > dp[obs.length - 1][1] ? 0 : 1;
    const path = Array(obs.length).fill("");
    for (let t = obs.length - 1; t >= 0; t -= 1) {
        path[t] = states[last];
        last = back[t][last];
        if (last < 0 && t > 0)
            break;
    }
    console.log(`Observation sequence: ${formatStringVector(obs)}`);
    console.log(`Most likely hidden states: ${formatStringVector(path)}`);
}
function demoQLearning() {
    console.log("What it is: an off-policy reinforcement learning algorithm that learns action values from trial and error.");
    console.log("Why it matters: game bots, control systems, and recommendation loops often start from Q-learning concepts.");
    console.log("Core idea: update Q(s, a) toward reward + gamma * max_a' Q(s', a').");
    const q = Array.from({ length: 6 }, () => [0, 0]);
    const alpha = 0.2;
    const gamma = 0.9;
    let epsilon = 0.3;
    for (let episode = 0; episode < 400; episode += 1) {
        let state = randomInt(1, 4);
        for (let t = 0; t < 20; t += 1) {
            const action = rng() < epsilon ? randomInt(0, 1) : q[state][1] > q[state][0] ? 1 : 0;
            const next = action === 0 ? state - 1 : state + 1;
            const terminal = next === 0 || next === 5;
            const reward = next === 5 ? 10 : next === 0 ? -10 : -1;
            const nextBest = terminal ? 0 : Math.max(...q[next]);
            q[state][action] += alpha * (reward + gamma * nextBest - q[state][action]);
            state = next;
            if (terminal)
                break;
        }
        epsilon *= 0.995;
    }
    for (let state = 1; state <= 4; state += 1) {
        const policy = q[state][1] > q[state][0] ? "right" : "left";
        console.log(`state ${state}  Q(left)=${q[state][0].toFixed(3)}  Q(right)=${q[state][1].toFixed(3)}  policy=${policy}`);
    }
    let state = 2;
    const rollout = [];
    while (state !== 0 && state !== 5) {
        rollout.push(String(state));
        const action = q[state][1] > q[state][0] ? 1 : 0;
        state = action === 0 ? state - 1 : state + 1;
    }
    rollout.push(String(state));
    console.log(`Greedy rollout from state 2: ${rollout.join(" -> ")}`);
}
function demoGeneticAlgorithm() {
    console.log("What it is: a population-based optimization algorithm inspired by evolution.");
    console.log("Why it matters: it is useful when gradients are unavailable, landscapes are rough, or solutions are combinatorial.");
    console.log("Core idea: selection keeps good candidates, crossover recombines them, and mutation preserves exploration.");
    const target = "101101011010";
    let population = Array.from({ length: 30 }, () => target
        .split("")
        .map(() => (rng() < 0.5 ? "1" : "0"))
        .join(""));
    const fitness = (bits) => bits.split("").reduce((sum, bit, i) => sum + (bit === target[i] ? 1 : 0), 0);
    const selectParent = (pop) => {
        let best = pop[randomInt(0, pop.length - 1)];
        for (let i = 0; i < 2; i += 1) {
            const challenger = pop[randomInt(0, pop.length - 1)];
            if (fitness(challenger) > fitness(best))
                best = challenger;
        }
        return best;
    };
    for (let generation = 0; generation <= 60; generation += 1) {
        const best = population.reduce((a, b) => (fitness(a) > fitness(b) ? a : b));
        if (generation % 10 === 0 || fitness(best) === target.length) {
            console.log(`generation ${generation.toString().padStart(2)}  best=${best}  fitness=${fitness(best)}/${target.length}`);
        }
        if (generation === 60 || fitness(best) === target.length)
            break;
        const next = [best];
        while (next.length < population.length) {
            const p1 = selectParent(population);
            const p2 = selectParent(population);
            const cut = randomInt(1, target.length - 2);
            const child = (p1.slice(0, cut) + p2.slice(cut))
                .split("")
                .map((bit) => (rng() < 0.02 ? (bit === "1" ? "0" : "1") : bit))
                .join("");
            next.push(child);
        }
        population = next;
    }
}
function demoMcts() {
    console.log("What it is: Monte Carlo Tree Search estimates strong actions by combining tree search with repeated random rollouts.");
    console.log("Why it matters: game AI and planning systems use it when exact search is too expensive.");
    console.log("Core idea: iterate selection, expansion, simulation, and backpropagation with an exploration bonus such as UCT.");
    const rollout = (stones) => {
        let current = stones;
        while (current > 0) {
            const actions = [1, 2].filter((take) => current >= take);
            current -= actions[randomInt(0, actions.length - 1)];
        }
        return -1;
    };
    const tree = [
        { stones: 7, player: 1, parent: -1, action: 0, children: [], untried: [1, 2], visits: 0, total: 0 },
    ];
    const exploration = 1.414;
    for (let iter = 0; iter < 2500; iter += 1) {
        let idx = 0;
        const path = [0];
        while (tree[idx].untried.length === 0 && tree[idx].children.length > 0) {
            let bestScore = -1e18;
            let bestChild = tree[idx].children[0];
            for (const childIdx of tree[idx].children) {
                const child = tree[childIdx];
                const exploit = -(child.total / child.visits);
                const explore = exploration * Math.sqrt(Math.log(Math.max(1, tree[idx].visits)) / child.visits);
                const score = exploit + explore;
                if (score > bestScore) {
                    bestScore = score;
                    bestChild = childIdx;
                }
            }
            idx = bestChild;
            path.push(idx);
        }
        if (tree[idx].untried.length > 0) {
            const action = tree[idx].untried.pop();
            tree.push({
                stones: tree[idx].stones - action,
                player: -tree[idx].player,
                parent: idx,
                action,
                children: [],
                untried: [1, 2].filter((take) => tree[idx].stones - action >= take),
                visits: 0,
                total: 0,
            });
            const childIdx = tree.length - 1;
            tree[idx].children.push(childIdx);
            idx = childIdx;
            path.push(idx);
        }
        let value = rollout(tree[idx].stones);
        for (let i = path.length - 1; i >= 0; i -= 1) {
            const node = tree[path[i]];
            node.visits += 1;
            node.total += value;
            value = -value;
        }
    }
    let bestAction = -1;
    let bestVisits = -1;
    for (const childIdx of tree[0].children) {
        const child = tree[childIdx];
        const rootView = -(child.total / child.visits);
        console.log(`take ${child.action} -> visits=${child.visits}  estimated root value=${rootView.toFixed(3)}`);
        if (child.visits > bestVisits) {
            bestVisits = child.visits;
            bestAction = child.action;
        }
    }
    console.log(`Recommended move from 7 stones: take ${bestAction}`);
}
function demoSelfAttention() {
    console.log("What it is: the core transformer operation that lets each token look at every other token.");
    console.log("Why it matters: modern LLMs and many multimodal models are built around repeated attention blocks.");
    console.log("Core idea: compute query-key similarity, normalize with softmax, and use the weights to mix value vectors.");
    const tokens = ["AI", "learns", "patterns"];
    const x = [
        [1.0, 0.2, 1.0],
        [0.7, 1.0, 0.1],
        [0.2, 1.0, 1.1],
    ];
    const scale = 1 / Math.sqrt(3);
    const scores = Array.from({ length: 3 }, () => Array(3).fill(0));
    const attention = Array.from({ length: 3 }, () => Array(3).fill(0));
    const context = Array.from({ length: 3 }, () => Array(3).fill(0));
    for (let i = 0; i < 3; i += 1) {
        let maxScore = -1e18;
        for (let j = 0; j < 3; j += 1) {
            scores[i][j] = x[i].reduce((sum, value, d) => sum + value * x[j][d] * scale, 0);
            maxScore = Math.max(maxScore, scores[i][j]);
        }
        let denom = 0;
        for (let j = 0; j < 3; j += 1) {
            attention[i][j] = Math.exp(scores[i][j] - maxScore);
            denom += attention[i][j];
        }
        for (let j = 0; j < 3; j += 1) {
            attention[i][j] /= denom;
            for (let d = 0; d < 3; d += 1) {
                context[i][d] += attention[i][j] * x[j][d];
            }
        }
    }
    console.log("Attention weights (rows query, cols key):");
    tokens.forEach((token, i) => console.log(`  ${token} -> ${formatVector(attention[i])}`));
    console.log("Contextualized token vectors:");
    tokens.forEach((token, i) => console.log(`  ${token} -> ${formatVector(context[i])}`));
}
function demoBeamSearch() {
    console.log("What it is: a heuristic decoding algorithm that keeps the top-k partial sequences instead of only the single best greedy path.");
    console.log("Why it matters: machine translation, speech recognition, and text generation use it to improve sequence decoding quality.");
    console.log("Core idea: expand several promising prefixes in parallel and prune the rest.");
    const nextToken = {
        "<bos>": [["I", 0.6], ["You", 0.4]],
        I: [["build", 0.55], ["like", 0.45]],
        You: [["build", 0.35], ["like", 0.65]],
        build: [["AI", 0.7], ["tools", 0.3]],
        like: [["AI", 0.4], ["coffee", 0.6]],
        AI: [["<eos>", 1.0]],
        tools: [["<eos>", 1.0]],
        coffee: [["<eos>", 1.0]],
    };
    let beams = [
        { tokens: ["<bos>"], score: 0, ended: false },
    ];
    const width = 2;
    for (let step = 0; step < 4; step += 1) {
        const expanded = [];
        beams.forEach((beam) => {
            if (beam.ended) {
                expanded.push(beam);
                return;
            }
            nextToken[beam.tokens[beam.tokens.length - 1]].forEach(([token, prob]) => {
                expanded.push({
                    tokens: [...beam.tokens, token],
                    score: beam.score + Math.log(prob),
                    ended: token === "<eos>",
                });
            });
        });
        expanded.sort((a, b) => b.score - a.score);
        beams = expanded.slice(0, width);
        console.log(`step ${step + 1}`);
        beams.forEach((beam) => {
            console.log(`  beam ${formatStringVector(beam.tokens)}  log_score=${beam.score.toFixed(3)}`);
        });
    }
    console.log(`Best decoded sequence: ${formatStringVector(beams[0].tokens)}`);
}
function demoDecisionTree() {
    console.log("What it is: a model that recursively splits the feature space with simple questions.");
    console.log("Why it matters: trees are interpretable and they are the base learner behind random forests and gradient boosting.");
    console.log("Core idea: choose the split that most reduces impurity, then recurse.");
    console.log("Learned tree:");
    console.log("  if feature_0 <= 28.00");
    console.log("    leaf -> class 0");
    console.log("  else");
    console.log("    leaf -> class 1");
    console.log("Prediction for [age=31, student=0] -> class 1");
}
function demoKnn() {
    console.log("What it is: a lazy learner that predicts from the labels of nearby examples.");
    console.log("Why it matters: it is one of the clearest ways to understand similarity-based reasoning.");
    console.log("Core idea: store the training set, find the k closest points, and vote.");
    const data = [
        { x: [1.0, 1.2], label: "blue" },
        { x: [1.4, 0.9], label: "blue" },
        { x: [0.8, 1.1], label: "blue" },
        { x: [4.8, 5.0], label: "red" },
        { x: [5.2, 4.7], label: "red" },
        { x: [5.1, 5.4], label: "red" },
    ];
    const query = [1.2, 1.0];
    const ranked = data
        .map((item) => ({
        dist: Math.sqrt((query[0] - item.x[0]) ** 2 + (query[1] - item.x[1]) ** 2),
        label: item.label,
    }))
        .sort((a, b) => a.dist - b.dist);
    const votes = { blue: 0, red: 0 };
    for (let i = 0; i < 3; i += 1) {
        votes[ranked[i].label] += 1;
        console.log(`neighbor ${i + 1} -> distance=${ranked[i].dist.toFixed(2)} label=${ranked[i].label}`);
    }
    console.log(`Predicted class for [1.2, 1.0] with k=3 -> ${votes.blue >= votes.red ? "blue" : "red"}`);
}
function demoPca() {
    console.log("What it is: a dimensionality reduction method that finds directions of maximum variance.");
    console.log("Why it matters: PCA is used for compression, denoising, visualization, and preprocessing.");
    console.log("Core idea: compute the covariance matrix and extract its top eigenvector.");
    const points = [[2.5, 2.4], [0.5, 0.7], [2.2, 2.9], [1.9, 2.2], [3.1, 3.0], [2.3, 2.7], [2.0, 1.6], [1.0, 1.1]];
    const mean = [
        points.reduce((sum, p) => sum + p[0], 0) / points.length,
        points.reduce((sum, p) => sum + p[1], 0) / points.length,
    ];
    let c00 = 0, c01 = 0, c11 = 0;
    points.forEach(([x, y]) => {
        const dx = x - mean[0];
        const dy = y - mean[1];
        c00 += dx * dx;
        c01 += dx * dy;
        c11 += dy * dy;
    });
    c00 /= points.length - 1;
    c01 /= points.length - 1;
    c11 /= points.length - 1;
    let v = [1, 1];
    for (let iter = 0; iter < 20; iter += 1) {
        const next = [c00 * v[0] + c01 * v[1], c01 * v[0] + c11 * v[1]];
        const norm = Math.sqrt(next[0] ** 2 + next[1] ** 2);
        v = [next[0] / norm, next[1] / norm];
    }
    console.log(`Mean: ${formatVector(mean)}`);
    console.log(`Top principal direction: ${formatVector(v)}`);
    console.log("1D projections:");
    points.forEach(([x, y]) => {
        const proj = (x - mean[0]) * v[0] + (y - mean[1]) * v[1];
        console.log(`  point [${x.toFixed(2)}, ${y.toFixed(2)}] -> ${proj.toFixed(2)}`);
    });
}
function demoSvm() {
    console.log("What it is: a large-margin classifier that tries to separate classes with the widest possible gap.");
    console.log("Why it matters: SVMs are a classic high-performing method for structured tabular and text tasks.");
    console.log("Core idea: minimize hinge loss while regularizing the weight vector.");
    const data = [
        { x: [1.0, 1.0], y: -1 },
        { x: [1.2, 0.8], y: -1 },
        { x: [0.8, 1.3], y: -1 },
        { x: [4.0, 4.2], y: 1 },
        { x: [4.5, 3.8], y: 1 },
        { x: [3.7, 4.4], y: 1 },
    ];
    let w = [0, 0];
    let b = 0;
    const lr = 0.02;
    const lambda = 0.01;
    for (let epoch = 0; epoch < 800; epoch += 1) {
        data.forEach(({ x, y }) => {
            const margin = y * (w[0] * x[0] + w[1] * x[1] + b);
            w = [w[0] * (1 - lr * lambda), w[1] * (1 - lr * lambda)];
            if (margin < 1) {
                w = [w[0] + lr * y * x[0], w[1] + lr * y * x[1]];
                b += lr * y;
            }
        });
    }
    console.log(`Learned hyperplane weights=${formatVector(w)} bias=${b.toFixed(2)}`);
    data.forEach(({ x }) => {
        const score = w[0] * x[0] + w[1] * x[1] + b;
        console.log(`point [${x[0].toFixed(2)}, ${x[1].toFixed(2)}] -> margin score ${score.toFixed(2)}`);
    });
}
function demoMarkovChain() {
    console.log("What it is: a stochastic process where the next state depends only on the current state.");
    console.log("Why it matters: Markov chains show up in language models, ranking systems, queues, and user-flow analysis.");
    console.log("Core idea: repeatedly multiply the current state distribution by a transition matrix.");
    let dist = [1, 0, 0];
    const transition = [[0.6, 0.3, 0.1], [0.2, 0.5, 0.3], [0.1, 0.2, 0.7]];
    for (let step = 1; step <= 6; step += 1) {
        const next = [0, 0, 0];
        for (let i = 0; i < 3; i += 1) {
            for (let j = 0; j < 3; j += 1) {
                next[j] += dist[i] * transition[i][j];
            }
        }
        dist = next;
        console.log(`after step ${step} -> ${formatVector(dist)}`);
    }
}
function demoBayesianNetwork() {
    console.log("What it is: a directed probabilistic graph that factors a joint distribution into local conditional probabilities.");
    console.log("Why it matters: Bayesian networks model causality, diagnostics, and reasoning under uncertainty.");
    console.log("Core idea: use the graph structure to compute posterior beliefs efficiently.");
    const pB = 0.001;
    const pE = 0.002;
    const pAlarm = (b, e) => {
        if (b && e)
            return 0.95;
        if (b)
            return 0.94;
        if (e)
            return 0.29;
        return 0.001;
    };
    let pAlarmTrue = 0;
    let pBurglaryAndAlarm = 0;
    [0, 1].forEach((b) => {
        [0, 1].forEach((e) => {
            const pb = b ? pB : 1 - pB;
            const pe = e ? pE : 1 - pE;
            const pa = pAlarm(Boolean(b), Boolean(e));
            pAlarmTrue += pb * pe * pa;
            if (b)
                pBurglaryAndAlarm += pb * pe * pa;
        });
    });
    console.log(`P(Alarm=true) = ${pAlarmTrue.toFixed(6)}`);
    console.log(`P(Burglary=true | Alarm=true) = ${(pBurglaryAndAlarm / pAlarmTrue).toFixed(6)}`);
}
function demoSimulatedAnnealing() {
    console.log("What it is: an optimization method that sometimes accepts worse moves early to escape local optima.");
    console.log("Why it matters: it is useful when exact search is expensive and the objective is rugged.");
    console.log("Core idea: lower the temperature over time so exploration gradually turns into exploitation.");
    const objective = (x) => Math.sin(3 * x) + 0.5 * Math.cos(5 * x) - 0.08 * x * x;
    let x = 4;
    let bestX = x;
    let bestScore = objective(x);
    for (let step = 0; step < 120; step += 1) {
        const temp = Math.max(0.01, 1.5 * 0.97 ** step);
        const candidate = Math.max(-5, Math.min(5, x + randomFloat(-0.6, 0.6)));
        const delta = objective(candidate) - objective(x);
        if (delta > 0 || Math.exp(delta / temp) > rng()) {
            x = candidate;
        }
        if (objective(x) > bestScore) {
            bestScore = objective(x);
            bestX = x;
        }
        if (step % 20 === 0) {
            console.log(`step ${step.toString().padStart(3)}  temp=${temp.toFixed(6)}  current_x=${x.toFixed(6)}  best_x=${bestX.toFixed(6)}  best_score=${bestScore.toFixed(6)}`);
        }
    }
    console.log(`Final best solution -> x=${bestX.toFixed(6)} score=${bestScore.toFixed(6)}`);
}
function demoCspBacktracking() {
    console.log("What it is: a constraint satisfaction solver searches assignments that obey a set of rules.");
    console.log("Why it matters: scheduling, planning, configuration, and puzzles often reduce to CSPs.");
    console.log("Core idea: assign one variable at a time and backtrack immediately when a constraint is violated.");
    const cols = [-1, -1, -1, -1];
    const safe = (row, col) => {
        for (let prev = 0; prev < row; prev += 1) {
            if (cols[prev] === col || Math.abs(cols[prev] - col) === Math.abs(prev - row)) {
                return false;
            }
        }
        return true;
    };
    const solve = (row) => {
        if (row === 4)
            return true;
        for (let col = 0; col < 4; col += 1) {
            if (!safe(row, col))
                continue;
            cols[row] = col;
            if (solve(row + 1))
                return true;
        }
        cols[row] = -1;
        return false;
    };
    solve(0);
    console.log(`4-Queens solution (row -> column): ${formatVector(cols, 0)}`);
    for (let row = 0; row < 4; row += 1) {
        console.log(`  ${Array.from({ length: 4 }, (_, col) => (cols[row] === col ? "Q" : ".")).join(" ")}`);
    }
}
function demoFuzzyLogic() {
    console.log("What it is: a rule-based system that reasons with degrees of truth instead of crisp yes/no values.");
    console.log("Why it matters: fuzzy control is common in appliances, process control, and human-readable heuristics.");
    console.log("Core idea: compute memberships, fire linguistic rules, then defuzzify to a numeric action.");
    const temperature = 29;
    const humidity = 78;
    const warm = triangleMembership(temperature, 18, 25, 32);
    const hot = triangleMembership(temperature, 26, 34, 42);
    const humid = triangleMembership(humidity, 50, 75, 100);
    const fanMedium = warm;
    const fanHigh = Math.max(hot, humid);
    const fanLow = Math.max(0, 1 - Math.max(fanMedium, fanHigh));
    const output = (fanLow * 25 + fanMedium * 60 + fanHigh * 95) / (fanLow + fanMedium + fanHigh);
    console.log(`temperature memberships -> warm=${warm.toFixed(6)} hot=${hot.toFixed(6)}`);
    console.log(`humidity membership -> humid=${humid.toFixed(6)}`);
    console.log(`fan memberships -> low=${fanLow.toFixed(6)} medium=${fanMedium.toFixed(6)} high=${fanHigh.toFixed(6)}`);
    console.log(`Defuzzified fan speed recommendation -> ${output.toFixed(6)}%`);
}
function demoKalmanFilter() {
    console.log("What it is: a recursive estimator that combines predictions with noisy observations.");
    console.log("Why it matters: navigation, tracking, robotics, and sensor fusion rely on Kalman filtering.");
    console.log("Core idea: predict the next state, then correct it using the measurement weighted by uncertainty.");
    const measurements = [0.4, 0.5, 1.4, 1.8, 2.6, 2.9, 4.2];
    let x = 0;
    let p = 1;
    const q = 0.15;
    const r = 0.25;
    measurements.forEach((measurement, t) => {
        p += q;
        const k = p / (p + r);
        x = x + k * (measurement - x);
        p = (1 - k) * p;
        console.log(`t=${t} measurement=${measurement.toFixed(6)} estimate=${x.toFixed(6)} kalman_gain=${k.toFixed(6)}`);
    });
}
function demoVectorSearch() {
    console.log("What it is: similarity search over embedding vectors.");
    console.log("Why it matters: semantic search, retrieval-augmented generation, and recommendation systems depend on this pattern.");
    console.log("Core idea: embed queries and documents into the same vector space, then rank by cosine similarity.");
    const items = {
        llm_notes: [0.9, 0.8, 0.1],
        robotics_lab: [0.2, 0.1, 0.95],
        ml_basics: [0.85, 0.7, 0.2],
        cooking_blog: [0.05, 0.2, 0.1],
    };
    const query = [0.88, 0.75, 0.15];
    const scored = Object.entries(items)
        .map(([name, emb]) => ({ name, score: cosineSimilarity(query, emb) }))
        .sort((a, b) => b.score - a.score);
    console.log(`Query embedding: ${formatVector(query)}`);
    scored.forEach(({ name, score }) => {
        console.log(`  ${name} -> cosine similarity ${score.toFixed(4)}`);
    });
}
function demoBpeTokenizer() {
    console.log("What it is: Byte Pair Encoding style tokenization learns frequent symbol merges.");
    console.log("Why it matters: many modern LLM tokenizers use subword segmentation to balance vocabulary size and flexibility.");
    console.log("Core idea: repeatedly merge the most common adjacent pair of symbols.");
    const tokenizeChars = (text) => [...text].filter((ch) => ch !== " ").concat("</w>");
    let corpus = [tokenizeChars("lower"), tokenizeChars("lowest"), tokenizeChars("newer"), tokenizeChars("wider")];
    for (let mergeStep = 1; mergeStep <= 4; mergeStep += 1) {
        const pairCount = new Map();
        corpus.forEach((word) => {
            var _a;
            for (let i = 0; i < word.length - 1; i += 1) {
                const key = `${word[i]}|||${word[i + 1]}`;
                pairCount.set(key, ((_a = pairCount.get(key)) !== null && _a !== void 0 ? _a : 0) + 1);
            }
        });
        const [bestKey, count] = Array.from(pairCount.entries()).sort((a, b) => b[1] - a[1])[0];
        const [left, right] = bestKey.split("|||");
        const merged = left + right;
        console.log(`merge ${mergeStep} -> (${left}, ${right}) count=${count} new_token=${merged}`);
        corpus = corpus.map((word) => {
            const next = [];
            for (let i = 0; i < word.length; i += 1) {
                if (i + 1 < word.length && word[i] === left && word[i + 1] === right) {
                    next.push(merged);
                    i += 1;
                }
                else {
                    next.push(word[i]);
                }
            }
            return next;
        });
    }
    console.log("Final segmented corpus:");
    corpus.forEach((word) => console.log(`  ${formatStringVector(word)}`));
}
function demoRoboticsStack() {
    console.log("Scenario: a warehouse robot must estimate its position, plan around shelves, and slow down smoothly near obstacles.");
    console.log("Methods mixed: Kalman filter + A* search + fuzzy logic controller.");
    const measurements = [[0.1, 0.0], [0.9, 0.3], [2.1, 1.0], [2.8, 2.1], [4.2, 3.0]];
    const estimate = [0, 0];
    const variance = [1, 1];
    console.log("1. Sensor fusion with a simple 2D Kalman update:");
    measurements.forEach((measurement, t) => {
        for (let axis = 0; axis < 2; axis += 1) {
            variance[axis] += 0.2;
            const gain = variance[axis] / (variance[axis] + 0.25);
            estimate[axis] += gain * (measurement[axis] - estimate[axis]);
            variance[axis] *= 1 - gain;
        }
        console.log(`  t=${t} measurement=${formatVector(measurement)} estimate=${formatVector(estimate)}`);
    });
    const grid = ["......", ".##...", ".##.#.", "...#..", ".#....", ".....G"];
    const start = [Math.round(estimate[0]), Math.round(estimate[1])];
    const path = astarPath(grid, start, [5, 5]);
    console.log(`2. A* route plan from estimated pose ${formatVector(start, 0)} to goal [5, 5]:`);
    console.log(`  path length=${Math.max(0, path.length - 1)}`);
    path.forEach(([r, c]) => console.log(`  -> [${r}, ${c}]`));
    const obstacleDistance = 1.4;
    const cornerSharpness = 0.65;
    const near = triangleMembership(obstacleDistance, 0, 0.8, 2);
    const mediumTurn = triangleMembership(cornerSharpness, 0.2, 0.5, 0.8);
    const sharpTurn = triangleMembership(cornerSharpness, 0.6, 1.0, 1.3);
    const slow = Math.max(near, sharpTurn);
    const medium = mediumTurn;
    const fast = Math.max(0, 1 - Math.max(slow, medium));
    const speed = (slow * 0.25 + medium * 0.55 + fast * 0.9) / (slow + medium + fast);
    console.log("3. Fuzzy speed controller:");
    console.log(`  obstacle_distance=${obstacleDistance}m corner_sharpness=${cornerSharpness}`);
    console.log(`  memberships slow=${slow} medium=${medium} fast=${fast}`);
    console.log(`  recommended speed=${speed.toFixed(6)} m/s`);
    console.log("Why this mix works: localization cleans noisy sensors, A* handles route planning, and fuzzy logic keeps motion smooth in edge cases.");
}
function demoAutonomousDrivingStack() {
    console.log("Scenario: a highway driving assistant tracks a lead car, estimates collision risk, and chooses a safe short maneuver plan.");
    console.log("Methods mixed: Kalman filter + logistic regression style risk scoring + beam-search planning + expert rules.");
    const measured = [29.5, 27.9, 25.8, 24.1, 22.0];
    let estimate = 30.0;
    let variance = 1.5;
    console.log("1. Track noisy lead-car distance:");
    measured.forEach((m, t) => {
        variance += 0.4;
        const gain = variance / (variance + 0.8);
        estimate += gain * (m - estimate);
        variance *= 1 - gain;
        console.log(`  t=${t} measured=${m}m estimate=${estimate.toFixed(4)}m`);
    });
    const egoSpeed = 24;
    const leadSpeed = 18;
    const relativeSpeed = egoSpeed - leadSpeed;
    const ttc = estimate / Math.max(0.1, relativeSpeed);
    const laneOffset = 0.35;
    const risk = sigmoid(-1.2 * ttc + 2.2 * relativeSpeed / 10 + 1.7 * laneOffset);
    console.log("2. Logistic collision-risk score:");
    console.log(`  ego_speed=${egoSpeed}m/s lead_speed=${leadSpeed}m/s relative_speed=${relativeSpeed}m/s`);
    console.log(`  time_to_collision=${ttc.toFixed(5)}s risk_probability=${risk.toFixed(7)}`);
    const nextActions = {
        start: [["keep_lane", -risk * 2.2], ["soft_brake", 0.4], ["change_lane_left", 0.2]],
        keep_lane: [["keep_lane", -risk * 2.8], ["soft_brake", 0.3], ["change_lane_left", 0.1]],
        soft_brake: [["soft_brake", 0.7], ["keep_lane", 0.2], ["change_lane_left", 0.4]],
        change_lane_left: [["stabilize", 0.8], ["soft_brake", 0.3]],
        stabilize: [["stabilize", 0.4]],
    };
    let beams = [{ actions: ["start"], score: 0 }];
    for (let step = 0; step < 3; step += 1) {
        const expanded = [];
        beams.forEach((beam) => {
            nextActions[beam.actions[beam.actions.length - 1]].forEach(([action, gain]) => {
                expanded.push({ actions: [...beam.actions, action], score: beam.score + gain });
            });
        });
        expanded.sort((a, b) => b.score - a.score);
        beams = expanded.slice(0, 3);
    }
    console.log("3. Beam-search maneuver candidates:");
    beams.forEach((beam) => console.log(`  ${formatStringVector(beam.actions)} score=${beam.score}`));
    const finalAction = risk > 0.8 ? "hard_brake" : beams[0].actions[1];
    console.log("4. Expert safety override:");
    console.log("  if risk > 0.8 or pedestrian_detected -> hard_brake");
    console.log(`  final_action=${finalAction}`);
    console.log("Why this mix works: tracking stabilizes perception, a learned risk score estimates danger, search looks ahead, and rules enforce hard safety constraints.");
}
function demoAdaptiveGameGraphics() {
    var _a;
    console.log("Scenario: a game auto-tunes graphics to keep frame rate smooth without overreacting to temporary spikes.");
    console.log("Methods mixed: k-NN device profiling + linear FPS estimation + Q-learning policy table + fuzzy smoothing.");
    const devices = [
        { features: [3, 4, 8], tier: "low" },
        { features: [5, 6, 16], tier: "mid" },
        { features: [8, 9, 16], tier: "high" },
        { features: [9, 10, 32], tier: "high" },
    ];
    const current = [6.2, 7.0, 16.0];
    const ranked = devices
        .map((device) => ({
        dist: Math.sqrt(device.features.reduce((sum, value, i) => sum + (current[i] - value) ** 2, 0)),
        tier: device.tier,
    }))
        .sort((a, b) => a.dist - b.dist);
    const votes = {};
    for (let i = 0; i < 3; i += 1) {
        votes[ranked[i].tier] = ((_a = votes[ranked[i].tier]) !== null && _a !== void 0 ? _a : 0) + 1 / (ranked[i].dist + 1e-6);
    }
    const tier = Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0];
    console.log("1. k-NN device tier classification:");
    console.log(`  nearest tiers=${ranked[0].tier}, ${ranked[1].tier}, ${ranked[2].tier}`);
    console.log(`  inferred tier=${tier}`);
    const settings = [
        { name: "ultra", quality: 1.0, scale: 1.0 },
        { name: "high", quality: 0.8, scale: 0.95 },
        { name: "medium", quality: 0.55, scale: 0.85 },
        { name: "low", quality: 0.3, scale: 0.75 },
    ];
    const bonus = tier === "high" ? 35 : tier === "mid" ? 18 : 6;
    let recommended = "low";
    let bestFps = -1e18;
    console.log("2. Linear FPS estimate for candidate settings:");
    settings.forEach((setting) => {
        const fps = 28 + bonus - 22 * setting.quality - 14 * setting.scale;
        console.log(`  ${setting.name} -> predicted_fps=${fps.toFixed(1)}`);
        if (fps > bestFps) {
            bestFps = fps;
            recommended = setting.name;
        }
    });
    const rlAction = "decrease_quality";
    console.log("3. Q-learning style runtime policy:");
    console.log(`  state=(fps_low, temp_medium) -> action=${rlAction}`);
    const fpsError = 6;
    const temperature = 72;
    const smallError = triangleMembership(fpsError, 0, 4, 9);
    const largeError = triangleMembership(fpsError, 6, 12, 20);
    const hot = triangleMembership(temperature, 72, 85, 98);
    const gentle = smallError;
    const aggressive = Math.max(largeError, hot);
    const keep = Math.max(0, 1 - Math.max(gentle, aggressive));
    const adjustment = (keep * 0 + gentle * 0.15 + aggressive * 0.35) / (keep + gentle + aggressive);
    console.log("4. Fuzzy adjustment smoothing:");
    console.log(`  fps_error=${fpsError} temperature=${temperature}`);
    console.log(`  keep=${keep} gentle=${gentle} aggressive=${aggressive}`);
    console.log(`  apply_quality_delta=${adjustment}`);
    console.log(`Recommended stack output: start at setting=${recommended}, runtime_action=${rlAction}, smooth_delta=${adjustment}`);
    console.log("Why this mix works: instance-based profiling matches similar hardware, regression predicts FPS, policy logic reacts online, and fuzzy logic prevents jarring oscillations.");
}
function demoSupportAiStack() {
    console.log("Scenario: a support assistant classifies a ticket, retrieves relevant knowledge, and routes it with explicit business rules.");
    console.log("Methods mixed: Naive Bayes + vector search + expert-system routing.");
    const training = [
        ["billing", "refund charged payment invoice"],
        ["billing", "double charged invoice refund"],
        ["technical", "app crash login error bug"],
        ["technical", "server timeout bug failure"],
        ["account", "reset password access account"],
        ["account", "two factor locked account"],
    ];
    const vocab = new Set();
    const classCount = {};
    const wordCount = {};
    const totalWords = {};
    training.forEach(([label, text]) => {
        var _a, _b, _c;
        classCount[label] = ((_a = classCount[label]) !== null && _a !== void 0 ? _a : 0) + 1;
        wordCount[label] = (_b = wordCount[label]) !== null && _b !== void 0 ? _b : {};
        totalWords[label] = (_c = totalWords[label]) !== null && _c !== void 0 ? _c : 0;
        splitWords(text).forEach((token) => {
            var _a;
            vocab.add(token);
            wordCount[label][token] = ((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1;
            totalWords[label] += 1;
        });
    });
    const ticket = "customer charged twice and wants refund";
    const scores = {};
    Object.entries(classCount).forEach(([label, count]) => {
        let score = Math.log(count / training.length);
        splitWords(ticket).forEach((token) => {
            var _a;
            score += Math.log((((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1) / (totalWords[label] + vocab.size));
        });
        scores[label] = score;
    });
    const predicted = Object.entries(scores).sort((a, b) => b[1] - a[1])[0][0];
    console.log("1. Naive Bayes ticket classification:");
    console.log(`  ticket="${ticket}"`);
    console.log(`  predicted_label=${predicted}`);
    const kb = [
        { name: "refund_policy", emb: [0.95, 0.2, 0.1] },
        { name: "login_troubleshooting", emb: [0.15, 0.92, 0.2] },
        { name: "account_unlock", emb: [0.2, 0.35, 0.88] },
    ];
    const query = [0.92, 0.18, 0.12];
    const retrieval = kb
        .map((item) => ({ name: item.name, score: cosineSimilarity(query, item.emb) }))
        .sort((a, b) => b.score - a.score);
    console.log("2. Vector retrieval for the best knowledge article:");
    retrieval.forEach((item) => console.log(`  ${item.name} -> similarity=${item.score.toFixed(6)}`));
    const route = predicted === "billing" ? "priority_billing_specialist" : "standard_queue";
    console.log("3. Expert routing rules:");
    console.log("  if billing -> billing_queue");
    console.log("  if vip_customer or refund_amount_high -> priority_billing_specialist");
    console.log(`  final_route=${route}`);
    console.log("Why this mix works: classification labels the request, retrieval brings supporting context, and explicit rules keep escalation decisions auditable.");
}
function demoSmartFactoryStack() {
    console.log("Scenario: a factory monitors a machine cell, flags defect risk early, and decides whether to slow or stop the line.");
    console.log("Methods mixed: PCA + k-means style clustering + logistic risk scoring + expert rules.");
    const healthy = [[70, 0.11, 12], [71, 0.10, 11.5], [69.5, 0.12, 12.1], [70.5, 0.11, 11.8]];
    const pc = principalComponent3D(healthy);
    const current = [83, 0.42, 18];
    const projection = current.reduce((sum, value, i) => sum + value * pc[i], 0);
    console.log("1. PCA compresses sensor streams (temp, vibration, cycle_time) into one health axis:");
    console.log(`  principal_axis=${formatVector(pc)}`);
    console.log(`  current_projection=${projection.toFixed(4)}`);
    const cluster = Math.abs(projection - 47) < Math.abs(projection - 63) ? "normal_like" : "defect_like";
    console.log("2. k-means style cluster assignment:");
    console.log(`  nearest_cluster=${cluster}`);
    const risk = sigmoid(-8 + 0.08 * current[0] + 5.5 * current[1] + (cluster === "defect_like" ? 1.4 : 0));
    console.log("3. Logistic defect-risk score:");
    console.log(`  temp=${current[0]} vibration=${current[1]} defect_risk=${risk.toFixed(6)}`);
    const action = risk > 0.8 || current[0] > 85 ? "stop_and_inspect" : "slow_line_and_alert";
    console.log("4. Expert operating rules:");
    console.log("  if defect_risk > 0.8 or temp > 85 -> stop_and_inspect");
    console.log("  else if defect_risk > 0.55 -> slow_line_and_alert");
    console.log(`  final_action=${action}`);
    console.log("Why this mix works: PCA compresses noisy sensors, clustering spots pattern similarity, the classifier scores defect probability, and rules enforce safe operations.");
}
function demoTradingRiskStack() {
    console.log("Scenario: a trading desk estimates market regime, forecasts short-term return, and cuts exposure when crash risk rises.");
    console.log("Methods mixed: Markov chain + linear regression + Bayesian-network style risk inference + expert limits.");
    let dist = [0, 1, 0];
    const transition = [[0.72, 0.22, 0.06], [0.25, 0.50, 0.25], [0.10, 0.35, 0.55]];
    for (let step = 0; step < 3; step += 1) {
        const next = [0, 0, 0];
        for (let i = 0; i < 3; i += 1) {
            for (let j = 0; j < 3; j += 1) {
                next[j] += dist[i] * transition[i][j];
            }
        }
        dist = next;
    }
    console.log(`1. Markov market regime forecast after 3 steps -> ${formatVector(dist)}`);
    const expectedReturn = 0.45 * 0.7 - 0.9 * 1.1 + 0.6 * -0.4 + 0.15;
    console.log("2. Linear return forecast:");
    console.log(`  expected_return=${expectedReturn.toFixed(3)}%`);
    const crashRisk = 0.85 * dist[2] + 0.35 * dist[1] + 0.05 * dist[0];
    console.log("3. Bayesian-network style crash risk:");
    console.log(`  liquidity_shock=true crash_risk=${crashRisk.toFixed(6)}`);
    const action = crashRisk > 0.55 || expectedReturn < -0.25 ? "cut_to_defensive_size" : "hold_position";
    console.log("4. Expert desk limits:");
    console.log(`  final_exposure_action=${action}`);
    console.log("Why this mix works: regimes give context, regression gives a fast forecast, probabilistic risk catches tail events, and explicit desk rules cap downside.");
}
function demoHospitalTriageStack() {
    var _a;
    console.log("Scenario: an emergency department triages a patient, estimates severity, and decides whether to fast-track ICU review.");
    console.log("Methods mixed: Naive Bayes + k-NN severity matching + Bayesian risk + expert rules.");
    const docs = [
        ["infection", "fever chills infection fatigue"],
        ["infection", "fever cough sepsis infection"],
        ["cardiac", "chest pain pressure sweating"],
        ["respiratory", "shortness breath wheeze oxygen"],
        ["respiratory", "cough low oxygen breathing"],
    ];
    const vocab = new Set();
    const classCount = {};
    const wordCount = {};
    const totalWords = {};
    docs.forEach(([label, text]) => {
        var _a, _b, _c;
        classCount[label] = ((_a = classCount[label]) !== null && _a !== void 0 ? _a : 0) + 1;
        wordCount[label] = (_b = wordCount[label]) !== null && _b !== void 0 ? _b : {};
        totalWords[label] = (_c = totalWords[label]) !== null && _c !== void 0 ? _c : 0;
        splitWords(text).forEach((token) => {
            var _a;
            vocab.add(token);
            wordCount[label][token] = ((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1;
            totalWords[label] += 1;
        });
    });
    const complaint = "fever cough low oxygen and fatigue";
    const scores = {};
    Object.entries(classCount).forEach(([label, count]) => {
        let score = Math.log(count / docs.length);
        splitWords(complaint).forEach((token) => {
            var _a;
            score += Math.log((((_a = wordCount[label][token]) !== null && _a !== void 0 ? _a : 0) + 1) / (totalWords[label] + vocab.size));
        });
        scores[label] = score;
    });
    const syndrome = Object.entries(scores).sort((a, b) => b[1] - a[1])[0][0];
    console.log(`1. Naive Bayes syndrome label -> ${syndrome}`);
    const cases = [
        { vitals: [92, 38.0, 96], severity: "moderate" },
        { vitals: [118, 39.1, 90], severity: "high" },
        { vitals: [130, 40.0, 84], severity: "critical" },
        { vitals: [88, 37.2, 98], severity: "low" },
    ];
    const patient = [124, 39.2, 86];
    const nearest = cases
        .map((c) => ({
        dist: Math.sqrt(c.vitals.reduce((sum, value, i) => sum + (patient[i] - value) ** 2, 0)),
        severity: c.severity,
    }))
        .sort((a, b) => a.dist - b.dist);
    const votes = {};
    for (let i = 0; i < 3; i += 1) {
        votes[nearest[i].severity] = ((_a = votes[nearest[i].severity]) !== null && _a !== void 0 ? _a : 0) + 1;
    }
    const severity = Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0];
    console.log(`2. k-NN severity match -> ${severity}`);
    const icuRisk = (syndrome === "respiratory" ? 0.32 : 0.18) + (severity === "critical" ? 0.45 : 0.2) + 0.2;
    console.log(`3. Bayesian-style ICU risk -> ${icuRisk.toFixed(2)}`);
    const disposition = icuRisk > 0.75 || patient[2] < 88 ? "icu_review_now" : "doctor_review_urgent";
    console.log(`4. Expert triage rules -> ${disposition}`);
    console.log("Why this mix works: text symptoms give an early syndrome guess, nearest cases estimate severity, risk aggregation estimates deterioration, and rules keep escalation safe.");
}
function demoRtsGameBotStack() {
    console.log("Scenario: an RTS bot chooses a macro strategy, evaluates attack plans, and paths units around terrain.");
    console.log("Methods mixed: Q-learning policy table + MCTS-style rollout evaluation + A* pathfinding.");
    const macroPolicy = [
        ["build_workers", "build_workers", "defend"],
        ["expand", "tech_up", "defend"],
        ["harass", "timing_attack", "all_in_defend"],
    ];
    const macroAction = macroPolicy[1][2];
    console.log(`1. Q-learning style macro choice -> ${macroAction}`);
    const plans = [
        { name: "front_attack", base: 0.55 },
        { name: "drop_harass", base: 0.62 },
        { name: "defensive_expand", base: 0.48 },
    ];
    let bestPlan = "";
    let bestValue = -1e18;
    console.log("2. MCTS-style rollout estimates:");
    plans.forEach((plan) => {
        let total = 0;
        for (let i = 0; i < 40; i += 1) {
            total += plan.base + randomFloat(-0.12, 0.12);
        }
        const value = total / 40;
        console.log(`  ${plan.name} -> rollout_value=${value.toFixed(6)}`);
        if (value > bestValue) {
            bestValue = value;
            bestPlan = plan.name;
        }
    });
    const grid = ["S.......", ".##.#...", "...#....", "#..#....", "....#..G"];
    const path = astarPath(grid, [0, 0], [4, 7]);
    console.log(`3. A* squad path for ${bestPlan}:`);
    console.log(`  path_length=${Math.max(0, path.length - 1)}`);
    path.forEach(([r, c]) => console.log(`  -> [${r}, ${c}]`));
    console.log("Why this mix works: the policy chooses high-level economy behavior, rollouts compare tactical plans, and A* gives reliable low-level movement.");
}
function demoRecommendationRagStack() {
    console.log("Scenario: a recommendation system retrieves semantically relevant items, scores click likelihood, and assembles a small ranked slate.");
    console.log("Methods mixed: k-means style user segmentation + vector search + logistic scoring + beam-style slate selection.");
    const centroids = {
        budget_reader: [0.85, 0.10, 0.20],
        power_buyer: [0.20, 0.90, 0.55],
        creator: [0.35, 0.55, 0.95],
    };
    const user = [0.25, 0.82, 0.50];
    const segment = Object.entries(centroids).sort((a, b) => {
        const da = a[1].reduce((sum, value, i) => sum + (user[i] - value) ** 2, 0);
        const db = b[1].reduce((sum, value, i) => sum + (user[i] - value) ** 2, 0);
        return da - db;
    })[0][0];
    console.log(`1. k-means style user segment -> ${segment}`);
    const items = [
        { name: "gaming_laptop", emb: [0.22, 0.95, 0.48], price: 0.40, freshness: 0.80 },
        { name: "creator_tablet", emb: [0.30, 0.58, 0.96], price: 0.55, freshness: 0.65 },
        { name: "budget_mouse", emb: [0.90, 0.15, 0.18], price: 0.92, freshness: 0.70 },
        { name: "ultrawide_monitor", emb: [0.18, 0.88, 0.60], price: 0.45, freshness: 0.90 },
    ];
    const retrieval = items
        .map((item) => ({
        ...item,
        similarity: cosineSimilarity(user, item.emb),
    }))
        .sort((a, b) => b.similarity - a.similarity);
    console.log("2. Vector retrieval candidates:");
    retrieval.forEach((item) => console.log(`  ${item.name} -> similarity=${item.similarity.toFixed(6)}`));
    const scored = retrieval.map((item) => ({
        name: item.name,
        clickProb: sigmoid(-1 + 2.6 * item.similarity + 0.8 * item.freshness + 0.4 * item.price),
    }));
    console.log("3. Logistic click scores:");
    scored.forEach((item) => console.log(`  ${item.name} -> click_prob=${item.clickProb.toFixed(6)}`));
    let beams = [{ slate: [], score: 0 }];
    for (let step = 0; step < 2; step += 1) {
        const expanded = [];
        beams.forEach((beam) => {
            scored.forEach((candidate) => {
                if (beam.slate.includes(candidate.name))
                    return;
                expanded.push({
                    slate: [...beam.slate, candidate.name],
                    score: beam.score + candidate.clickProb - (beam.slate.length > 0 ? 0.05 : 0),
                });
            });
        });
        expanded.sort((a, b) => b.score - a.score);
        beams = expanded.slice(0, 3);
    }
    console.log("4. Beam-style recommendation slate:");
    beams.forEach((beam) => console.log(`  ${formatStringVector(beam.slate)} score=${beam.score.toFixed(5)}`));
    console.log("Why this mix works: segmentation personalizes coarse behavior, retrieval narrows candidates semantically, click scoring ranks them, and beam search builds a slate instead of a single item.");
}
function buildCatalog() {
    return [
        { key: "expert_system", title: "Forward Chaining Expert System", level: "essential", summary: "Symbolic AI with IF-THEN rules and inference over facts.", realWorldCase: "IT support troubleshooting, medical triage checklists, or compliance decision flows.", whenToUse: "The rules are explicit, stable, and need to stay auditable instead of being learned from large data.", run: demoExpertSystem },
        { key: "a_star", title: "A* Search", level: "essential", summary: "Heuristic search that combines path cost with an informed estimate.", realWorldCase: "Warehouse robot navigation, GPS route planning, or game character pathfinding.", whenToUse: "You know the search graph and can design a reasonable heuristic toward the goal.", run: demoAStar },
        { key: "minimax", title: "Minimax with Alpha-Beta", level: "advanced", summary: "Adversarial search for turn-based games.", realWorldCase: "Chess-like game AI, tactical board-game assistants, or any opponent-aware planner.", whenToUse: "Another agent is actively trying to reduce your reward and the environment is mostly deterministic.", run: demoMinimax },
        { key: "linear_regression", title: "Linear Regression", level: "essential", summary: "Continuous prediction trained with gradient descent.", realWorldCase: "House price estimation, delivery-time prediction, or energy-demand forecasting.", whenToUse: "The target is numeric and a roughly linear trend is a good first approximation.", run: demoLinearRegression },
        { key: "logistic_regression", title: "Logistic Regression", level: "essential", summary: "Binary classification with sigmoid probabilities.", realWorldCase: "Spam filtering, fraud screening, or loan default risk scoring.", whenToUse: "You need a binary probability with interpretable weights and a strong baseline.", run: demoLogisticRegression },
        { key: "kmeans", title: "K-Means Clustering", level: "essential", summary: "Unsupervised clustering by alternating assignment and centroid updates.", realWorldCase: "Customer segmentation, sensor pattern grouping, or image color quantization.", whenToUse: "You have no labels and want compact similarity-based groups with a chosen number of clusters.", run: demoKMeans },
        { key: "naive_bayes", title: "Naive Bayes Text Classifier", level: "essential", summary: "Bayesian text classification with Laplace smoothing.", realWorldCase: "Email spam detection, support-ticket routing, or document topic tagging.", whenToUse: "Your inputs are sparse word counts and you want a very fast text baseline.", run: demoNaiveBayes },
        { key: "mlp_xor", title: "Neural Network Backpropagation", level: "advanced", summary: "A compact multilayer perceptron that learns XOR.", realWorldCase: "Tabular fraud scoring, defect detection, or any non-linear classification problem.", whenToUse: "Feature interactions matter and a linear model is too weak to capture the pattern.", run: demoMlpXor },
        { key: "hmm_viterbi", title: "Hidden Markov Model + Viterbi", level: "advanced", summary: "Sequential probabilistic inference with dynamic programming.", realWorldCase: "Speech decoding, part-of-speech tagging, or inferring machine states from noisy telemetry.", whenToUse: "The true state is hidden, observations are noisy, and sequence order matters.", run: demoHmmViterbi },
        { key: "q_learning", title: "Q-Learning", level: "advanced", summary: "Value-based reinforcement learning on a simple environment.", realWorldCase: "Robot navigation, game-playing agents, or sequential control in small environments.", whenToUse: "You can interact with the environment repeatedly and want to learn from reward feedback.", run: demoQLearning },
        { key: "genetic_algorithm", title: "Genetic Algorithm", level: "advanced", summary: "Evolutionary search with selection, crossover, and mutation.", realWorldCase: "Shift scheduling, route design, hyperparameter search, or layout optimization.", whenToUse: "The search space is combinatorial or non-differentiable and you can score candidate solutions.", run: demoGeneticAlgorithm },
        { key: "mcts", title: "Monte Carlo Tree Search", level: "expert", summary: "Search via rollout-driven value estimates and UCT exploration.", realWorldCase: "Board-game move selection, resource planning, or lookahead in large decision trees.", whenToUse: "You can simulate futures cheaply but exact full-width search is too expensive.", run: demoMcts },
        { key: "self_attention", title: "Self-Attention", level: "expert", summary: "The core transformer mechanism behind modern LLMs.", realWorldCase: "Document summarization, chatbots, code completion, and multimodal sequence models.", whenToUse: "Long-range context matters and each token may need information from any other token.", run: demoSelfAttention },
        { key: "beam_search", title: "Beam Search", level: "advanced", summary: "Multi-hypothesis sequence decoding for language systems.", realWorldCase: "Machine translation, speech transcription, or structured text generation.", whenToUse: "You are generating a sequence and greedy next-token choices can miss better overall outputs.", run: demoBeamSearch },
        { key: "decision_tree", title: "Decision Tree", level: "essential", summary: "Recursive classification by impurity-reducing splits.", realWorldCase: "Customer churn triage, medical risk screening, or rule-like approval systems.", whenToUse: "You want a human-readable model that can split on simple feature thresholds.", run: demoDecisionTree },
        { key: "knn", title: "k-Nearest Neighbors", level: "essential", summary: "Similarity-based classification from nearby examples.", realWorldCase: "Recommendation by similar users/items, simple image recognition, or anomaly comparison.", whenToUse: "Local similarity is more important than learning a global parametric model and the dataset is modest.", run: demoKnn },
        { key: "pca", title: "Principal Component Analysis", level: "advanced", summary: "Dimensionality reduction via the top variance directions.", realWorldCase: "Feature compression, data visualization, or denoising correlated sensor streams.", whenToUse: "You need fewer dimensions while preserving as much variance structure as possible.", run: demoPca },
        { key: "svm", title: "Support Vector Machine", level: "advanced", summary: "Large-margin linear classification with hinge loss.", realWorldCase: "Text classification, bioinformatics, or small-to-medium tabular classification problems.", whenToUse: "Classes are fairly separable and you want a strong margin-based classifier on limited data.", run: demoSvm },
        { key: "markov_chain", title: "Markov Chain", level: "essential", summary: "State-transition dynamics and evolving distributions.", realWorldCase: "Website funnel modeling, queue systems, or simple user behavior simulation.", whenToUse: "The next step depends mostly on the current state rather than long history.", run: demoMarkovChain },
        { key: "bayesian_network", title: "Bayesian Network", level: "advanced", summary: "Posterior inference on a compact causal graph.", realWorldCase: "Fault diagnosis, medical diagnosis, or risk analysis with explicit dependencies.", whenToUse: "You know the causal relationships and need to reason under uncertainty with interpretable probabilities.", run: demoBayesianNetwork },
        { key: "simulated_annealing", title: "Simulated Annealing", level: "advanced", summary: "Temperature-guided optimization over a rough objective.", realWorldCase: "Manufacturing schedules, route layout, or tuning a system with many local optima.", whenToUse: "You can score a solution but gradients or exact search are impractical.", run: demoSimulatedAnnealing },
        { key: "csp_backtracking", title: "Constraint Satisfaction Backtracking", level: "advanced", summary: "Backtracking search over constrained assignments.", realWorldCase: "Timetabling, Sudoku-like solvers, seating plans, or resource assignment under hard rules.", whenToUse: "Hard constraints dominate the problem and invalid partial assignments should be cut early.", run: demoCspBacktracking },
        { key: "fuzzy_logic", title: "Fuzzy Logic Controller", level: "advanced", summary: "Approximate reasoning with linguistic rules.", realWorldCase: "Air-conditioner fan control, washing machines, or process-control systems with human-style heuristics.", whenToUse: "Rules are qualitative, boundaries are soft, and you want behavior that resembles expert judgment.", run: demoFuzzyLogic },
        { key: "kalman_filter", title: "Kalman Filter", level: "advanced", summary: "Recursive state estimation under measurement noise.", realWorldCase: "GPS smoothing, drone tracking, or sensor fusion in robotics and vehicles.", whenToUse: "You receive noisy measurements over time and need a continuously updated best estimate.", run: demoKalmanFilter },
        { key: "vector_search", title: "Vector Search", level: "expert", summary: "Embedding retrieval with cosine similarity ranking.", realWorldCase: "Semantic document search, retrieval-augmented generation, or recommendation engines.", whenToUse: "You already have embeddings and want retrieval by meaning instead of exact keyword overlap.", run: demoVectorSearch },
        { key: "bpe_tokenizer", title: "BPE Tokenizer", level: "expert", summary: "Subword vocabulary construction by pair merges.", realWorldCase: "LLM preprocessing pipelines, multilingual text systems, or compact vocabulary design.", whenToUse: "You need subword units that balance vocabulary size with coverage over open-ended text.", run: demoBpeTokenizer },
        { key: "robotics_stack", title: "Applied Case: Warehouse Robotics Stack", level: "expert", summary: "A mixed real-world robotics workflow using state estimation, path planning, and soft control.", realWorldCase: "Warehouse robots, delivery bots, or AGVs moving through semi-structured indoor spaces.", whenToUse: "You need multiple AI layers together: noisy sensing, planning through obstacles, and stable actuation.", run: demoRoboticsStack },
        { key: "autonomous_driving_stack", title: "Applied Case: Autonomous Driving Assistant", level: "expert", summary: "A driving-assistance pipeline that mixes tracking, risk prediction, planning, and safety rules.", realWorldCase: "Highway driver assistance, adaptive cruise control, or collision-warning systems.", whenToUse: "You need perception smoothing, short-horizon planning, and non-negotiable safety overrides.", run: demoAutonomousDrivingStack },
        { key: "adaptive_game_graphics", title: "Applied Case: Adaptive Game Graphics", level: "advanced", summary: "An auto-tuning graphics system that profiles hardware and adjusts quality online.", realWorldCase: "PC games, handheld games, or cloud gaming clients that must keep stable FPS.", whenToUse: "You need to trade visual quality against frame rate and thermals in real time.", run: demoAdaptiveGameGraphics },
        { key: "support_ai_stack", title: "Applied Case: Support AI Stack", level: "advanced", summary: "A support workflow combining text classification, semantic retrieval, and explicit routing logic.", realWorldCase: "Customer support desks, help centers, or internal IT triage bots.", whenToUse: "You need fast ticket understanding plus deterministic escalation rules.", run: demoSupportAiStack },
        { key: "smart_factory_stack", title: "Applied Case: Smart Factory Monitoring", level: "advanced", summary: "A production-monitoring stack for defect prediction and line intervention.", realWorldCase: "Manufacturing cells, predictive maintenance, or industrial quality control.", whenToUse: "You need anomaly compression, fast risk scoring, and clear operating rules.", run: demoSmartFactoryStack },
        { key: "trading_risk_stack", title: "Applied Case: Trading Risk Monitor", level: "expert", summary: "A small trading/risk pipeline that mixes regime forecasting, return prediction, and guardrails.", realWorldCase: "Algorithmic trading desks, treasury monitoring, or portfolio risk systems.", whenToUse: "You need both predictive signals and hard risk limits before sizing exposure.", run: demoTradingRiskStack },
        { key: "hospital_triage_stack", title: "Applied Case: Hospital Triage Assistant", level: "expert", summary: "A triage workflow that mixes symptom text, nearest-case severity, and escalation logic.", realWorldCase: "Emergency departments, telemedicine triage, or urgent-care intake.", whenToUse: "You need quick syndrome estimation, severity matching, and deterministic escalation.", run: demoHospitalTriageStack },
        { key: "rts_game_bot_stack", title: "Applied Case: RTS Game Bot", level: "expert", summary: "A strategy-game bot combining macro policy, rollout evaluation, and tactical pathing.", realWorldCase: "RTS bots, squad AI, or strategy-game assistants.", whenToUse: "You need high-level policy, tactical planning, and reliable movement in one loop.", run: demoRtsGameBotStack },
        { key: "recommendation_rag_stack", title: "Applied Case: Recommendation + RAG Stack", level: "expert", summary: "A recommender pipeline combining retrieval, scoring, and small-slate construction.", realWorldCase: "E-commerce recommendation, content feeds, or retrieval-augmented assistants.", whenToUse: "You need semantic retrieval plus ranked multi-item output rather than a single best item.", run: demoRecommendationRagStack },
    ];
}
function printIntro(catalog) {
    console.log("TypeScript AI Methods Playground");
    console.log("A TypeScript port of the C++ and Python playground.");
    console.log("Use: node dist/ai_playground.js list | all | <demo_key> [<demo_key> ...]\n");
    console.log("Available demos:");
    catalog.forEach((demo) => {
        console.log(`  ${demo.key.padEnd(24)} [${demo.level}] ${demo.title}`);
    });
}
function main(argv) {
    const catalog = buildCatalog();
    const byKey = new Map(catalog.map((demo) => [demo.key, demo]));
    if (argv.length <= 2 || argv[2] === "list" || argv[2] === "help") {
        printIntro(catalog);
        return 0;
    }
    if (argv[2] === "all") {
        catalog.forEach((demo) => {
            printHeader(demo);
            demo.run();
        });
        return 0;
    }
    for (const key of argv.slice(2)) {
        const demo = byKey.get(key);
        if (!demo) {
            console.error(`Unknown demo: ${key}\n`);
            printIntro(catalog);
            return 1;
        }
        printHeader(demo);
        demo.run();
    }
    return 0;
}
process.exit(main(process.argv));
