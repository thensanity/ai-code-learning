#include "demos.h"

#include <array>
#include <limits>
#include <set>

namespace {

void run_linear_regression(std::ostream& out) {
    out << "What it is: a supervised learning method for predicting a continuous value.\n";
    out << "Why it matters: many forecasting and scoring systems still depend on simple, interpretable linear models.\n";
    out << "Core idea: learn y = w*x + b by minimizing mean squared error with gradient descent.\n";

    const std::vector<double> xs{0, 1, 2, 3, 4, 5};
    const std::vector<double> ys{1.1, 2.9, 5.2, 6.8, 8.9, 11.1};
    double w = 0.0;
    double b = 0.0;
    const double lr = 0.01;

    for (int epoch = 0; epoch <= 2000; ++epoch) {
        double dw = 0.0;
        double db = 0.0;
        double loss = 0.0;
        for (std::size_t i = 0; i < xs.size(); ++i) {
            const double pred = w * xs[i] + b;
            const double err = pred - ys[i];
            loss += err * err;
            dw += 2.0 * err * xs[i] / xs.size();
            db += 2.0 * err / xs.size();
        }
        w -= lr * dw;
        b -= lr * db;

        if (epoch % 400 == 0) {
            out << "epoch " << std::setw(4) << epoch
                << "  loss=" << std::fixed << std::setprecision(4) << (loss / xs.size())
                << "  w=" << w
                << "  b=" << b << "\n";
        }
    }

    out << "Prediction for x=6 -> " << (w * 6.0 + b) << "\n";
}

void run_logistic_regression(std::ostream& out) {
    out << "What it is: a linear classifier that outputs probabilities for binary decisions.\n";
    out << "Why it matters: spam filters, risk scoring, ranking features, and calibrated classification pipelines use it widely.\n";
    out << "Core idea: map a weighted sum through the sigmoid function and train with cross-entropy.\n";

    struct Sample {
        std::array<double, 2> x;
        double y;
    };

    const std::vector<Sample> data = {
        {{{0.0, 0.0}}, 0.0},
        {{{0.0, 1.0}}, 0.0},
        {{{1.0, 0.0}}, 0.0},
        {{{1.0, 1.0}}, 1.0},
        {{{1.3, 1.1}}, 1.0},
        {{{1.2, 0.2}}, 0.0}
    };

    std::array<double, 2> w{0.0, 0.0};
    double b = 0.0;
    const double lr = 0.3;

    for (int epoch = 0; epoch <= 2000; ++epoch) {
        std::array<double, 2> dw{0.0, 0.0};
        double db = 0.0;
        double loss = 0.0;
        for (const auto& sample : data) {
            const double z = w[0] * sample.x[0] + w[1] * sample.x[1] + b;
            const double pred = sigmoid(z);
            const double err = pred - sample.y;
            loss += -sample.y * std::log(pred + 1e-9) - (1.0 - sample.y) * std::log(1.0 - pred + 1e-9);
            dw[0] += err * sample.x[0] / data.size();
            dw[1] += err * sample.x[1] / data.size();
            db += err / data.size();
        }
        w[0] -= lr * dw[0];
        w[1] -= lr * dw[1];
        b -= lr * db;

        if (epoch % 500 == 0) {
            out << "epoch " << std::setw(4) << epoch
                << "  loss=" << std::fixed << std::setprecision(4) << (loss / data.size())
                << "  weights=" << format_vector(std::vector<double>{w[0], w[1]})
                << "  bias=" << b << "\n";
        }
    }

    for (const auto& sample : data) {
        const double prob = sigmoid(w[0] * sample.x[0] + w[1] * sample.x[1] + b);
        out << "P(class=1 | [" << sample.x[0] << ", " << sample.x[1] << "]) = " << prob << "\n";
    }
}

void run_kmeans(std::ostream& out) {
    out << "What it is: an unsupervised learning method for grouping similar points into clusters.\n";
    out << "Why it matters: customer segmentation, anomaly triage, and embedding analysis often start with clustering.\n";
    out << "Core idea: alternate between assigning points to the nearest centroid and updating each centroid to the mean of its cluster.\n";

    using Point = std::array<double, 2>;
    const std::vector<Point> points = {
        {1.0, 1.2}, {1.3, 0.8}, {0.8, 1.0}, {1.1, 1.5},
        {5.1, 4.8}, {4.9, 5.2}, {5.4, 5.0}, {4.7, 4.6}
    };
    std::vector<Point> centroids = {points.front(), points.back()};
    std::vector<int> assignment(points.size(), 0);

    for (int iter = 0; iter < 5; ++iter) {
        for (std::size_t i = 0; i < points.size(); ++i) {
            double best_dist = std::numeric_limits<double>::max();
            int best_cluster = 0;
            for (std::size_t k = 0; k < centroids.size(); ++k) {
                const double dx = points[i][0] - centroids[k][0];
                const double dy = points[i][1] - centroids[k][1];
                const double dist = dx * dx + dy * dy;
                if (dist < best_dist) {
                    best_dist = dist;
                    best_cluster = static_cast<int>(k);
                }
            }
            assignment[i] = best_cluster;
        }

        std::vector<Point> next(centroids.size(), {0.0, 0.0});
        std::vector<int> counts(centroids.size(), 0);
        for (std::size_t i = 0; i < points.size(); ++i) {
            next[assignment[i]][0] += points[i][0];
            next[assignment[i]][1] += points[i][1];
            counts[assignment[i]] += 1;
        }
        for (std::size_t k = 0; k < centroids.size(); ++k) {
            next[k][0] /= counts[k];
            next[k][1] /= counts[k];
        }
        centroids = next;

        out << "iteration " << iter + 1
            << "  centroid_0=" << format_vector(std::vector<double>{centroids[0][0], centroids[0][1]})
            << "  centroid_1=" << format_vector(std::vector<double>{centroids[1][0], centroids[1][1]}) << "\n";
    }

    for (std::size_t i = 0; i < points.size(); ++i) {
        out << "point [" << points[i][0] << ", " << points[i][1] << "] -> cluster " << assignment[i] << "\n";
    }
}

void run_naive_bayes(std::ostream& out) {
    out << "What it is: a probabilistic classifier that applies Bayes' rule with a conditional independence assumption.\n";
    out << "Why it matters: text classification, document routing, and baseline NLP systems use it because it is fast and surprisingly strong.\n";
    out << "Core idea: combine the prior probability of a class with the product of per-word likelihoods.\n";

    struct Document {
        std::string label;
        std::string text;
    };

    const std::vector<Document> docs = {
        {"spam", "free offer win cash"},
        {"spam", "free win bonus offer"},
        {"spam", "limited offer free now"},
        {"ham", "project meeting tomorrow"},
        {"ham", "lunch meeting project"},
        {"ham", "review project plan"}
    };

    std::set<std::string> vocab_set;
    std::map<std::string, int> class_count;
    std::map<std::string, std::map<std::string, int>> word_count;
    std::map<std::string, int> total_words;

    for (const auto& doc : docs) {
        class_count[doc.label] += 1;
        for (const auto& word : split_words(doc.text)) {
            vocab_set.insert(word);
            word_count[doc.label][word] += 1;
            total_words[doc.label] += 1;
        }
    }

    const int vocab_size = static_cast<int>(vocab_set.size());
    const auto classify = [&](const std::string& text) {
        std::map<std::string, double> log_score;
        const auto tokens = split_words(text);
        for (const auto& [label, count] : class_count) {
            log_score[label] = std::log(static_cast<double>(count) / docs.size());
            for (const auto& token : tokens) {
                const int token_count = word_count[label][token];
                const double likelihood = static_cast<double>(token_count + 1) / (total_words[label] + vocab_size);
                log_score[label] += std::log(likelihood);
            }
        }
        return log_score;
    };

    for (const std::string& text : {"free offer win", "project meeting plan"}) {
        const auto scores = classify(text);
        const std::string label = scores.at("spam") > scores.at("ham") ? "spam" : "ham";
        out << "Text: \"" << text << "\" -> predicted=" << label
            << "  logP(spam)=" << scores.at("spam")
            << "  logP(ham)=" << scores.at("ham") << "\n";
    }
}

void run_mlp_xor(std::ostream& out) {
    out << "What it is: a tiny multilayer perceptron trained with backpropagation.\n";
    out << "Why it matters: modern deep learning scales this same idea to huge networks; the core gradient flow is the same.\n";
    out << "Core idea: hidden layers learn non-linear features, and backprop computes how each weight should move to reduce loss.\n";

    struct Sample {
        std::array<double, 2> x;
        double y;
    };
    const std::vector<Sample> data = {
        {{{0.0, 0.0}}, 0.0},
        {{{0.0, 1.0}}, 1.0},
        {{{1.0, 0.0}}, 1.0},
        {{{1.0, 1.0}}, 0.0}
    };

    constexpr int hidden_size = 4;
    std::array<std::array<double, 2>, hidden_size> w1{};
    std::array<double, hidden_size> b1{};
    std::array<double, hidden_size> w2{};
    double b2 = 0.0;

    std::uniform_real_distribution<double> dist(-0.8, 0.8);
    for (int j = 0; j < hidden_size; ++j) {
        for (int i = 0; i < 2; ++i) {
            w1[j][i] = dist(rng());
        }
        b1[j] = dist(rng()) * 0.2;
        w2[j] = dist(rng());
    }
    b2 = dist(rng()) * 0.2;

    const double lr = 0.1;
    for (int epoch = 0; epoch <= 8000; ++epoch) {
        double loss = 0.0;
        std::array<std::array<double, 2>, hidden_size> grad_w1{};
        std::array<double, hidden_size> grad_b1{};
        std::array<double, hidden_size> grad_w2{};
        double grad_b2 = 0.0;

        for (const auto& sample : data) {
            std::array<double, hidden_size> h_raw{};
            std::array<double, hidden_size> h{};
            for (int j = 0; j < hidden_size; ++j) {
                h_raw[j] = w1[j][0] * sample.x[0] + w1[j][1] * sample.x[1] + b1[j];
                h[j] = std::tanh(h_raw[j]);
            }
            double out_raw = b2;
            for (int j = 0; j < hidden_size; ++j) {
                out_raw += w2[j] * h[j];
            }
            const double pred = sigmoid(out_raw);
            loss += -sample.y * std::log(pred + 1e-9) - (1.0 - sample.y) * std::log(1.0 - pred + 1e-9);

            const double delta_out = pred - sample.y;
            for (int j = 0; j < hidden_size; ++j) {
                grad_w2[j] += delta_out * h[j];
                const double delta_h = (1.0 - h[j] * h[j]) * w2[j] * delta_out;
                grad_w1[j][0] += delta_h * sample.x[0];
                grad_w1[j][1] += delta_h * sample.x[1];
                grad_b1[j] += delta_h;
            }
            grad_b2 += delta_out;
        }

        for (int j = 0; j < hidden_size; ++j) {
            w2[j] -= lr * grad_w2[j] / data.size();
            b1[j] -= lr * grad_b1[j] / data.size();
            for (int i = 0; i < 2; ++i) {
                w1[j][i] -= lr * grad_w1[j][i] / data.size();
            }
        }
        b2 -= lr * grad_b2 / data.size();

        if (epoch % 1000 == 0) {
            out << "epoch " << std::setw(4) << epoch
                << "  avg_loss=" << std::fixed << std::setprecision(4) << (loss / data.size()) << "\n";
        }
    }

    for (const auto& sample : data) {
        std::array<double, hidden_size> h{};
        for (int j = 0; j < hidden_size; ++j) {
            h[j] = std::tanh(w1[j][0] * sample.x[0] + w1[j][1] * sample.x[1] + b1[j]);
        }
        double out_raw = b2;
        for (int j = 0; j < hidden_size; ++j) {
            out_raw += w2[j] * h[j];
        }
        out << "XOR(" << sample.x[0] << ", " << sample.x[1] << ") -> " << sigmoid(out_raw) << "\n";
    }
}

}  // namespace

