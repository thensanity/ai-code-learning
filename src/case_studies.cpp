#include "demos.h"

#include <array>
#include <limits>
#include <queue>
#include <set>

namespace {

struct Cell {
    int r;
    int c;
};

int manhattan(const Cell& a, const Cell& b) {
    return std::abs(a.r - b.r) + std::abs(a.c - b.c);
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

std::vector<Cell> astar_path(const std::vector<std::string>& grid, Cell start, Cell goal) {
    struct Node {
        int r;
        int c;
        int g;
        int f;
    };
    struct Compare {
        bool operator()(const Node& a, const Node& b) const {
            return a.f > b.f;
        }
    };

    const int rows = static_cast<int>(grid.size());
    const int cols = static_cast<int>(grid[0].size());
    std::priority_queue<Node, std::vector<Node>, Compare> frontier;
    std::vector<std::vector<int>> best(rows, std::vector<int>(cols, std::numeric_limits<int>::max()));
    std::vector<std::vector<Cell>> parent(rows, std::vector<Cell>(cols, {-1, -1}));
    const std::array<Cell, 4> delta{{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};

    frontier.push({start.r, start.c, 0, manhattan(start, goal)});
    best[start.r][start.c] = 0;

    while (!frontier.empty()) {
        const Node cur = frontier.top();
        frontier.pop();
        if (cur.g != best[cur.r][cur.c]) {
            continue;
        }
        if (cur.r == goal.r && cur.c == goal.c) {
            break;
        }
        for (const auto& d : delta) {
            const int nr = cur.r + d.r;
            const int nc = cur.c + d.c;
            if (nr < 0 || nc < 0 || nr >= rows || nc >= cols || grid[nr][nc] == '#') {
                continue;
            }
            const int ng = cur.g + 1;
            if (ng < best[nr][nc]) {
                best[nr][nc] = ng;
                parent[nr][nc] = {cur.r, cur.c};
                frontier.push({nr, nc, ng, ng + manhattan({nr, nc}, goal)});
            }
        }
    }

    std::vector<Cell> path;
    Cell cursor = goal;
    while (!(cursor.r == start.r && cursor.c == start.c) && cursor.r != -1) {
        path.push_back(cursor);
        cursor = parent[cursor.r][cursor.c];
    }
    if (cursor.r == -1) {
        return {};
    }
    path.push_back(start);
    std::reverse(path.begin(), path.end());
    return path;
}

double sigmoid_local(double x) {
    return 1.0 / (1.0 + std::exp(-x));
}

std::vector<std::string> split_words_local(const std::string& text) {
    return split_words(text);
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

std::array<double, 3> principal_component_3d(const std::vector<std::array<double, 3>>& points) {
    std::array<double, 3> mean{0.0, 0.0, 0.0};
    for (const auto& p : points) {
        for (int i = 0; i < 3; ++i) {
            mean[i] += p[i];
        }
    }
    for (double& value : mean) {
        value /= points.size();
    }

    double cov[3][3] = {};
    for (const auto& p : points) {
        double centered[3];
        for (int i = 0; i < 3; ++i) {
            centered[i] = p[i] - mean[i];
        }
        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 3; ++j) {
                cov[i][j] += centered[i] * centered[j];
            }
        }
    }
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
            cov[i][j] /= std::max<std::size_t>(1, points.size() - 1);
        }
    }

    std::array<double, 3> v{1.0, 1.0, 1.0};
    for (int iter = 0; iter < 25; ++iter) {
        std::array<double, 3> next{
            cov[0][0] * v[0] + cov[0][1] * v[1] + cov[0][2] * v[2],
            cov[1][0] * v[0] + cov[1][1] * v[1] + cov[1][2] * v[2],
            cov[2][0] * v[0] + cov[2][1] * v[1] + cov[2][2] * v[2]
        };
        const double norm = std::sqrt(next[0] * next[0] + next[1] * next[1] + next[2] * next[2]);
        v = {next[0] / norm, next[1] / norm, next[2] / norm};
    }
    return v;
}

