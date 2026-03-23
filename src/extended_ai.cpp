#include "demos.h"

#include <array>
#include <limits>
#include <set>

namespace {

struct DTExample {
    std::array<double, 2> x;
    int y;
};

double gini_impurity(const std::vector<DTExample>& data) {
    if (data.empty()) {
        return 0.0;
    }
    double positive = 0.0;
    for (const auto& row : data) {
        positive += row.y;
    }
    const double p1 = positive / data.size();
    const double p0 = 1.0 - p1;
    return 1.0 - p1 * p1 - p0 * p0;
}

struct TreeNode {
    bool leaf = false;
    int prediction = 0;
    int feature = -1;
    double threshold = 0.0;
    int left = -1;
    int right = -1;
};

int majority_label(const std::vector<DTExample>& data) {
    int ones = 0;
    for (const auto& row : data) {
        ones += row.y;
    }
    return ones * 2 >= static_cast<int>(data.size()) ? 1 : 0;
}

int build_tree(std::vector<TreeNode>& nodes, const std::vector<DTExample>& data, int depth, int max_depth) {
    TreeNode node;
    node.prediction = majority_label(data);
    const double impurity = gini_impurity(data);
    if (depth >= max_depth || impurity < 1e-9) {
        node.leaf = true;
        nodes.push_back(node);
        return static_cast<int>(nodes.size()) - 1;
    }

    double best_score = std::numeric_limits<double>::max();
    int best_feature = -1;
    double best_threshold = 0.0;
    std::vector<DTExample> best_left;
    std::vector<DTExample> best_right;

    for (int feature = 0; feature < 2; ++feature) {
        std::set<double> thresholds;
        for (const auto& row : data) {
            thresholds.insert(row.x[feature]);
        }
        for (double threshold : thresholds) {
            std::vector<DTExample> left;
            std::vector<DTExample> right;
            for (const auto& row : data) {
                if (row.x[feature] <= threshold) {
                    left.push_back(row);
                } else {
                    right.push_back(row);
                }
            }
            if (left.empty() || right.empty()) {
                continue;
            }
            const double score = (left.size() * gini_impurity(left) + right.size() * gini_impurity(right)) / data.size();
            if (score < best_score) {
                best_score = score;
                best_feature = feature;
                best_threshold = threshold;
                best_left = left;
                best_right = right;
            }
        }
    }

    if (best_feature == -1) {
        node.leaf = true;
        nodes.push_back(node);
        return static_cast<int>(nodes.size()) - 1;
    }

    nodes.push_back(node);
    const int index = static_cast<int>(nodes.size()) - 1;
    nodes[index].feature = best_feature;
    nodes[index].threshold = best_threshold;
    nodes[index].left = build_tree(nodes, best_left, depth + 1, max_depth);
    nodes[index].right = build_tree(nodes, best_right, depth + 1, max_depth);
    return index;
}

int predict_tree(const std::vector<TreeNode>& nodes, int node_index, const std::array<double, 2>& x) {
    const TreeNode& node = nodes[node_index];
    if (node.leaf) {
        return node.prediction;
    }
    if (x[node.feature] <= node.threshold) {
        return predict_tree(nodes, node.left, x);
    }
    return predict_tree(nodes, node.right, x);
}

void print_tree(std::ostream& out, const std::vector<TreeNode>& nodes, int index, int depth) {
    const TreeNode& node = nodes[index];
    out << std::string(depth * 2, ' ');
    if (node.leaf) {
        out << "leaf -> class " << node.prediction << "\n";
        return;
    }
    out << "if feature_" << node.feature << " <= " << std::fixed << std::setprecision(2) << node.threshold << "\n";
    print_tree(out, nodes, node.left, depth + 1);
    out << std::string(depth * 2, ' ') << "else\n";
    print_tree(out, nodes, node.right, depth + 1);
}

void run_decision_tree(std::ostream& out) {
    out << "What it is: a model that recursively splits the feature space with simple questions.\n";
    out << "Why it matters: trees are interpretable and they are the base learner behind random forests and gradient boosting.\n";
    out << "Core idea: choose the split that most reduces impurity, then recurse.\n";

    const std::vector<DTExample> data = {
        {{{23, 1}}, 0}, {{{25, 1}}, 0}, {{{28, 0}}, 0},
        {{{35, 0}}, 1}, {{{42, 0}}, 1}, {{{46, 1}}, 1},
        {{{52, 0}}, 1}, {{{24, 0}}, 0}
    };

    std::vector<TreeNode> nodes;
    const int root = build_tree(nodes, data, 0, 2);
    out << "Learned tree:\n";
    print_tree(out, nodes, root, 1);

    const std::array<double, 2> sample{31, 0};
    out << "Prediction for [age=31, student=0] -> class " << predict_tree(nodes, root, sample) << "\n";
}

void run_knn(std::ostream& out) {
    out << "What it is: a lazy learner that predicts from the labels of nearby examples.\n";
    out << "Why it matters: it is one of the clearest ways to understand similarity-based reasoning.\n";
    out << "Core idea: store the training set, find the k closest points, and vote.\n";

    struct Sample {
        std::array<double, 2> x;
        std::string label;
    };
    const std::vector<Sample> data = {
        {{{1.0, 1.2}}, "blue"}, {{{1.4, 0.9}}, "blue"}, {{{0.8, 1.1}}, "blue"},
        {{{4.8, 5.0}}, "red"}, {{{5.2, 4.7}}, "red"}, {{{5.1, 5.4}}, "red"}
    };
    const std::array<double, 2> query{1.2, 1.0};
    std::vector<std::pair<double, std::string>> ranked;
    for (const auto& sample : data) {
        const double dx = query[0] - sample.x[0];
        const double dy = query[1] - sample.x[1];
        ranked.push_back({std::sqrt(dx * dx + dy * dy), sample.label});
    }
    std::sort(ranked.begin(), ranked.end());

    std::map<std::string, int> vote;
    const int k = 3;
    for (int i = 0; i < k; ++i) {
        vote[ranked[i].second] += 1;
        out << "neighbor " << i + 1 << " -> distance=" << ranked[i].first << " label=" << ranked[i].second << "\n";
    }

    const std::string prediction = vote["blue"] >= vote["red"] ? "blue" : "red";
    out << "Predicted class for [1.2, 1.0] with k=3 -> " << prediction << "\n";
}

void run_pca(std::ostream& out) {
    out << "What it is: a dimensionality reduction method that finds directions of maximum variance.\n";
    out << "Why it matters: PCA is used for compression, denoising, visualization, and preprocessing.\n";
    out << "Core idea: compute the covariance matrix and extract its top eigenvector.\n";

    const std::vector<std::array<double, 2>> points = {
        {2.5, 2.4}, {0.5, 0.7}, {2.2, 2.9}, {1.9, 2.2}, {3.1, 3.0}, {2.3, 2.7}, {2.0, 1.6}, {1.0, 1.1}
    };
    std::array<double, 2> mean{0.0, 0.0};
    for (const auto& p : points) {
        mean[0] += p[0];
        mean[1] += p[1];
    }
    mean[0] /= points.size();
    mean[1] /= points.size();

    double c00 = 0.0;
    double c01 = 0.0;
    double c11 = 0.0;
    for (const auto& p : points) {
        const double x = p[0] - mean[0];
        const double y = p[1] - mean[1];
        c00 += x * x;
        c01 += x * y;
        c11 += y * y;
    }
    c00 /= (points.size() - 1);
    c01 /= (points.size() - 1);
    c11 /= (points.size() - 1);

    std::array<double, 2> v{1.0, 1.0};
    for (int iter = 0; iter < 20; ++iter) {
        std::array<double, 2> next{c00 * v[0] + c01 * v[1], c01 * v[0] + c11 * v[1]};
        const double norm = std::sqrt(next[0] * next[0] + next[1] * next[1]);
        v = {next[0] / norm, next[1] / norm};
    }

    out << "Mean: " << format_vector(std::vector<double>{mean[0], mean[1]}) << "\n";
    out << "Top principal direction: " << format_vector(std::vector<double>{v[0], v[1]}) << "\n";
    out << "1D projections:\n";
    for (const auto& p : points) {
        const double projection = (p[0] - mean[0]) * v[0] + (p[1] - mean[1]) * v[1];
        out << "  point [" << p[0] << ", " << p[1] << "] -> " << projection << "\n";
    }
}

void run_svm(std::ostream& out) {
    out << "What it is: a large-margin classifier that tries to separate classes with the widest possible gap.\n";
    out << "Why it matters: SVMs are a classic high-performing method for structured tabular and text tasks.\n";
    out << "Core idea: minimize hinge loss while regularizing the weight vector.\n";

    struct Sample {
        std::array<double, 2> x;
        int y;
    };
    const std::vector<Sample> data = {
        {{{1.0, 1.0}}, -1}, {{{1.2, 0.8}}, -1}, {{{0.8, 1.3}}, -1},
        {{{4.0, 4.2}}, 1}, {{{4.5, 3.8}}, 1}, {{{3.7, 4.4}}, 1}
    };
    std::array<double, 2> w{0.0, 0.0};
    double b = 0.0;
    const double lr = 0.02;
    const double lambda = 0.01;

    for (int epoch = 0; epoch < 800; ++epoch) {
        for (const auto& sample : data) {
            const double margin = sample.y * (w[0] * sample.x[0] + w[1] * sample.x[1] + b);
            w[0] *= (1.0 - lr * lambda);
            w[1] *= (1.0 - lr * lambda);
            if (margin < 1.0) {
                w[0] += lr * sample.y * sample.x[0];
                w[1] += lr * sample.y * sample.x[1];
                b += lr * sample.y;
            }
        }
    }

    out << "Learned hyperplane weights=" << format_vector(std::vector<double>{w[0], w[1]})
        << " bias=" << b << "\n";
    for (const auto& sample : data) {
        const double score = w[0] * sample.x[0] + w[1] * sample.x[1] + b;
        out << "point [" << sample.x[0] << ", " << sample.x[1] << "] -> margin score " << score << "\n";
    }
}

void run_markov_chain(std::ostream& out) {
    out << "What it is: a stochastic process where the next state depends only on the current state.\n";
    out << "Why it matters: Markov chains show up in language models, ranking systems, queues, and user-flow analysis.\n";
    out << "Core idea: repeatedly multiply the current state distribution by a transition matrix.\n";

    const std::vector<std::string> states{"browse", "cart", "purchase"};
    const std::vector<std::vector<double>> transition = {
        {0.6, 0.3, 0.1},
        {0.2, 0.5, 0.3},
        {0.1, 0.2, 0.7}
    };
    std::vector<double> dist{1.0, 0.0, 0.0};
    for (int step = 1; step <= 6; ++step) {
        std::vector<double> next(states.size(), 0.0);
        for (std::size_t i = 0; i < states.size(); ++i) {
            for (std::size_t j = 0; j < states.size(); ++j) {
                next[j] += dist[i] * transition[i][j];
            }
        }
        dist = next;
        out << "after step " << step << " -> " << format_vector(dist) << "\n";
    }
}

void run_bayesian_network(std::ostream& out) {
    out << "What it is: a directed probabilistic graph that factors a joint distribution into local conditional probabilities.\n";
    out << "Why it matters: Bayesian networks model causality, diagnostics, and reasoning under uncertainty.\n";
    out << "Core idea: use the graph structure to compute posterior beliefs efficiently.\n";

    const double p_burglary = 0.001;
    const double p_earthquake = 0.002;

    auto p_alarm = [](bool burglary, bool earthquake) {
        if (burglary && earthquake) {
            return 0.95;
        }
        if (burglary) {
            return 0.94;
        }
        if (earthquake) {
            return 0.29;
        }
        return 0.001;
    };

    double p_alarm_true = 0.0;
    double p_burglary_and_alarm = 0.0;
    for (int b = 0; b <= 1; ++b) {
        for (int e = 0; e <= 1; ++e) {
            const double pb = b ? p_burglary : 1.0 - p_burglary;
            const double pe = e ? p_earthquake : 1.0 - p_earthquake;
            const double pa = p_alarm(b == 1, e == 1);
            p_alarm_true += pb * pe * pa;
            if (b == 1) {
                p_burglary_and_alarm += pb * pe * pa;
            }
        }
    }

    out << std::fixed << std::setprecision(6);
    out << "P(Alarm=true) = " << p_alarm_true << "\n";
    out << "P(Burglary=true | Alarm=true) = " << (p_burglary_and_alarm / p_alarm_true) << "\n";
}

void run_simulated_annealing(std::ostream& out) {
    out << "What it is: an optimization method that sometimes accepts worse moves early to escape local optima.\n";
    out << "Why it matters: it is useful when exact search is expensive and the objective is rugged.\n";
    out << "Core idea: lower the temperature over time so exploration gradually turns into exploitation.\n";

    auto objective = [](double x) {
        return std::sin(3.0 * x) + 0.5 * std::cos(5.0 * x) - 0.08 * x * x;
    };

    std::uniform_real_distribution<double> proposal(-0.6, 0.6);
    std::uniform_real_distribution<double> accept_roll(0.0, 1.0);
    double x = 4.0;
    double best_x = x;
    double best_score = objective(x);

    for (int step = 0; step < 120; ++step) {
        const double temperature = std::max(0.01, 1.5 * std::pow(0.97, step));
        double candidate = x + proposal(rng());
        candidate = std::max(-5.0, std::min(5.0, candidate));
        const double current_score = objective(x);
        const double candidate_score = objective(candidate);
        const double delta = candidate_score - current_score;
        if (delta > 0.0 || std::exp(delta / temperature) > accept_roll(rng())) {
            x = candidate;
        }
        if (objective(x) > best_score) {
            best_score = objective(x);
            best_x = x;
        }
        if (step % 20 == 0) {
            out << "step " << std::setw(3) << step
                << "  temp=" << temperature
                << "  current_x=" << x
                << "  best_x=" << best_x
                << "  best_score=" << best_score << "\n";
        }
    }

    out << "Final best solution -> x=" << best_x << " score=" << best_score << "\n";
}

bool is_safe_queen(const std::vector<int>& cols, int row, int col) {
    for (int prev_row = 0; prev_row < row; ++prev_row) {
        const int prev_col = cols[prev_row];
        if (prev_col == col || std::abs(prev_col - col) == std::abs(prev_row - row)) {
            return false;
        }
    }
    return true;
}

bool solve_queens(std::vector<int>& cols, int row) {
    const int n = static_cast<int>(cols.size());
    if (row == n) {
        return true;
    }
    for (int col = 0; col < n; ++col) {
        if (!is_safe_queen(cols, row, col)) {
            continue;
        }
        cols[row] = col;
        if (solve_queens(cols, row + 1)) {
            return true;
        }
    }
    cols[row] = -1;
    return false;
}

void run_csp_backtracking(std::ostream& out) {
    out << "What it is: a constraint satisfaction solver searches assignments that obey a set of rules.\n";
    out << "Why it matters: scheduling, planning, configuration, and puzzles often reduce to CSPs.\n";
    out << "Core idea: assign one variable at a time and backtrack immediately when a constraint is violated.\n";

    std::vector<int> cols(4, -1);
    solve_queens(cols, 0);
    out << "4-Queens solution (row -> column): " << format_vector(std::vector<int>{cols[0], cols[1], cols[2], cols[3]}, 0) << "\n";
    for (int row = 0; row < 4; ++row) {
        out << "  ";
        for (int col = 0; col < 4; ++col) {
            out << (cols[row] == col ? "Q " : ". ");
        }
        out << "\n";
    }
}

double triangle_membership(double x, double a, double b, double c) {
    if (x <= a || x >= c) {
        return 0.0;
    }
    if (x == b) {
        return 1.0;
    }
    if (x < b) {
        return (x - a) / (b - a);
    }
    return (c - x) / (c - b);
}

void run_fuzzy_logic(std::ostream& out) {
    out << "What it is: a rule-based system that reasons with degrees of truth instead of crisp yes/no values.\n";
    out << "Why it matters: fuzzy control is common in appliances, process control, and human-readable heuristics.\n";
    out << "Core idea: compute memberships, fire linguistic rules, then defuzzify to a numeric action.\n";

    const double temperature = 29.0;
    const double humidity = 78.0;
    const double warm = triangle_membership(temperature, 18.0, 25.0, 32.0);
    const double hot = triangle_membership(temperature, 26.0, 34.0, 42.0);
    const double humid = triangle_membership(humidity, 50.0, 75.0, 100.0);

    const double fan_medium = warm;
    const double fan_high = std::max(hot, humid);
    const double fan_low = std::max(0.0, 1.0 - std::max(fan_medium, fan_high));

    const double numerator = fan_low * 25.0 + fan_medium * 60.0 + fan_high * 95.0;
    const double denominator = fan_low + fan_medium + fan_high;
    const double output = numerator / denominator;

    out << "temperature memberships -> warm=" << warm << " hot=" << hot << "\n";
    out << "humidity membership -> humid=" << humid << "\n";
    out << "fan memberships -> low=" << fan_low << " medium=" << fan_medium << " high=" << fan_high << "\n";
    out << "Defuzzified fan speed recommendation -> " << output << "%\n";
}

void run_kalman_filter(std::ostream& out) {
    out << "What it is: a recursive estimator that combines predictions with noisy observations.\n";
    out << "Why it matters: navigation, tracking, robotics, and sensor fusion rely on Kalman filtering.\n";
    out << "Core idea: predict the next state, then correct it using the measurement weighted by uncertainty.\n";

    const std::vector<double> measurements{0.4, 0.5, 1.4, 1.8, 2.6, 2.9, 4.2};
    double x = 0.0;
    double p = 1.0;
    const double q = 0.15;
    const double r = 0.25;

    for (std::size_t t = 0; t < measurements.size(); ++t) {
        p += q;
        const double k = p / (p + r);
        x = x + k * (measurements[t] - x);
        p = (1.0 - k) * p;
        out << "t=" << t
            << " measurement=" << measurements[t]
            << " estimate=" << x
            << " kalman_gain=" << k << "\n";
    }
}

double cosine_similarity(const std::vector<double>& a, const std::vector<double>& b) {
    double dot = 0.0;
    double na = 0.0;
    double nb = 0.0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
    }
    return dot / (std::sqrt(na) * std::sqrt(nb));
}

