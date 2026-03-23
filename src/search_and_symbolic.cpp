#include "demos.h"

#include <array>
#include <limits>
#include <queue>
#include <set>

namespace {

void run_expert_system(std::ostream& out) {
    out << "What it is: a symbolic AI method that stores knowledge as IF-THEN rules.\n";
    out << "Why it matters: early AI systems for diagnosis, troubleshooting, and decision support used rule engines heavily.\n";
    out << "Core idea: repeatedly apply rules whose conditions are satisfied until no new facts can be derived.\n";

    std::set<std::string> facts = {
        "customer_reports_slow_app",
        "cpu_usage_high",
        "database_queries_spiking"
    };

    struct Rule {
        std::vector<std::string> conditions;
        std::string conclusion;
        std::string explanation;
    };

    const std::vector<Rule> rules = {
        {{"cpu_usage_high", "database_queries_spiking"}, "database_under_pressure", "High CPU plus query spikes implies the database is overloaded."},
        {{"database_under_pressure", "customer_reports_slow_app"}, "backend_bottleneck", "If users feel slowness and the database is stressed, the bottleneck is likely backend-side."},
        {{"backend_bottleneck"}, "recommend_query_optimization", "The system recommends indexing, caching, or query tuning."}
    };

    bool added = true;
    while (added) {
        added = false;
        for (const auto& rule : rules) {
            const bool fires = std::all_of(rule.conditions.begin(), rule.conditions.end(), [&](const std::string& fact) {
                return facts.count(fact) > 0;
            });
            if (fires && facts.insert(rule.conclusion).second) {
                out << "Rule fired: " << rule.explanation << "\n";
                out << "  New fact: " << rule.conclusion << "\n";
                added = true;
            }
        }
    }

    out << "Final fact set: ";
    for (const auto& fact : facts) {
        out << fact << " ";
    }
    out << "\n";
}

struct Cell {
    int x;
    int y;
};

int manhattan(const Cell& a, const Cell& b) {
    return std::abs(a.x - b.x) + std::abs(a.y - b.y);
}

void run_a_star(std::ostream& out) {
    out << "What it is: A* is a best-first graph search algorithm.\n";
    out << "Why it matters: route planning, robotics, game AI, and task planning use it when they need shortest paths quickly.\n";
    out << "Core idea: score each state with f(n) = g(n) + h(n), where g is cost so far and h is a heuristic estimate to goal.\n";

    const std::vector<std::string> grid = {
        "S...#",
        ".##.#",
        ".#...",
        ".#.#.",
        "...#G"
    };
    const int rows = static_cast<int>(grid.size());
    const int cols = static_cast<int>(grid[0].size());

    Cell start{0, 0};
    Cell goal{4, 4};

    struct Node {
        int x;
        int y;
        int g;
        int f;
    };
    struct Compare {
        bool operator()(const Node& a, const Node& b) const {
            return a.f > b.f;
        }
    };

    std::priority_queue<Node, std::vector<Node>, Compare> frontier;
    std::vector<std::vector<int>> best_g(rows, std::vector<int>(cols, std::numeric_limits<int>::max()));
    std::vector<std::vector<Cell>> parent(rows, std::vector<Cell>(cols, Cell{-1, -1}));
    frontier.push({start.x, start.y, 0, manhattan(start, goal)});
    best_g[start.x][start.y] = 0;

    const std::array<Cell, 4> directions{{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}};
    int expanded = 0;

    while (!frontier.empty()) {
        const Node current = frontier.top();
        frontier.pop();
        if (current.g != best_g[current.x][current.y]) {
            continue;
        }
        ++expanded;
        if (current.x == goal.x && current.y == goal.y) {
            break;
        }
        for (const auto& delta : directions) {
            const int nx = current.x + delta.x;
            const int ny = current.y + delta.y;
            if (nx < 0 || ny < 0 || nx >= rows || ny >= cols || grid[nx][ny] == '#') {
                continue;
            }
            const int next_g = current.g + 1;
            if (next_g < best_g[nx][ny]) {
                best_g[nx][ny] = next_g;
                parent[nx][ny] = {current.x, current.y};
                frontier.push({nx, ny, next_g, next_g + manhattan({nx, ny}, goal)});
            }
        }
    }

    std::vector<std::string> path_grid = grid;
    Cell cursor = goal;
    int path_length = 0;
    while (!(cursor.x == start.x && cursor.y == start.y) && cursor.x != -1) {
        Cell prev = parent[cursor.x][cursor.y];
        if (prev.x == -1) {
            break;
        }
        if (!(cursor.x == goal.x && cursor.y == goal.y)) {
            path_grid[cursor.x][cursor.y] = '*';
        }
        cursor = prev;
        ++path_length;
    }

    out << "Expanded nodes: " << expanded << "\n";
    out << "Path length: " << path_length << "\n";
    out << "Grid with recovered path:\n";
    for (const auto& row : path_grid) {
        out << "  " << row << "\n";
    }
}

char winner(const std::string& board) {
    static const int lines[8][3] = {
        {0, 1, 2}, {3, 4, 5}, {6, 7, 8},
        {0, 3, 6}, {1, 4, 7}, {2, 5, 8},
        {0, 4, 8}, {2, 4, 6}
    };
    for (const auto& line : lines) {
        if (board[line[0]] != '.' &&
            board[line[0]] == board[line[1]] &&
            board[line[1]] == board[line[2]]) {
            return board[line[0]];
        }
    }
    return '.';
}

int minimax_plain(const std::string& board, char player, int& nodes) {
    ++nodes;
    const char win = winner(board);
    if (win == 'X') {
        return 1;
    }
    if (win == 'O') {
        return -1;
    }
    if (board.find('.') == std::string::npos) {
        return 0;
    }

    int best = (player == 'X') ? -2 : 2;
    for (int i = 0; i < 9; ++i) {
        if (board[i] != '.') {
            continue;
        }
        std::string next = board;
        next[i] = player;
        const int score = minimax_plain(next, player == 'X' ? 'O' : 'X', nodes);
        if (player == 'X') {
            best = std::max(best, score);
        } else {
            best = std::min(best, score);
        }
    }
    return best;
}

int minimax_alpha_beta(const std::string& board, char player, int alpha, int beta, int& nodes) {
    ++nodes;
    const char win = winner(board);
    if (win == 'X') {
        return 1;
    }
    if (win == 'O') {
        return -1;
    }
    if (board.find('.') == std::string::npos) {
        return 0;
    }

    if (player == 'X') {
        int best = -2;
        for (int i = 0; i < 9; ++i) {
            if (board[i] != '.') {
                continue;
            }
            std::string next = board;
            next[i] = player;
            best = std::max(best, minimax_alpha_beta(next, 'O', alpha, beta, nodes));
            alpha = std::max(alpha, best);
            if (beta <= alpha) {
                break;
            }
        }
        return best;
    }

    int best = 2;
    for (int i = 0; i < 9; ++i) {
        if (board[i] != '.') {
            continue;
        }
        std::string next = board;
        next[i] = player;
        best = std::min(best, minimax_alpha_beta(next, 'X', alpha, beta, nodes));
        beta = std::min(beta, best);
        if (beta <= alpha) {
            break;
        }
    }
    return best;
}

void print_board(std::ostream& out, const std::string& board) {
    for (int row = 0; row < 3; ++row) {
        out << "  ";
        for (int col = 0; col < 3; ++col) {
            const int idx = row * 3 + col;
            out << (board[idx] == '.' ? static_cast<char>('0' + idx) : board[idx]) << " ";
        }
        out << "\n";
    }
}

void run_minimax(std::ostream& out) {
    out << "What it is: minimax solves two-player zero-sum games by assuming optimal play from both sides.\n";
    out << "Why it matters: board game engines, tactical planners, and adversarial reasoning systems rely on this family of methods.\n";
    out << "Core idea: maximize your score on your turn, minimize it on the opponent's turn, and prune hopeless branches with alpha-beta.\n";

    const std::string board = "XOXOX...O";
    out << "Board state for player X:\n";
    print_board(out, board);

    int plain_nodes = 0;
    int ab_nodes = 0;
    const int plain_score = minimax_plain(board, 'X', plain_nodes);

    int best_move = -1;
    int best_score = -2;
    for (int i = 0; i < 9; ++i) {
        if (board[i] != '.') {
            continue;
        }
        std::string next = board;
        next[i] = 'X';
        const int score = minimax_alpha_beta(next, 'O', -2, 2, ab_nodes);
        if (score > best_score) {
            best_score = score;
            best_move = i;
        }
    }

    out << "Plain minimax root score: " << plain_score << "\n";
    out << "Best move for X: cell " << best_move << "\n";
    out << "Nodes explored without pruning: " << plain_nodes << "\n";
    out << "Nodes explored with alpha-beta: " << ab_nodes << "\n";
}

}  // namespace

std::vector<Demo> get_symbolic_and_search_demos() {
    return {
        {"expert_system", "Forward Chaining Expert System", "essential", "Symbolic AI with IF-THEN rules and inference over facts.",
         "IT support troubleshooting, medical triage checklists, or compliance decision flows.",
         "The rules are explicit, stable, and need to stay auditable instead of being learned from large data.", run_expert_system},
        {"a_star", "A* Search", "essential", "Heuristic search that combines path cost with an informed estimate.",
         "Warehouse robot navigation, GPS route planning, or game character pathfinding.",
         "You know the search graph and can design a reasonable heuristic toward the goal.", run_a_star},
        {"minimax", "Minimax with Alpha-Beta", "advanced", "Adversarial search for turn-based games.",
         "Chess-like game AI, tactical board-game assistants, or any opponent-aware planner.",
         "Another agent is actively trying to reduce your reward and the environment is mostly deterministic.", run_minimax}
    };
}