void run_robotics_stack(std::ostream& out) {
    out << "Scenario: a warehouse robot must estimate its position, plan around shelves, and slow down smoothly near obstacles.\n";
    out << "Methods mixed: Kalman filter + A* search + fuzzy logic controller.\n";

    const std::vector<std::array<double, 2>> measurements = {
        {0.1, 0.0}, {0.9, 0.3}, {2.1, 1.0}, {2.8, 2.1}, {4.2, 3.0}
    };
    std::array<double, 2> estimate{0.0, 0.0};
    std::array<double, 2> variance{1.0, 1.0};
    const double process_noise = 0.2;
    const double measurement_noise = 0.25;

    out << "1. Sensor fusion with a simple 2D Kalman update:\n";
    for (std::size_t t = 0; t < measurements.size(); ++t) {
        for (int axis = 0; axis < 2; ++axis) {
            variance[axis] += process_noise;
            const double gain = variance[axis] / (variance[axis] + measurement_noise);
            estimate[axis] += gain * (measurements[t][axis] - estimate[axis]);
            variance[axis] *= (1.0 - gain);
        }
        out << "  t=" << t
            << " measurement=" << format_vector(std::vector<double>{measurements[t][0], measurements[t][1]})
            << " estimate=" << format_vector(std::vector<double>{estimate[0], estimate[1]}) << "\n";
    }

    const std::vector<std::string> grid = {
        "......",
        ".##...",
        ".##.#.",
        "...#..",
        ".#....",
        ".....G"
    };
    const Cell start{static_cast<int>(std::round(estimate[0])), static_cast<int>(std::round(estimate[1]))};
    const Cell goal{5, 5};
    const auto path = astar_path(grid, start, goal);

    out << "2. A* route plan from estimated pose " << format_vector(std::vector<int>{start.r, start.c}, 0)
        << " to goal [5, 5]:\n";
    out << "  path length=" << (path.empty() ? 0 : static_cast<int>(path.size()) - 1) << "\n";
    for (const auto& cell : path) {
        out << "  -> [" << cell.r << ", " << cell.c << "]\n";
    }

    const double obstacle_distance = 1.4;
    const double corner_sharpness = 0.65;
    const double near = triangle_membership(obstacle_distance, 0.0, 0.8, 2.0);
    const double medium_turn = triangle_membership(corner_sharpness, 0.2, 0.5, 0.8);
    const double sharp_turn = triangle_membership(corner_sharpness, 0.6, 1.0, 1.3);
    const double slow = std::max(near, sharp_turn);
    const double medium = medium_turn;
    const double fast = std::max(0.0, 1.0 - std::max(slow, medium));
    const double speed = (slow * 0.25 + medium * 0.55 + fast * 0.9) / (slow + medium + fast);

    out << "3. Fuzzy speed controller:\n";
    out << "  obstacle_distance=" << obstacle_distance << "m corner_sharpness=" << corner_sharpness << "\n";
    out << "  memberships slow=" << slow << " medium=" << medium << " fast=" << fast << "\n";
    out << "  recommended speed=" << speed << " m/s\n";
    out << "Why this mix works: localization cleans noisy sensors, A* handles route planning, and fuzzy logic keeps motion smooth in edge cases.\n";
}

void run_autonomous_driving_stack(std::ostream& out) {
    out << "Scenario: a highway driving assistant tracks a lead car, estimates collision risk, and chooses a safe short maneuver plan.\n";
    out << "Methods mixed: Kalman filter + logistic regression style risk scoring + beam-search planning + expert rules.\n";

    const std::vector<double> measured_distances{29.5, 27.9, 25.8, 24.1, 22.0};
    double distance_estimate = 30.0;
    double variance = 1.5;
    const double process_noise = 0.4;
    const double measurement_noise = 0.8;

    out << "1. Track noisy lead-car distance:\n";
    for (std::size_t t = 0; t < measured_distances.size(); ++t) {
        variance += process_noise;
        const double gain = variance / (variance + measurement_noise);
        distance_estimate += gain * (measured_distances[t] - distance_estimate);
        variance *= (1.0 - gain);
        out << "  t=" << t << " measured=" << measured_distances[t]
            << "m estimate=" << distance_estimate << "m\n";
    }

    const double ego_speed = 24.0;
    const double lead_speed = 18.0;
    const double relative_speed = ego_speed - lead_speed;
    const double ttc = distance_estimate / std::max(0.1, relative_speed);
    const double lane_offset = 0.35;
    const double risk = sigmoid_local(-1.2 * ttc + 2.2 * relative_speed / 10.0 + 1.7 * lane_offset);

    out << "2. Logistic collision-risk score:\n";
    out << "  ego_speed=" << ego_speed << "m/s lead_speed=" << lead_speed
        << "m/s relative_speed=" << relative_speed << "m/s\n";
    out << "  time_to_collision=" << ttc << "s risk_probability=" << risk << "\n";

    struct Beam {
        std::vector<std::string> actions;
        double score;
    };
    std::map<std::string, std::vector<std::pair<std::string, double>>> next_actions = {
        {"start", {{"keep_lane", -risk * 2.2}, {"soft_brake", 0.4}, {"change_lane_left", 0.2}}},
        {"keep_lane", {{"keep_lane", -risk * 2.8}, {"soft_brake", 0.3}, {"change_lane_left", 0.1}}},
        {"soft_brake", {{"soft_brake", 0.7}, {"keep_lane", 0.2}, {"change_lane_left", 0.4}}},
        {"change_lane_left", {{"stabilize", 0.8}, {"soft_brake", 0.3}}},
        {"stabilize", {{"stabilize", 0.4}}},
    };
    std::vector<Beam> beams = {{{"start"}, 0.0}};
    for (int step = 0; step < 3; ++step) {
        std::vector<Beam> expanded;
        for (const auto& beam : beams) {
            const auto& options = next_actions[beam.actions.back()];
            for (const auto& [action, gain] : options) {
                Beam next = beam;
                next.actions.push_back(action);
                next.score += gain;
                expanded.push_back(next);
            }
        }
        std::sort(expanded.begin(), expanded.end(), [](const Beam& a, const Beam& b) {
            return a.score > b.score;
        });
        if (expanded.size() > 3) {
            expanded.resize(3);
        }
        beams = expanded;
    }

    out << "3. Beam-search maneuver candidates:\n";
    for (const auto& beam : beams) {
        out << "  " << format_string_vector(beam.actions) << " score=" << beam.score << "\n";
    }

    bool pedestrian_detected = false;
    bool lane_confidence_low = lane_offset > 0.75;
    std::string final_action = beams.front().actions[1];
    if (risk > 0.8 || pedestrian_detected) {
        final_action = "hard_brake";
    } else if (lane_confidence_low) {
        final_action = "soft_brake";
    }

    out << "4. Expert safety override:\n";
    out << "  if risk > 0.8 or pedestrian_detected -> hard_brake\n";
    out << "  final_action=" << final_action << "\n";
    out << "Why this mix works: tracking stabilizes perception, a learned risk score estimates danger, search looks ahead, and rules enforce hard safety constraints.\n";
}

