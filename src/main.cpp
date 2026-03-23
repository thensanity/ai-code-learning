#include "demos.h"

#include <map>

namespace {

std::vector<Demo> build_catalog() {
    std::vector<Demo> demos;
    const auto symbolic = get_symbolic_and_search_demos();
    const auto ml = get_ml_foundation_demos();
    const auto advanced = get_advanced_ai_demos();
    const auto extended = get_extended_ai_demos();
    const auto case_studies = get_applied_case_study_demos();
    const auto security = get_security_learning_demos();
    demos.insert(demos.end(), symbolic.begin(), symbolic.end());
    demos.insert(demos.end(), ml.begin(), ml.end());
    demos.insert(demos.end(), advanced.begin(), advanced.end());
    demos.insert(demos.end(), extended.begin(), extended.end());
    demos.insert(demos.end(), case_studies.begin(), case_studies.end());
    demos.insert(demos.end(), security.begin(), security.end());
    return demos;
}

void print_intro(std::ostream& out, const std::vector<Demo>& demos) {
    out << "AI Methods Playground\n";
    out << "A curated, runnable set of representative AI techniques.\n";
    out << "Use: ./ai_playground list | all | <demo_key> [<demo_key> ...]\n\n";
    out << "Available demos:\n";
    for (const auto& demo : demos) {
        out << "  " << std::left << std::setw(20) << demo.key
            << " [" << demo.level << "] " << demo.title << "\n";
    }
}

void run_demo(const Demo& demo, std::ostream& out) {
    print_header(out, demo);
    demo.run(out);
}

}  // namespace

int main(int argc, char** argv) {
    const std::vector<Demo> demos = build_catalog();
    std::map<std::string, Demo> by_key;
    for (const auto& demo : demos) {
        by_key[demo.key] = demo;
    }

    if (argc <= 1 || std::string(argv[1]) == "list" || std::string(argv[1]) == "help") {
        print_intro(std::cout, demos);
        return 0;
    }

    if (std::string(argv[1]) == "all") {
        for (const auto& demo : demos) {
            run_demo(demo, std::cout);
        }
        return 0;
    }

    for (int i = 1; i < argc; ++i) {
        const std::string key = argv[i];
        const auto it = by_key.find(key);
        if (it == by_key.end()) {
            std::cerr << "Unknown demo: " << key << "\n\n";
            print_intro(std::cerr, demos);
            return 1;
        }
        run_demo(it->second, std::cout);
    }

    return 0;
}
