# Practical AI API

This is a domain-organized Python API layer that turns the learning project into practical endpoints.

## Structure

- `robotics.py`: robotics and warehouse APIs
- `autonomous_driving.py`: driving-assistance APIs
- `software_application.py`: software/app product APIs
- `operations_and_strategy.py`: factory, trading, scheduling, and game APIs
- `security.py`: secure RAG, prompt injection, and AI security APIs
- `fintech_payments.py`: credit, fraud, routing, and trading APIs
- `healthcare.py`: triage, ICU, treatment, and bed-management APIs
- `manufacturing_supply_chain.py`: quality, maintenance, line balance, and inventory APIs
- `cybersecurity_soc.py`: phishing, incident priority, response, and agent-audit APIs
- `education_adaptive.py`: mastery, lesson recommendation, dropout, and tutor-guard APIs
- `ecommerce_ads.py`: ranking, pricing, warehouse, return-fraud, and ad APIs
- `game_ai_npc.py`: NPC, quest, squad, enemy-strategy, and loot APIs
- `server.py`: HTTP server and route registry

Each file contains both:
- single-method APIs
- mixed real-life stack APIs

## Run

From the repository root:

```bash
python3 -m practical_api.server --self-test
python3 -m practical_api.server 8080
```

Then open the browser UI:

```text
http://127.0.0.1:8080/
```

The browser UI lets you:

- browse endpoints by field
- switch between focused routes, stack routes, and reference routes
- see a dashboard for the currently filtered field
- search routes and methods
- load per-endpoint example payload presets
- edit JSON payloads
- save and reload named scenarios per endpoint
- export and import scenario packs as JSON
- run endpoints directly
- inspect responses and method coverage
- view numeric response summaries as mini charts and sparklines
- review request history per route
- compare the current response against a previous run

## Useful Endpoints

- `GET /api/routes`
- `GET /api/method-coverage`

### Robotics

- `POST /api/robotics/localize`
- `POST /api/robotics/plan-path`
- `POST /api/robotics/control-speed`
- `POST /api/robotics/task-clusters`
- `POST /api/robotics/evolve-route`
- `POST /api/robotics/diagnose`
- `POST /api/robotics/warehouse-stack`
- `POST /api/robotics/fleet-assign`
- `POST /api/robotics/collision-watch`
- `POST /api/robotics/mission-planner`

### Autonomous Driving

- `POST /api/driving/track-lead`
- `POST /api/driving/collision-risk`
- `POST /api/driving/intent-state`
- `POST /api/driving/maneuver-plan`
- `POST /api/driving/route`
- `POST /api/driving/object-margin`
- `POST /api/driving/safety-override`
- `POST /api/driving/autonomous-stack`
- `POST /api/driving/lane-merge-check`
- `POST /api/driving/parking-plan`
- `POST /api/driving/road-behavior-forecast`
- `POST /api/driving/eco-speed-policy`

### Software / Application

- `POST /api/software/support/classify`
- `POST /api/software/retrieve`
- `POST /api/software/recommend/slate`
- `POST /api/software/graphics/auto-tune`
- `POST /api/software/access/risk`
- `POST /api/software/attention/context`
- `POST /api/software/tokenize/bpe`
- `POST /api/software/nonlinear-score`
- `POST /api/software/graphics/adaptive-stack`
- `POST /api/software/support/stack`
- `POST /api/software/recommendation-rag-stack`
- `POST /api/software/fraud/screen`
- `POST /api/software/rag/answer-plan`
- `POST /api/software/content/personalize`
- `POST /api/software/session/anomaly`

### Operations / Strategy

- `POST /api/operations/factory/monitor`
- `POST /api/operations/trading/risk`
- `POST /api/operations/schedule/anneal`
- `POST /api/operations/schedule/csp`
- `POST /api/operations/game/macro`
- `POST /api/operations/game/rollout`
- `POST /api/operations/game/path`
- `POST /api/operations/game/minimax-move`
- `POST /api/operations/factory/stack`
- `POST /api/operations/trading/stack`
- `POST /api/operations/hospital/triage-stack`
- `POST /api/operations/game/rts-stack`
- `POST /api/operations/maintenance/window`
- `POST /api/operations/supply-chain/plan`
- `POST /api/operations/trading/hedge-plan`
- `POST /api/operations/workforce/plan`

### Security

- `POST /api/security/rag/guard`
- `POST /api/security/prompt-injection/check`
- `GET /api/security/red-team-checklist`
- `GET /api/security/learning-path`
- `GET /api/security/case-studies`
- `POST /api/security/data-leak/check`
- `POST /api/security/tool-policy/evaluate`
- `POST /api/security/agent-boundary/audit`
- `POST /api/security/model-release/gate`

### Fintech / Payments

- `POST /api/fintech/credit-score`
- `POST /api/fintech/fraud-triage`
- `POST /api/fintech/portfolio-rebalance`
- `POST /api/fintech/payment-route`
- `POST /api/fintech/trading-policy`

### Healthcare

- `POST /api/healthcare/triage-score`
- `POST /api/healthcare/icu-forecast`
- `POST /api/healthcare/treatment-plan`
- `POST /api/healthcare/bed-assignment`
- `POST /api/healthcare/radiology-prioritize`

### Manufacturing / Supply Chain

- `POST /api/manufacturing/defect-cluster`
- `POST /api/manufacturing/maintenance-forecast`
- `POST /api/manufacturing/line-balance`
- `POST /api/manufacturing/inventory-replenish`
- `POST /api/manufacturing/quality-root-cause`

### Cybersecurity / SOC

- `POST /api/cybersecurity/phishing-triage`
- `POST /api/cybersecurity/incident-priority`
- `POST /api/cybersecurity/lateral-movement-risk`
- `POST /api/cybersecurity/response-plan`
- `POST /api/cybersecurity/agent-guardrail-audit`

### Education / Adaptive Learning

- `POST /api/education/student-mastery`
- `POST /api/education/lesson-recommend`
- `POST /api/education/dropout-risk`
- `POST /api/education/exam-schedule`
- `POST /api/education/tutor-guard`

### E-commerce / Ads

- `POST /api/ecommerce/product-rank`
- `POST /api/ecommerce/dynamic-pricing`
- `POST /api/ecommerce/warehouse-pick-path`
- `POST /api/ecommerce/return-fraud`
- `POST /api/ecommerce/ad-budget`

### Game AI / NPC Systems

- `POST /api/game/npc-behavior`
- `POST /api/game/quest-director`
- `POST /api/game/squad-path`
- `POST /api/game/enemy-strategy`
- `POST /api/game/loot-personalization`

For the complete live inventory, run `GET /api/routes`.

## Example

```bash
curl -X POST http://127.0.0.1:8080/api/driving/collision-risk \
  -H "Content-Type: application/json" \
  -d '{"ego_speed":24,"lead_speed":18,"distance_estimate":23.8}'
```