void run_vector_search(std::ostream& out) {
    out << "What it is: similarity search over embedding vectors.\n";
    out << "Why it matters: semantic search, retrieval-augmented generation, and recommendation systems depend on this pattern.\n";
    out << "Core idea: embed queries and documents into the same vector space, then rank by cosine similarity.\n";

    struct Item {
        std::string name;
        std::vector<double> embedding;
    };
    const std::vector<Item> items = {
        {"llm_notes", {0.9, 0.8, 0.1}},
        {"robotics_lab", {0.2, 0.1, 0.95}},
        {"ml_basics", {0.85, 0.7, 0.2}},
        {"cooking_blog", {0.05, 0.2, 0.1}}
    };
    const std::vector<double> query{0.88, 0.75, 0.15};

    std::vector<std::pair<double, std::string>> scored;
    for (const auto& item : items) {
        scored.push_back({cosine_similarity(query, item.embedding), item.name});
    }
    std::sort(scored.begin(), scored.end(), std::greater<>());

    out << "Query embedding: " << format_vector(query) << "\n";
    out << std::fixed << std::setprecision(4);
    for (const auto& [score, name] : scored) {
        out << "  " << name << " -> cosine similarity " << score << "\n";
    }
}

std::vector<std::string> tokenize_chars(const std::string& text) {
    std::vector<std::string> tokens;
    for (unsigned char ch : text) {
        if (ch != ' ') {
            tokens.push_back(std::string(1, static_cast<char>(ch)));
        }
    }
    tokens.push_back("</w>");
    return tokens;
}

