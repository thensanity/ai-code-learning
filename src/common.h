#ifndef AI_METHODS_COMMON_H
#define AI_METHODS_COMMON_H

#include <algorithm>
#include <cmath>
#include <cctype>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

struct Demo {
    std::string key;
    std::string title;
    std::string level;
    std::string summary;
    std::string real_world_case;
    std::string when_to_use;
    void (*run)(std::ostream&);
};

inline void print_header(std::ostream& out, const Demo& demo) {
    out << "\n============================================================\n";
    out << demo.title << " [" << demo.level << "]\n";
    out << "key: " << demo.key << "\n";
    out << demo.summary << "\n";
    out << "Real-life case: " << demo.real_world_case << "\n";
    out << "Use it when: " << demo.when_to_use << "\n";
    out << "============================================================\n";
}

inline void print_block(std::ostream& out, const std::string& heading) {
    out << "\n" << heading << "\n";
}

template <typename T>
inline std::string format_vector(const std::vector<T>& values, int precision = 3) {
    std::ostringstream oss;
    oss << "[";
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i > 0) {
            oss << ", ";
        }
        oss << std::fixed << std::setprecision(precision) << values[i];
    }
    oss << "]";
    return oss.str();
}

inline std::string format_string_vector(const std::vector<std::string>& values) {
    std::ostringstream oss;
    oss << "[";
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i > 0) {
            oss << ", ";
        }
        oss << values[i];
    }
    oss << "]";
    return oss.str();
}

inline std::string format_matrix(const std::vector<std::vector<double>>& matrix, int precision = 3) {
    std::ostringstream oss;
    for (const auto& row : matrix) {
        oss << "  " << format_vector(row, precision) << "\n";
    }
    return oss.str();
}

inline double sigmoid(double x) {
    if (x >= 0.0) {
        const double z = std::exp(-x);
        return 1.0 / (1.0 + z);
    }
    const double z = std::exp(x);
    return z / (1.0 + z);
}

inline std::vector<std::string> split_words(const std::string& text) {
    std::vector<std::string> words;
    std::string current;
    for (unsigned char ch : text) {
        if (std::isalpha(ch)) {
            current.push_back(static_cast<char>(std::tolower(ch)));
        } else if (!current.empty()) {
            words.push_back(current);
            current.clear();
        }
    }
    if (!current.empty()) {
        words.push_back(current);
    }
    return words;
}

inline std::mt19937& rng() {
    static std::mt19937 engine(42);
    return engine;
}

#endif
