# AI Methods Playground

This project is a zero-dependency C++ learning playground that implements a curated set of important AI methods used across real software systems.

It is not a claim to cover literally every AI technique ever invented. The goal is practical breadth:

- symbolic reasoning
- search and game planning
- probabilistic inference
- classical machine learning
- neural networks
- reinforcement learning
- population-based optimization
- sequence modeling techniques used in modern LLM-style systems
- additional statistical, optimization, and systems-oriented AI tutorials

## Included Methods

### Symbolic and Search

- `expert_system`: Forward chaining rule engine
- `a_star`: Heuristic path finding
- `minimax`: Adversarial search with alpha-beta pruning

### Classical Machine Learning

- `linear_regression`: Gradient descent for continuous prediction
- `logistic_regression`: Binary classification with sigmoid + cross-entropy
- `kmeans`: Unsupervised clustering
- `naive_bayes`: Probabilistic text classification
- `mlp_xor`: Small neural network trained with backpropagation

### Advanced and Sequential AI

- `hmm_viterbi`: Hidden Markov Model decoding
- `q_learning`: Reinforcement learning with temporal-difference updates
- `genetic_algorithm`: Evolutionary optimization
- `mcts`: Monte Carlo Tree Search
- `self_attention`: Core transformer attention mechanism
- `beam_search`: Sequence decoding strategy used in language systems

### Additional Tutorials

- `decision_tree`: Recursive classification tree with Gini impurity
- `knn`: Instance-based classification with nearest neighbors
- `pca`: Principal component analysis with covariance + power iteration
- `svm`: Linear support vector machine with hinge-loss updates
- `markov_chain`: State transition modeling and steady-state intuition
- `bayesian_network`: Exact inference in a small probabilistic graph
- `simulated_annealing`: Temperature-based optimization
- `csp_backtracking`: Constraint satisfaction with recursive search
- `fuzzy_logic`: Rule-based approximate reasoning with memberships
- `kalman_filter`: Recursive noisy-signal estimation
- `vector_search`: Embedding similarity retrieval with cosine distance
- `bpe_tokenizer`: Byte Pair Encoding style subword merging

### Applied Case Studies

- `robotics_stack`: Kalman filtering + A* + fuzzy control for a mobile robot
- `autonomous_driving_stack`: Tracking + risk scoring + maneuver planning for a driving assistant
- `adaptive_game_graphics`: Device profiling + FPS prediction + policy-based quality tuning
- `support_ai_stack`: Ticket classification + semantic retrieval + rule-based routing
- `smart_factory_stack`: Sensor compression + defect scoring + production-line rules
- `trading_risk_stack`: Regime forecasting + return prediction + exposure control
- `hospital_triage_stack`: Symptom understanding + severity matching + ICU escalation
- `rts_game_bot_stack`: Macro policy + rollout planning + unit pathing
- `recommendation_rag_stack`: User segmentation + semantic retrieval + ranked slate building

### Security Learning Track

- `ai_security_path`: a staged AI security roadmap from basic to expert
- `ai_security_cases`: applied AI security case studies
- `secure_rag_demo`: a secure retrieval-augmented generation demo
- `prompt_injection_lab`: a prompt injection attack/defense lab
- `ai_red_team_checklist`: an AI red-team checklist mode
- [AI_SECURITY_LEARNING_CURVE.md](/Users/thenkooksiong/ai-code-learning/AI_SECURITY_LEARNING_CURVE.md): written guide for the same path
- [AI_RED_TEAM_CHECKLIST.md](/Users/thenkooksiong/ai-code-learning/AI_RED_TEAM_CHECKLIST.md): standalone release checklist

## Build

```bash
make
```

## Other Language Ports

### Python

Run the standard-library Python port:

```bash
python3 python/ai_playground.py list
python3 python/ai_playground.py all
python3 python/ai_playground.py recommendation_rag_stack
```

For a focused learning lab covering Python logic, ML basics, LLM APIs, RAG, and agents:

```bash
python3 python/ai_learning_lab.py list
python3 python/ai_learning_lab.py all
python3 python/ai_learning_lab.py python_logic ml_basics
python3 python/ai_learning_lab.py llm_api rag_pipeline agent_loop
python3 -m py_compile python/ai_learning_lab.py
```

### TypeScript

Run the TypeScript port after installing Node.js and the TypeScript compiler:

```bash
cd typescript
rm -rf node_modules package-lock.json
npm install
npm run build
npm run list
npm run all
```

## Practical API

A domain-organized Python API layer is available in [practical_api/README.md](/Users/thenkooksiong/ai-code-learning/practical_api/README.md).

It is grouped by real-life system type:

- `practical_api/robotics.py`: robotics and warehouse APIs
- `practical_api/autonomous_driving.py`: driver-assistance and autonomous-driving APIs
- `practical_api/software_application.py`: software product, support, recommendation, and graphics APIs
- `practical_api/operations_and_strategy.py`: factory, trading, hospital, and game-strategy APIs
- `practical_api/security.py`: secure RAG, prompt injection, and AI security APIs
- `practical_api/fintech_payments.py`: credit, fraud, payments, and trading APIs
- `practical_api/healthcare.py`: clinical triage, ICU, treatment, and bed APIs
- `practical_api/manufacturing_supply_chain.py`: quality, maintenance, balancing, and inventory APIs
- `practical_api/cybersecurity_soc.py`: SOC triage, response, and agent audit APIs
- `practical_api/education_adaptive.py`: adaptive learning and tutor APIs
- `practical_api/ecommerce_ads.py`: ranking, pricing, warehouse, return, and ads APIs
- `practical_api/game_ai_npc.py`: NPC, quest, strategy, and loot APIs

Run:

```bash
python3 -m practical_api.server --self-test
python3 -m practical_api.server 8080
```

Open the browser UI at:

```text
http://127.0.0.1:8080/
```

The UI includes:

- field/category navigation
- focused vs stack vs reference route tabs
- per-field dashboard summaries
- route search
- per-endpoint example payload presets
- JSON payload editor
- saved scenario library
- scenario pack export/import
- response viewer
- numeric response summary cards/charts
- request history and compare mode
- method coverage panel

Example endpoints:

- `GET /api/routes`
- `GET /api/method-coverage`
- `POST /api/robotics/warehouse-stack`
- `POST /api/robotics/fleet-assign`
- `POST /api/robotics/mission-planner`
- `POST /api/driving/autonomous-stack`
- `POST /api/driving/parking-plan`
- `POST /api/driving/eco-speed-policy`
- `POST /api/software/graphics/adaptive-stack`
- `POST /api/software/support/stack`
- `POST /api/software/recommendation-rag-stack`
- `POST /api/software/fraud/screen`
- `POST /api/software/rag/answer-plan`
- `POST /api/operations/factory/stack`
- `POST /api/operations/trading/stack`
- `POST /api/operations/hospital/triage-stack`
- `POST /api/operations/game/rts-stack`
- `POST /api/operations/supply-chain/plan`
- `POST /api/operations/workforce/plan`
- `POST /api/security/data-leak/check`
- `POST /api/security/model-release/gate`
- `POST /api/fintech/credit-score`
- `POST /api/healthcare/triage-score`
- `POST /api/manufacturing/defect-cluster`
- `POST /api/cybersecurity/phishing-triage`
- `POST /api/education/student-mastery`
- `POST /api/ecommerce/product-rank`
- `POST /api/game/npc-behavior`

## Run

List all demos:

```bash
./ai_playground list
```

Run everything:

```bash
./ai_playground all
```

Run one method:

```bash
./ai_playground self_attention
./ai_playground q_learning
./ai_playground minimax
```

## Learning Strategy

Each demo prints:

1. What the method is
2. Why it matters
3. A real-life case where it fits well
4. A quick rule for when to choose it
5. The core mechanics or math
6. A small deterministic example

The code is intentionally compact and educational rather than production-optimized.