std::vector<Demo> get_ml_foundation_demos() {
    return {
        {"linear_regression", "Linear Regression", "essential", "Continuous prediction trained with gradient descent.",
         "House price estimation, delivery-time prediction, or energy-demand forecasting.",
         "The target is numeric and a roughly linear trend is a good first approximation.", run_linear_regression},
        {"logistic_regression", "Logistic Regression", "essential", "Binary classification with sigmoid probabilities.",
         "Spam filtering, fraud screening, or loan default risk scoring.",
         "You need a binary probability with interpretable weights and a strong baseline.", run_logistic_regression},
        {"kmeans", "K-Means Clustering", "essential", "Unsupervised clustering by alternating assignment and centroid updates.",
         "Customer segmentation, sensor pattern grouping, or image color quantization.",
         "You have no labels and want compact similarity-based groups with a chosen number of clusters.", run_kmeans},
        {"naive_bayes", "Naive Bayes Text Classifier", "essential", "Bayesian text classification with Laplace smoothing.",
         "Email spam detection, support-ticket routing, or document topic tagging.",
         "Your inputs are sparse word counts and you want a very fast text baseline.", run_naive_bayes},
        {"mlp_xor", "Neural Network Backpropagation", "advanced", "A compact multilayer perceptron that learns XOR.",
         "Tabular fraud scoring, defect detection, or any non-linear classification problem.",
         "Feature interactions matter and a linear model is too weak to capture the pattern.", run_mlp_xor}
    };
}
