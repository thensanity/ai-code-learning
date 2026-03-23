#include "demos.h"

#include <array>
#include <limits>

namespace {

void run_hmm_viterbi(std::ostream& out) {
    out << "What it is: a Hidden Markov Model treats the true state as hidden and the observations as noisy evidence.\n";
    out << "Why it matters: speech, tagging, tracking, and other sequential inference systems use this structure.\n";
    out << "Core idea: Viterbi uses dynamic programming to find the single most likely hidden-state sequence.\n";

    const std::vector<std::string> states{"Rainy", "Sunny"};
    const std::vector<std::string> obs{"walk", "shop", "clean"};
    const std::vector<double> start{0.6, 0.4};
    const std::vector<std::vector<double>> transition{{0.7, 0.3}, {0.4, 0.6}};
    const std::map<std::string, std::vector<double>> emission{
        {"walk", {0.1, 0.6}},
        {"shop", {0.4, 0.3}},
        {"clean", {0.5, 0.1}}
    };

    const double neg_inf = -1e18;
    std::vector<std::vector<double>> dp(obs.size(), std::vector<double>(states.size(), neg_inf));
    std::vector<std::vector<int>> back(obs.size(), std::vector<int>(states.size(), -1));

    for (std::size_t s = 0; s < states.size(); ++s) {
        dp[0][s] = std::log(start[s]) + std::log(emission.at(obs[0])[s]);
    }

    for (std::size_t t = 1; t < obs.size(); ++t) {
        for (std::size_t s = 0; s < states.size(); ++s) {
            for (std::size_t prev = 0; prev < states.size(); ++prev) {
                const double candidate = dp[t - 1][prev] + std::log(transition[prev][s]) + std::log(emission.at(obs[t])[s]);
                if (candidate > dp[t][s]) {
                    dp[t][s] = candidate;
                    back[t][s] = static_cast<int>(prev);
                }
            }
        }
    }

    int last_state = dp.back()[0] > dp.back()[1] ? 0 : 1;
    std::vector<std::string> path(obs.size());
    for (int t = static_cast<int>(obs.size()) - 1; t >= 0; --t) {
        path[t] = states[last_state];
        last_state = back[t][last_state];
        if (last_state < 0 && t > 0) {
            break;
        }
    }

    out << "Observation sequence: " << format_string_vector(obs) << "\n";
    out << "Most likely hidden states: " << format_string_vector(path) << "\n";
}

void run_q_learning(std::ostream& out) {
    out << "What it is: an off-policy reinforcement learning algorithm that learns action values from trial and error.\n";
    out << "Why it matters: game bots, control systems, and recommendation loops often start from Q-learning concepts.\n";
    out << "Core idea: update Q(s, a) toward reward + gamma * max_a' Q(s', a').\n";

    constexpr int states = 6;
    constexpr int actions = 2;
    std::array<std::array<double, actions>, states> q{};
    const double alpha = 0.2;
    const double gamma = 0.9;
    double epsilon = 0.3;
    std::uniform_real_distribution<double> real_dist(0.0, 1.0);
    std::uniform_int_distribution<int> state_dist(1, 4);

    auto step = [](int state, int action) {
        const int next = action == 0 ? state - 1 : state + 1;
        const bool terminal = next == 0 || next == 5;
        const double reward = next == 5 ? 10.0 : (next == 0 ? -10.0 : -1.0);
        return std::make_tuple(next, reward, terminal);
    };

    for (int episode = 0; episode < 400; ++episode) {
        int state = state_dist(rng());
        for (int t = 0; t < 20; ++t) {
            int action = 0;
            if (real_dist(rng()) < epsilon) {
                action = std::uniform_int_distribution<int>(0, 1)(rng());
            } else {
                action = q[state][1] > q[state][0] ? 1 : 0;
            }

            const auto [next, reward, terminal] = step(state, action);
            const double next_best = terminal ? 0.0 : std::max(q[next][0], q[next][1]);
            q[state][action] += alpha * (reward + gamma * next_best - q[state][action]);
            state = next;
            if (terminal) {
                break;
            }
        }
        epsilon *= 0.995;
    }

    for (int state = 1; state <= 4; ++state) {
        const int best_action = q[state][1] > q[state][0] ? 1 : 0;
        out << "state " << state
            << "  Q(left)=" << std::fixed << std::setprecision(3) << q[state][0]
            << "  Q(right)=" << q[state][1]
            << "  policy=" << (best_action == 0 ? "left" : "right") << "\n";
    }

    int state = 2;
    out << "Greedy rollout from state 2: ";
    while (state != 0 && state != 5) {
        out << state << " -> ";
        const int action = q[state][1] > q[state][0] ? 1 : 0;
        state = action == 0 ? state - 1 : state + 1;
    }
    out << state << "\n";
}

void run_genetic_algorithm(std::ostream& out) {
    out << "What it is: a population-based optimization algorithm inspired by evolution.\n";
    out << "Why it matters: it is useful when gradients are unavailable, landscapes are rough, or solutions are combinatorial.\n";
    out << "Core idea: selection keeps good candidates, crossover recombines them, and mutation preserves exploration.\n";

    const std::string target = "101101011010";
    const int pop_size = 30;
    const int generations = 60;
    std::bernoulli_distribution bit_dist(0.5);
    std::uniform_real_distribution<double> mutation_roll(0.0, 1.0);

    auto random_individual = [&]() {
        std::string bits = target;
        for (char& ch : bits) {
            ch = bit_dist(rng()) ? '1' : '0';
        }
        return bits;
    };

    auto fitness = [&](const std::string& bits) {
        int score = 0;
        for (std::size_t i = 0; i < bits.size(); ++i) {
            if (bits[i] == target[i]) {
                ++score;
            }
        }
        return score;
    };

    auto select_parent = [&](const std::vector<std::string>& population) {
        std::uniform_int_distribution<int> pick(0, static_cast<int>(population.size()) - 1);
        std::string best = population[pick(rng())];
        for (int i = 0; i < 2; ++i) {
            const std::string& challenger = population[pick(rng())];
            if (fitness(challenger) > fitness(best)) {
                best = challenger;
            }
        }
        return best;
    };

    std::vector<std::string> population(pop_size);
    for (auto& individual : population) {
        individual = random_individual();
    }

    for (int generation = 0; generation <= generations; ++generation) {
        auto best_it = std::max_element(population.begin(), population.end(), [&](const auto& a, const auto& b) {
            return fitness(a) < fitness(b);
        });
        if (generation % 10 == 0 || fitness(*best_it) == static_cast<int>(target.size())) {
            out << "generation " << std::setw(2) << generation
                << "  best=" << *best_it
                << "  fitness=" << fitness(*best_it) << "/" << target.size() << "\n";
        }
        if (generation == generations || fitness(*best_it) == static_cast<int>(target.size())) {
            break;
        }

        std::vector<std::string> next;
        next.push_back(*best_it);
        while (static_cast<int>(next.size()) < pop_size) {
            const std::string p1 = select_parent(population);
            const std::string p2 = select_parent(population);
            const int cut = std::uniform_int_distribution<int>(1, static_cast<int>(target.size()) - 2)(rng());
            std::string child = p1.substr(0, cut) + p2.substr(cut);
            for (char& bit : child) {
                if (mutation_roll(rng()) < 0.02) {
                    bit = bit == '1' ? '0' : '1';
                }
            }
            next.push_back(child);
        }
        population = next;
    }
}

struct NimState {
    int stones;
    int player;
};

bool is_terminal(const NimState& state) {
    return state.stones == 0;
}

std::vector<int> legal_actions(const NimState& state) {
    std::vector<int> actions;
    for (int take = 1; take <= 2; ++take) {
        if (state.stones >= take) {
            actions.push_back(take);
        }
    }
    return actions;
}

NimState apply_action(const NimState& state, int action) {
    return {state.stones - action, -state.player};
}

double rollout_value(NimState state) {
    while (!is_terminal(state)) {
        const auto actions = legal_actions(state);
        const int action = actions[std::uniform_int_distribution<int>(0, static_cast<int>(actions.size()) - 1)(rng())];
        state = apply_action(state, action);
    }
    return -1.0;
}

void run_mcts(std::ostream& out) {
    out << "What it is: Monte Carlo Tree Search estimates strong actions by combining tree search with repeated random rollouts.\n";
    out << "Why it matters: game AI and planning systems use it when exact search is too expensive.\n";
    out << "Core idea: iterate selection, expansion, simulation, and backpropagation with an exploration bonus such as UCT.\n";

    struct Node {
        NimState state;
        int parent;
        int action_from_parent;
        std::vector<int> children;
        std::vector<int> untried_actions;
        int visits = 0;
        double total_value = 0.0;
    };

    std::vector<Node> tree;
    tree.push_back({{7, 1}, -1, 0, {}, legal_actions({7, 1}), 0, 0.0});
    const double exploration = 1.414;

    for (int iter = 0; iter < 2500; ++iter) {
        int node_index = 0;
        std::vector<int> path{0};

        while (tree[node_index].untried_actions.empty() && !tree[node_index].children.empty()) {
            double best_score = -1e18;
            int best_child = tree[node_index].children.front();
            for (int child_index : tree[node_index].children) {
                const Node& child = tree[child_index];
                const double child_mean = child.total_value / child.visits;
                const double exploit = -child_mean;
                const double explore = exploration * std::sqrt(std::log(std::max(1, tree[node_index].visits)) / child.visits);
                const double score = exploit + explore;
                if (score > best_score) {
                    best_score = score;
                    best_child = child_index;
                }
            }
            node_index = best_child;
            path.push_back(node_index);
        }

        if (!tree[node_index].untried_actions.empty()) {
            const int action = tree[node_index].untried_actions.back();
            tree[node_index].untried_actions.pop_back();
            const NimState child_state = apply_action(tree[node_index].state, action);
            tree.push_back({child_state, node_index, action, {}, legal_actions(child_state), 0, 0.0});
            const int child_index = static_cast<int>(tree.size()) - 1;
            tree[node_index].children.push_back(child_index);
            node_index = child_index;
            path.push_back(node_index);
        }

        double value = rollout_value(tree[node_index].state);
        for (auto it = path.rbegin(); it != path.rend(); ++it) {
            Node& node = tree[*it];
            node.visits += 1;
            node.total_value += value;
            value = -value;
        }
    }

    int best_action = -1;
    int best_visits = -1;
    for (int child_index : tree[0].children) {
        const Node& child = tree[child_index];
        const double root_view = -(child.total_value / child.visits);
        out << "take " << child.action_from_parent
            << " -> visits=" << child.visits
            << "  estimated root value=" << std::fixed << std::setprecision(3) << root_view << "\n";
        if (child.visits > best_visits) {
            best_visits = child.visits;
            best_action = child.action_from_parent;
        }
    }

    out << "Recommended move from 7 stones: take " << best_action << "\n";
}

void run_self_attention(std::ostream& out) {
    out << "What it is: the core transformer operation that lets each token look at every other token.\n";
    out << "Why it matters: modern LLMs and many multimodal models are built around repeated attention blocks.\n";
    out << "Core idea: compute query-key similarity, normalize with softmax, and use the weights to mix value vectors.\n";

    const std::vector<std::string> tokens{"AI", "learns", "patterns"};
    const std::vector<std::vector<double>> x = {
        {1.0, 0.2, 1.0},
        {0.7, 1.0, 0.1},
        {0.2, 1.0, 1.1}
    };
    const double scale = 1.0 / std::sqrt(3.0);

    std::vector<std::vector<double>> scores(tokens.size(), std::vector<double>(tokens.size(), 0.0));
    std::vector<std::vector<double>> attention(tokens.size(), std::vector<double>(tokens.size(), 0.0));
    std::vector<std::vector<double>> context(tokens.size(), std::vector<double>(x[0].size(), 0.0));

    for (std::size_t i = 0; i < tokens.size(); ++i) {
        double max_score = -1e18;
        for (std::size_t j = 0; j < tokens.size(); ++j) {
            for (std::size_t d = 0; d < x[i].size(); ++d) {
                scores[i][j] += x[i][d] * x[j][d] * scale;
            }
            max_score = std::max(max_score, scores[i][j]);
        }

        double denom = 0.0;
        for (std::size_t j = 0; j < tokens.size(); ++j) {
            attention[i][j] = std::exp(scores[i][j] - max_score);
            denom += attention[i][j];
        }
        for (std::size_t j = 0; j < tokens.size(); ++j) {
            attention[i][j] /= denom;
            for (std::size_t d = 0; d < x[i].size(); ++d) {
                context[i][d] += attention[i][j] * x[j][d];
            }
        }
    }

    out << "Attention weights (rows query, cols key):\n";
    for (std::size_t i = 0; i < tokens.size(); ++i) {
        out << "  " << tokens[i] << " -> " << format_vector(attention[i]) << "\n";
    }
    out << "Contextualized token vectors:\n";
    for (std::size_t i = 0; i < tokens.size(); ++i) {
        out << "  " << tokens[i] << " -> " << format_vector(context[i]) << "\n";
    }
}

void run_beam_search(std::ostream& out) {
    out << "What it is: a heuristic decoding algorithm that keeps the top-k partial sequences instead of only the single best greedy path.\n";
    out << "Why it matters: machine translation, speech recognition, and text generation use it to improve sequence decoding quality.\n";
    out << "Core idea: expand several promising prefixes in parallel and prune the rest.\n";

    using Distribution = std::vector<std::pair<std::string, double>>;
    const std::map<std::string, Distribution> next_token = {
        {"<bos>", {{"I", 0.6}, {"You", 0.4}}},
        {"I", {{"build", 0.55}, {"like", 0.45}}},
        {"You", {{"build", 0.35}, {"like", 0.65}}},
        {"build", {{"AI", 0.7}, {"tools", 0.3}}},
        {"like", {{"AI", 0.4}, {"coffee", 0.6}}},
        {"AI", {{"<eos>", 1.0}}},
        {"tools", {{"<eos>", 1.0}}},
        {"coffee", {{"<eos>", 1.0}}}
    };

    struct Beam {
        std::vector<std::string> tokens;
        double score;
        bool ended;
    };

    std::vector<Beam> beams = {{{"<bos>"}, 0.0, false}};
    const int width = 2;

    for (int step = 0; step < 4; ++step) {
        std::vector<Beam> expanded;
        for (const auto& beam : beams) {
            if (beam.ended) {
                expanded.push_back(beam);
                continue;
            }
            const auto& options = next_token.at(beam.tokens.back());
            for (const auto& [token, prob] : options) {
                Beam next = beam;
                next.tokens.push_back(token);
                next.score += std::log(prob);
                next.ended = token == "<eos>";
                expanded.push_back(next);
            }
        }

        std::sort(expanded.begin(), expanded.end(), [](const Beam& a, const Beam& b) {
            return a.score > b.score;
        });
        if (static_cast<int>(expanded.size()) > width) {
            expanded.resize(width);
        }
        beams = expanded;

        out << "step " << step + 1 << "\n";
        for (const auto& beam : beams) {
            out << "  beam " << format_string_vector(beam.tokens)
                << "  log_score=" << std::fixed << std::setprecision(3) << beam.score << "\n";
        }
    }

    const Beam& best = beams.front();
    out << "Best decoded sequence: " << format_string_vector(best.tokens) << "\n";
}

}  // namespace