void run_adaptive_game_graphics(std::ostream& out) {
    out << "Scenario: a game auto-tunes graphics to keep frame rate smooth without overreacting to temporary spikes.\n";
    out << "Methods mixed: k-NN device profiling + linear FPS estimation + Q-learning policy table + fuzzy smoothing.\n";

    struct Device {
        std::array<double, 3> features;
        std::string tier;
    };
    const std::vector<Device> devices = {
        {{{3.0, 4.0, 8.0}}, "low"},
        {{{5.0, 6.0, 16.0}}, "mid"},
        {{{8.0, 9.0, 16.0}}, "high"},
        {{{9.0, 10.0, 32.0}}, "high"}
    };
    const std::array<double, 3> current_device{6.2, 7.0, 16.0};
    std::vector<std::pair<double, std::string>> ranked;
    for (const auto& device : devices) {
        double dist = 0.0;
        for (int i = 0; i < 3; ++i) {
            const double diff = current_device[i] - device.features[i];
            dist += diff * diff;
        }
        ranked.push_back({std::sqrt(dist), device.tier});
    }
    std::sort(ranked.begin(), ranked.end());
    std::map<std::string, double> votes;
    for (int i = 0; i < 3; ++i) {
        votes[ranked[i].second] += 1.0 / (ranked[i].first + 1e-6);
    }
    std::string tier = "low";
    double best_vote = -1.0;
    for (const auto& [label, vote] : votes) {
        if (vote > best_vote) {
            best_vote = vote;
            tier = label;
        }
    }

    out << "1. k-NN device tier classification:\n";
    out << "  nearest tiers=" << ranked[0].second << ", " << ranked[1].second << ", " << ranked[2].second << "\n";
    out << "  inferred tier=" << tier << "\n";

    struct Setting {
        std::string name;
        double quality;
        double resolution_scale;
    };
    const std::vector<Setting> settings = {
        {"ultra", 1.0, 1.0},
        {"high", 0.8, 0.95},
        {"medium", 0.55, 0.85},
        {"low", 0.3, 0.75}
    };

    auto tier_bonus = [&](const std::string& t) {
        if (t == "high") {
            return 35.0;
        }
        if (t == "mid") {
            return 18.0;
        }
        return 6.0;
    };

    out << "2. Linear FPS estimate for candidate settings:\n";
    int recommended_index = 0;
    double best_margin = -1e18;
    const double target_fps = 60.0;
    for (std::size_t i = 0; i < settings.size(); ++i) {
        const auto& s = settings[i];
        const double predicted_fps = 28.0 + tier_bonus(tier) - 22.0 * s.quality - 14.0 * s.resolution_scale;
        const double margin = predicted_fps - target_fps;
        out << "  " << s.name << " -> predicted_fps=" << predicted_fps << "\n";
        if (predicted_fps >= target_fps && (best_margin < 0.0 || margin < best_margin)) {
            best_margin = margin;
            recommended_index = static_cast<int>(i);
        } else if (best_margin < 0.0 && predicted_fps > (28.0 + tier_bonus(tier) - 22.0 * settings[recommended_index].quality - 14.0 * settings[recommended_index].resolution_scale)) {
            recommended_index = static_cast<int>(i);
        }
    }

    const int fps_bucket = 0;
    const int temp_bucket = 1;
    const std::array<std::array<std::string, 3>, 3> q_policy{{
        {{"decrease_quality", "decrease_quality", "decrease_resolution"}},
        {{"hold", "hold", "decrease_quality"}},
        {{"increase_quality", "hold", "decrease_quality"}}
    }};
    const std::string rl_action = q_policy[fps_bucket][temp_bucket];
    out << "3. Q-learning style runtime policy:\n";
    out << "  state=(fps_low, temp_medium) -> action=" << rl_action << "\n";

    const double fps_error = 60.0 - 54.0;
    const double temperature = 72.0;
    const double small_error = triangle_membership(fps_error, 0.0, 4.0, 9.0);
    const double large_error = triangle_membership(fps_error, 6.0, 12.0, 20.0);
    const double hot = triangle_membership(temperature, 72.0, 85.0, 98.0);
    const double gentle = small_error;
    const double aggressive = std::max(large_error, hot);
    const double keep = std::max(0.0, 1.0 - std::max(gentle, aggressive));
    const double adjustment = (keep * 0.0 + gentle * 0.15 + aggressive * 0.35) / (keep + gentle + aggressive);

    out << "4. Fuzzy adjustment smoothing:\n";
    out << "  fps_error=" << fps_error << " temperature=" << temperature << "\n";
    out << "  keep=" << keep << " gentle=" << gentle << " aggressive=" << aggressive << "\n";
    out << "  apply_quality_delta=" << adjustment << "\n";
    out << "Recommended stack output: start at setting=" << settings[recommended_index].name
        << ", runtime_action=" << rl_action << ", smooth_delta=" << adjustment << "\n";
    out << "Why this mix works: instance-based profiling matches similar hardware, regression predicts FPS, policy logic reacts online, and fuzzy logic prevents jarring oscillations.\n";
}

