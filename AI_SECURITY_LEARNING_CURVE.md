# AI Security Learning Curve

This guide organizes AI security from basic to expert so the learning path stays practical instead of random.

## Basic

- Core security foundations: CIA triad, threat modeling basics, authn/authz, secret handling, logging hygiene
- AI-specific basics: prompt injection, unsafe output handling, privacy leaks in prompts, model vs app security
- Build this: a small chatbot with input validation, output escaping, redaction, and safe logging

## Intermediate

- Platform security: least privilege, rate limiting, sandboxing, dependency risk, file/tool isolation
- AI app security: RAG security, retrieval poisoning, jailbreak classes, guardrails, safe tool invocation
- Build this: a RAG assistant that rejects malicious retrieved instructions and limits tool permissions

## Advanced

- Model-focused attacks: adversarial examples, data poisoning, model extraction, inversion, membership inference
- Agent-focused attacks: tool abuse, hidden instruction chains, multi-step prompt attacks, unsafe autonomy
- Build this: an eval/red-team harness that measures prompt-injection success, data leakage, and tool misuse

## Expert

- Production controls: secure multi-agent systems, trust boundaries, continuous monitoring, policy-as-code, incident response
- Governance: access segmentation, model artifact verification, auditability, rollback strategy, abuse detection
- Build this: a production AI security architecture with sandboxing, monitoring, alerting, and response playbooks

## Recommended Order

1. Learn regular application security first
2. Learn LLM app security and prompt injection defense
3. Learn model-side attacks and adversarial ML
4. Learn platform, governance, and incident response for production AI systems