void run_bpe_tokenizer(std::ostream& out) {
    out << "What it is: Byte Pair Encoding style tokenization learns frequent symbol merges.\n";
    out << "Why it matters: many modern LLM tokenizers use subword segmentation to balance vocabulary size and flexibility.\n";
    out << "Core idea: repeatedly merge the most common adjacent pair of symbols.\n";

    std::vector<std::vector<std::string>> corpus = {
        tokenize_chars("lower"),
        tokenize_chars("lowest"),
        tokenize_chars("newer"),
        tokenize_chars("wider")
    };

    for (int merge_step = 1; merge_step <= 4; ++merge_step) {
        std::map<std::pair<std::string, std::string>, int> pair_count;
        for (const auto& word : corpus) {
            for (std::size_t i = 0; i + 1 < word.size(); ++i) {
                pair_count[{word[i], word[i + 1]}] += 1;
            }
        }

        auto best = std::max_element(pair_count.begin(), pair_count.end(), [](const auto& a, const auto& b) {
            return a.second < b.second;
        });
        if (best == pair_count.end()) {
            break;
        }
        const std::string merged = best->first.first + best->first.second;
        out << "merge " << merge_step << " -> (" << best->first.first << ", " << best->first.second
            << ") count=" << best->second << " new_token=" << merged << "\n";

        for (auto& word : corpus) {
            std::vector<std::string> next;
            for (std::size_t i = 0; i < word.size(); ++i) {
                if (i + 1 < word.size() && word[i] == best->first.first && word[i + 1] == best->first.second) {
                    next.push_back(merged);
                    ++i;
                } else {
                    next.push_back(word[i]);
                }
            }
            word = next;
        }
    }

    out << "Final segmented corpus:\n";
    for (const auto& word : corpus) {
        out << "  " << format_string_vector(word) << "\n";
    }
}

}  // namespace