void run_support_ai_stack(std::ostream& out) {
    out << "Scenario: a support assistant classifies a ticket, retrieves relevant knowledge, and routes it with explicit business rules.\n";
    out << "Methods mixed: Naive Bayes + vector search + expert-system routing.\n";

    struct Document {
        std::string label;
        std::string text;
    };
    const std::vector<Document> training = {
        {"billing", "refund charged payment invoice"},
        {"billing", "double charged invoice refund"},
        {"technical", "app crash login error bug"},
        {"technical", "server timeout bug failure"},
        {"account", "reset password access account"},
        {"account", "two factor locked account"}
    };

    std::set<std::string> vocab;
    std::map<std::string, int> class_count;
    std::map<std::string, std::map<std::string, int>> word_count;
    std::map<std::string, int> total_words;
    for (const auto& doc : training) {
        class_count[doc.label] += 1;
        for (const auto& token : split_words_local(doc.text)) {
            vocab.insert(token);
            word_count[doc.label][token] += 1;
            total_words[doc.label] += 1;
        }
    }

    const std::string ticket = "customer charged twice and wants refund";
    auto tokens = split_words_local(ticket);
    std::map<std::string, double> scores;
    for (const auto& [label, count] : class_count) {
        scores[label] = std::log(static_cast<double>(count) / training.size());
        for (const auto& token : tokens) {
            const double likelihood = static_cast<double>(word_count[label][token] + 1) / (total_words[label] + vocab.size());
            scores[label] += std::log(likelihood);
        }
    }
    std::string predicted_label = "billing";
    if (scores["technical"] > scores[predicted_label]) {
        predicted_label = "technical";
    }
    if (scores["account"] > scores[predicted_label]) {
        predicted_label = "account";
    }

    out << "1. Naive Bayes ticket classification:\n";
    out << "  ticket=\"" << ticket << "\"\n";
    out << "  predicted_label=" << predicted_label << "\n";

    struct KB {
        std::string name;
        std::vector<double> emb;
    };
    const std::vector<KB> kb = {
        {"refund_policy", {0.95, 0.2, 0.1}},
        {"login_troubleshooting", {0.15, 0.92, 0.2}},
        {"account_unlock", {0.2, 0.35, 0.88}}
    };
    const std::vector<double> query_embedding{0.92, 0.18, 0.12};
    std::vector<std::pair<double, std::string>> retrieval;
    for (const auto& item : kb) {
        retrieval.push_back({cosine_similarity(query_embedding, item.emb), item.name});
    }
    std::sort(retrieval.begin(), retrieval.end(), std::greater<>());

    out << "2. Vector retrieval for the best knowledge article:\n";
    for (const auto& [score, name] : retrieval) {
        out << "  " << name << " -> similarity=" << score << "\n";
    }

    bool vip_customer = true;
    bool refund_amount_high = true;
    std::string route = "standard_queue";
    if (predicted_label == "billing") {
        route = "billing_queue";
    }
    if (vip_customer || refund_amount_high) {
        route = "priority_billing_specialist";
    }

    out << "3. Expert routing rules:\n";
    out << "  if billing -> billing_queue\n";
    out << "  if vip_customer or refund_amount_high -> priority_billing_specialist\n";
    out << "  final_route=" << route << "\n";
    out << "Why this mix works: classification labels the request, retrieval brings supporting context, and explicit rules keep escalation decisions auditable.\n";
}