std::vector<Demo> get_advanced_ai_demos() {
    return {
        {"hmm_viterbi", "Hidden Markov Model + Viterbi", "advanced", "Sequential probabilistic inference with dynamic programming.",
         "Speech decoding, part-of-speech tagging, or inferring machine states from noisy telemetry.",
         "The true state is hidden, observations are noisy, and sequence order matters.", run_hmm_viterbi},
        {"q_learning", "Q-Learning", "advanced", "Value-based reinforcement learning on a simple environment.",
         "Robot navigation, game-playing agents, or sequential control in small environments.",
         "You can interact with the environment repeatedly and want to learn from reward feedback.", run_q_learning},
        {"genetic_algorithm", "Genetic Algorithm", "advanced", "Evolutionary search with selection, crossover, and mutation.",
         "Shift scheduling, route design, hyperparameter search, or layout optimization.",
         "The search space is combinatorial or non-differentiable and you can score candidate solutions.", run_genetic_algorithm},
        {"mcts", "Monte Carlo Tree Search", "expert", "Search via rollout-driven value estimates and UCT exploration.",
         "Board-game move selection, resource planning, or lookahead in large decision trees.",
         "You can simulate futures cheaply but exact full-width search is too expensive.", run_mcts},
        {"self_attention", "Self-Attention", "expert", "The core transformer mechanism behind modern LLMs.",
         "Document summarization, chatbots, code completion, and multimodal sequence models.",
         "Long-range context matters and each token may need information from any other token.", run_self_attention},
        {"beam_search", "Beam Search", "advanced", "Multi-hypothesis sequence decoding for language systems.",
         "Machine translation, speech transcription, or structured text generation.",
         "You are generating a sequence and greedy next-token choices can miss better overall outputs.", run_beam_search}
    };
}