std::vector<Demo> get_extended_ai_demos() {
    return {
        {"decision_tree", "Decision Tree", "essential", "Recursive classification by impurity-reducing splits.",
         "Customer churn triage, medical risk screening, or rule-like approval systems.",
         "You want a human-readable model that can split on simple feature thresholds.", run_decision_tree},
        {"knn", "k-Nearest Neighbors", "essential", "Similarity-based classification from nearby examples.",
         "Recommendation by similar users/items, simple image recognition, or anomaly comparison.",
         "Local similarity is more important than learning a global parametric model and the dataset is modest.", run_knn},
        {"pca", "Principal Component Analysis", "advanced", "Dimensionality reduction via the top variance directions.",
         "Feature compression, data visualization, or denoising correlated sensor streams.",
         "You need fewer dimensions while preserving as much variance structure as possible.", run_pca},
        {"svm", "Support Vector Machine", "advanced", "Large-margin linear classification with hinge loss.",
         "Text classification, bioinformatics, or small-to-medium tabular classification problems.",
         "Classes are fairly separable and you want a strong margin-based classifier on limited data.", run_svm},
        {"markov_chain", "Markov Chain", "essential", "State-transition dynamics and evolving distributions.",
         "Website funnel modeling, queue systems, or simple user behavior simulation.",
         "The next step depends mostly on the current state rather than long history.", run_markov_chain},
        {"bayesian_network", "Bayesian Network", "advanced", "Posterior inference on a compact causal graph.",
         "Fault diagnosis, medical diagnosis, or risk analysis with explicit dependencies.",
         "You know the causal relationships and need to reason under uncertainty with interpretable probabilities.", run_bayesian_network},
        {"simulated_annealing", "Simulated Annealing", "advanced", "Temperature-guided optimization over a rough objective.",
         "Manufacturing schedules, route layout, or tuning a system with many local optima.",
         "You can score a solution but gradients or exact search are impractical.", run_simulated_annealing},
        {"csp_backtracking", "Constraint Satisfaction Backtracking", "advanced", "Backtracking search over constrained assignments.",
         "Timetabling, Sudoku-like solvers, seating plans, or resource assignment under hard rules.",
         "Hard constraints dominate the problem and invalid partial assignments should be cut early.", run_csp_backtracking},
        {"fuzzy_logic", "Fuzzy Logic Controller", "advanced", "Approximate reasoning with linguistic rules.",
         "Air-conditioner fan control, washing machines, or process-control systems with human-style heuristics.",
         "Rules are qualitative, boundaries are soft, and you want behavior that resembles expert judgment.", run_fuzzy_logic},
        {"kalman_filter", "Kalman Filter", "advanced", "Recursive state estimation under measurement noise.",
         "GPS smoothing, drone tracking, or sensor fusion in robotics and vehicles.",
         "You receive noisy measurements over time and need a continuously updated best estimate.", run_kalman_filter},
        {"vector_search", "Vector Search", "expert", "Embedding retrieval with cosine similarity ranking.",
         "Semantic document search, retrieval-augmented generation, or recommendation engines.",
         "You already have embeddings and want retrieval by meaning instead of exact keyword overlap.", run_vector_search},
        {"bpe_tokenizer", "BPE Tokenizer", "expert", "Subword vocabulary construction by pair merges.",
         "LLM preprocessing pipelines, multilingual text systems, or compact vocabulary design.",
         "You need subword units that balance vocabulary size with coverage over open-ended text.", run_bpe_tokenizer}
    };
}