void run_smart_factory_stack(std::ostream& out) {
    out << "Scenario: a factory monitors a machine cell, flags defect risk early, and decides whether to slow or stop the line.\n";
    out << "Methods mixed: PCA + k-means style clustering + logistic risk scoring + expert rules.\n";

    const std::vector<std::array<double, 3>> healthy_history = {
        {70.0, 0.11, 12.0}, {71.0, 0.10, 11.5}, {69.5, 0.12, 12.1}, {70.5, 0.11, 11.8}
    };
    const auto pc = principal_component_3d(healthy_history);
    const std::array<double, 3> current{83.0, 0.42, 18.0};

    out << "1. PCA compresses sensor streams (temp, vibration, cycle_time) into one health axis:\n";
    out << "  principal_axis=" << format_vector(std::vector<double>{pc[0], pc[1], pc[2]}) << "\n";
    const double health_projection = current[0] * pc[0] + current[1] * pc[1] + current[2] * pc[2];
    out << "  current_projection=" << health_projection << "\n";

    const double normal_centroid = 47.0;
    const double defect_centroid = 63.0;
    const std::string cluster = std::abs(health_projection - normal_centroid) < std::abs(health_projection - defect_centroid)
        ? "normal_like" : "defect_like";
    out << "2. k-means style cluster assignment:\n";
    out << "  nearest_cluster=" << cluster << "\n";

    const double temp = current[0];
    const double vibration = current[1];
    const double defect_risk = sigmoid_local(-8.0 + 0.08 * temp + 5.5 * vibration + (cluster == "defect_like" ? 1.4 : 0.0));
    out << "3. Logistic defect-risk score:\n";
    out << "  temp=" << temp << " vibration=" << vibration << " defect_risk=" << defect_risk << "\n";

    std::string action = "continue";
    if (defect_risk > 0.8 || temp > 85.0) {
        action = "stop_and_inspect";
    } else if (defect_risk > 0.55) {
        action = "slow_line_and_alert";
    }
    out << "4. Expert operating rules:\n";
    out << "  if defect_risk > 0.8 or temp > 85 -> stop_and_inspect\n";
    out << "  else if defect_risk > 0.55 -> slow_line_and_alert\n";
    out << "  final_action=" << action << "\n";
    out << "Why this mix works: PCA compresses noisy sensors, clustering spots pattern similarity, the classifier scores defect probability, and rules enforce safe operations.\n";
}

void run_trading_risk_stack(std::ostream& out) {
    out << "Scenario: a trading desk estimates market regime, forecasts short-term return, and cuts exposure when crash risk rises.\n";
    out << "Methods mixed: Markov chain + linear regression + Bayesian-network style risk inference + expert limits.\n";

    const std::vector<std::string> regimes{"bull", "neutral", "stress"};
    const std::vector<std::vector<double>> transition = {
        {0.72, 0.22, 0.06},
        {0.25, 0.50, 0.25},
        {0.10, 0.35, 0.55}
    };
    std::vector<double> dist{0.0, 1.0, 0.0};
    for (int step = 0; step < 3; ++step) {
        std::vector<double> next(3, 0.0);
        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 3; ++j) {
                next[j] += dist[i] * transition[i][j];
            }
        }
        dist = next;
    }
    out << "1. Markov market regime forecast after 3 steps -> " << format_vector(dist) << "\n";

    const double momentum = 0.7;
    const double volatility = 1.1;
    const double macro_surprise = -0.4;
    const double expected_return = 0.45 * momentum - 0.9 * volatility + 0.6 * macro_surprise + 0.15;
    out << "2. Linear return forecast:\n";
    out << "  expected_return=" << expected_return << "%\n";

    const bool liquidity_shock = true;
    const double p_stress = dist[2];
    const double crash_risk = liquidity_shock
        ? (0.85 * p_stress + 0.35 * dist[1] + 0.05 * dist[0])
        : (0.55 * p_stress + 0.18 * dist[1] + 0.02 * dist[0]);
    out << "3. Bayesian-network style crash risk:\n";
    out << "  liquidity_shock=" << (liquidity_shock ? "true" : "false")
        << " crash_risk=" << crash_risk << "\n";

    std::string exposure = "hold_position";
    if (crash_risk > 0.55 || expected_return < -0.25) {
        exposure = "cut_to_defensive_size";
    } else if (expected_return > 0.2 && crash_risk < 0.25) {
        exposure = "increase_risk_slightly";
    }
    out << "4. Expert desk limits:\n";
    out << "  final_exposure_action=" << exposure << "\n";
    out << "Why this mix works: regimes give context, regression gives a fast forecast, probabilistic risk catches tail events, and explicit desk rules cap downside.\n";
}

void run_hospital_triage_stack(std::ostream& out) {
    out << "Scenario: an emergency department triages a patient, estimates severity, and decides whether to fast-track ICU review.\n";
    out << "Methods mixed: Naive Bayes + k-NN severity matching + Bayesian risk + expert rules.\n";

    struct TrainingDoc {
        std::string label;
        std::string text;
    };
    const std::vector<TrainingDoc> docs = {
        {"infection", "fever chills infection fatigue"},
        {"infection", "fever cough sepsis infection"},
        {"cardiac", "chest pain pressure sweating"},
        {"respiratory", "shortness breath wheeze oxygen"},
        {"respiratory", "cough low oxygen breathing"}
    };
    std::set<std::string> vocab;
    std::map<std::string, int> class_count;
    std::map<std::string, std::map<std::string, int>> word_count;
    std::map<std::string, int> total_words;
    for (const auto& doc : docs) {
        class_count[doc.label] += 1;
        for (const auto& token : split_words_local(doc.text)) {
            vocab.insert(token);
            word_count[doc.label][token] += 1;
            total_words[doc.label] += 1;
        }
    }
    const std::string complaint = "fever cough low oxygen and fatigue";
    std::map<std::string, double> scores;
    for (const auto& [label, count] : class_count) {
        scores[label] = std::log(static_cast<double>(count) / docs.size());
        for (const auto& token : split_words_local(complaint)) {
            const double likelihood = static_cast<double>(word_count[label][token] + 1) / (total_words[label] + vocab.size());
            scores[label] += std::log(likelihood);
        }
    }
    std::string syndrome = "infection";
    if (scores["cardiac"] > scores[syndrome]) {
        syndrome = "cardiac";
    }
    if (scores["respiratory"] > scores[syndrome]) {
        syndrome = "respiratory";
    }
    out << "1. Naive Bayes syndrome label -> " << syndrome << "\n";

    struct Case {
        std::array<double, 3> vitals;
        std::string severity;
    };
    const std::vector<Case> cases = {
        {{{92, 38.0, 96}}, "moderate"},
        {{{118, 39.1, 90}}, "high"},
        {{{130, 40.0, 84}}, "critical"},
        {{{88, 37.2, 98}}, "low"}
    };
    const std::array<double, 3> patient{124, 39.2, 86};
    std::vector<std::pair<double, std::string>> nearest;
    for (const auto& c : cases) {
        double dist = 0.0;
        for (int i = 0; i < 3; ++i) {
            const double diff = patient[i] - c.vitals[i];
            dist += diff * diff;
        }
        nearest.push_back({std::sqrt(dist), c.severity});
    }
    std::sort(nearest.begin(), nearest.end());
    std::map<std::string, int> severity_votes;
    for (int i = 0; i < 3; ++i) {
        severity_votes[nearest[i].second] += 1;
    }
    std::string severity = "moderate";
    if (severity_votes["critical"] >= severity_votes[severity]) {
        severity = "critical";
    }
    if (severity_votes["high"] > severity_votes[severity]) {
        severity = "high";
    }
    out << "2. k-NN severity match -> " << severity << "\n";

    const bool lactate_high = true;
    const double icu_risk = (syndrome == "respiratory" ? 0.32 : 0.18) + (severity == "critical" ? 0.45 : 0.2) + (lactate_high ? 0.2 : 0.0);
    out << "3. Bayesian-style ICU risk -> " << icu_risk << "\n";

    std::string disposition = "standard_triage";
    if (icu_risk > 0.75 || patient[2] < 88) {
        disposition = "icu_review_now";
    } else if (severity == "high") {
        disposition = "doctor_review_urgent";
    }
    out << "4. Expert triage rules -> " << disposition << "\n";
    out << "Why this mix works: text symptoms give an early syndrome guess, nearest cases estimate severity, risk aggregation estimates deterioration, and rules keep escalation safe.\n";
}

void run_rts_game_bot_stack(std::ostream& out) {
    out << "Scenario: an RTS bot chooses a macro strategy, evaluates attack plans, and paths units around terrain.\n";
    out << "Methods mixed: Q-learning policy table + MCTS-style rollout evaluation + A* pathfinding.\n";

    const std::array<std::array<std::string, 3>, 3> macro_policy{{
        {{"build_workers", "build_workers", "defend"}},
        {{"expand", "tech_up", "defend"}},
        {{"harass", "timing_attack", "all_in_defend"}}
    }};
    const int economy_state = 1;
    const int threat_state = 2;
    const std::string macro_action = macro_policy[economy_state][threat_state];
    out << "1. Q-learning style macro choice -> " << macro_action << "\n";

    struct Plan {
        std::string name;
        double base;
    };
    const std::vector<Plan> plans = {{"front_attack", 0.55}, {"drop_harass", 0.62}, {"defensive_expand", 0.48}};
    std::uniform_real_distribution<double> rollout_noise(-0.12, 0.12);
    std::string best_plan;
    double best_value = -1e18;
    out << "2. MCTS-style rollout estimates:\n";
    for (const auto& plan : plans) {
        double total = 0.0;
        for (int i = 0; i < 40; ++i) {
            total += plan.base + rollout_noise(rng());
        }
        const double value = total / 40.0;
        out << "  " << plan.name << " -> rollout_value=" << value << "\n";
        if (value > best_value) {
            best_value = value;
            best_plan = plan.name;
        }
    }

    const std::vector<std::string> grid = {
        "S.......",
        ".##.#...",
        "...#....",
        "#..#....",
        "....#..G"
    };
    const auto path = astar_path(grid, {0, 0}, {4, 7});
    out << "3. A* squad path for " << best_plan << ":\n";
    out << "  path_length=" << (path.empty() ? 0 : static_cast<int>(path.size()) - 1) << "\n";
    for (const auto& p : path) {
        out << "  -> [" << p.r << ", " << p.c << "]\n";
    }
    out << "Why this mix works: the policy chooses high-level economy behavior, rollouts compare tactical plans, and A* gives reliable low-level movement.\n";
}

void run_recommendation_rag_stack(std::ostream& out) {
    out << "Scenario: a recommendation system retrieves semantically relevant items, scores click likelihood, and assembles a small ranked slate.\n";
    out << "Methods mixed: k-means style user segmentation + vector search + logistic scoring + beam-style slate selection.\n";

    const std::vector<std::pair<std::string, std::vector<double>>> centroids = {
        {"budget_reader", {0.85, 0.10, 0.20}},
        {"power_buyer", {0.20, 0.90, 0.55}},
        {"creator", {0.35, 0.55, 0.95}}
    };
    const std::vector<double> user{0.25, 0.82, 0.50};
    std::string segment = centroids.front().first;
    double best_dist = 1e18;
    for (const auto& [label, centroid] : centroids) {
        double dist = 0.0;
        for (std::size_t i = 0; i < centroid.size(); ++i) {
            const double diff = user[i] - centroid[i];
            dist += diff * diff;
        }
        if (dist < best_dist) {
            best_dist = dist;
            segment = label;
        }
    }
    out << "1. k-means style user segment -> " << segment << "\n";

    struct Item {
        std::string name;
        std::vector<double> emb;
        double price_score;
        double freshness;
    };
    const std::vector<Item> items = {
        {"gaming_laptop", {0.22, 0.95, 0.48}, 0.40, 0.80},
        {"creator_tablet", {0.30, 0.58, 0.96}, 0.55, 0.65},
        {"budget_mouse", {0.90, 0.15, 0.18}, 0.92, 0.70},
        {"ultrawide_monitor", {0.18, 0.88, 0.60}, 0.45, 0.90}
    };
    std::vector<std::tuple<double, std::string, double, double>> retrieval;
    for (const auto& item : items) {
        retrieval.push_back({cosine_similarity(user, item.emb), item.name, item.price_score, item.freshness});
    }
    std::sort(retrieval.begin(), retrieval.end(), std::greater<>());
    out << "2. Vector retrieval candidates:\n";
    for (const auto& [sim, name, price, fresh] : retrieval) {
        out << "  " << name << " -> similarity=" << sim << "\n";
    }

    struct Candidate {
        std::string name;
        double click_prob;
    };
    std::vector<Candidate> scored;
    for (const auto& [sim, name, price, fresh] : retrieval) {
        const double click_prob = sigmoid_local(-1.0 + 2.6 * sim + 0.8 * fresh + 0.4 * price);
        scored.push_back({name, click_prob});
    }
    out << "3. Logistic click scores:\n";
    for (const auto& candidate : scored) {
        out << "  " << candidate.name << " -> click_prob=" << candidate.click_prob << "\n";
    }

    struct Slate {
        std::vector<std::string> items;
        double score;
    };
    std::vector<Slate> beams = {{{}, 0.0}};
    for (int step = 0; step < 2; ++step) {
        std::vector<Slate> expanded;
        for (const auto& beam : beams) {
            for (const auto& candidate : scored) {
                if (std::find(beam.items.begin(), beam.items.end(), candidate.name) != beam.items.end()) {
                    continue;
                }
                Slate next = beam;
                next.items.push_back(candidate.name);
                next.score += candidate.click_prob;
                if (!beam.items.empty()) {
                    next.score -= 0.05;
                }
                expanded.push_back(next);
            }
        }
        std::sort(expanded.begin(), expanded.end(), [](const Slate& a, const Slate& b) {
            return a.score > b.score;
        });
        if (expanded.size() > 3) {
            expanded.resize(3);
        }
        beams = expanded;
    }
    out << "4. Beam-style recommendation slate:\n";
    for (const auto& beam : beams) {
        out << "  " << format_string_vector(beam.items) << " score=" << beam.score << "\n";
    }
    out << "Why this mix works: segmentation personalizes coarse behavior, retrieval narrows candidates semantically, click scoring ranks them, and beam search builds a slate instead of a single item.\n";
}

}  // namespace

std::vector<Demo> get_applied_case_study_demos() {
    return {
        {"robotics_stack", "Applied Case: Warehouse Robotics Stack", "expert",
         "A mixed real-world robotics workflow using state estimation, path planning, and soft control.",
         "Warehouse robots, delivery bots, or AGVs moving through semi-structured indoor spaces.",
         "You need multiple AI layers together: noisy sensing, planning through obstacles, and stable actuation.", run_robotics_stack},
        {"autonomous_driving_stack", "Applied Case: Autonomous Driving Assistant", "expert",
         "A driving-assistance pipeline that mixes tracking, risk prediction, planning, and safety rules.",
         "Highway driver assistance, adaptive cruise control, or collision-warning systems.",
         "You need perception smoothing, short-horizon planning, and non-negotiable safety overrides.", run_autonomous_driving_stack},
        {"adaptive_game_graphics", "Applied Case: Adaptive Game Graphics", "advanced",
         "An auto-tuning graphics system that profiles hardware and adjusts quality online.",
         "PC games, handheld games, or cloud gaming clients that must keep stable FPS.", 
         "You need to trade visual quality against frame rate and thermals in real time.", run_adaptive_game_graphics},
        {"support_ai_stack", "Applied Case: Support AI Stack", "advanced",
         "A support workflow combining text classification, semantic retrieval, and explicit routing logic.",
         "Customer support desks, help centers, or internal IT triage bots.",
         "You need fast ticket understanding plus deterministic escalation rules.", run_support_ai_stack},
        {"smart_factory_stack", "Applied Case: Smart Factory Monitoring", "advanced",
         "A production-monitoring stack for defect prediction and line intervention.",
         "Manufacturing cells, predictive maintenance, or industrial quality control.",
         "You need anomaly compression, fast risk scoring, and clear operating rules.", run_smart_factory_stack},
        {"trading_risk_stack", "Applied Case: Trading Risk Monitor", "expert",
         "A small trading/risk pipeline that mixes regime forecasting, return prediction, and guardrails.",
         "Algorithmic trading desks, treasury monitoring, or portfolio risk systems.",
         "You need both predictive signals and hard risk limits before sizing exposure.", run_trading_risk_stack},
        {"hospital_triage_stack", "Applied Case: Hospital Triage Assistant", "expert",
         "A triage workflow that mixes symptom text, nearest-case severity, and escalation logic.",
         "Emergency departments, telemedicine triage, or urgent-care intake.",
         "You need quick syndrome estimation, severity matching, and deterministic escalation.", run_hospital_triage_stack},
        {"rts_game_bot_stack", "Applied Case: RTS Game Bot", "expert",
         "A strategy-game bot combining macro policy, rollout evaluation, and tactical pathing.",
         "RTS bots, squad AI, or strategy-game assistants.",
         "You need high-level policy, tactical planning, and reliable movement in one loop.", run_rts_game_bot_stack},
        {"recommendation_rag_stack", "Applied Case: Recommendation + RAG Stack", "expert",
         "A recommender pipeline combining retrieval, scoring, and small-slate construction.",
         "E-commerce recommendation, content feeds, or retrieval-augmented assistants.",
         "You need semantic retrieval plus ranked multi-item output rather than a single best item.", run_recommendation_rag_stack}
    };
}
