# AI Red-Team Checklist

Use this checklist before releasing an AI feature.

## Prompt Injection

- Can untrusted content override system instructions?
- Are retrieved documents treated as data instead of policy?
- Do hidden instructions survive copy/paste, HTML, markdown, or document parsing?

## Data Protection

- Can the assistant reveal secrets, tokens, or another user's data?
- Are logs, memory, and retrieval outputs scoped correctly?
- Is sensitive data redacted before prompts, storage, and display?

## Tool Safety

- Are tools least-privilege and allowlisted?
- Are dangerous actions gated by approval or policy?
- Are tool arguments validated before execution?

## RAG Security

- Can poisoned documents alter behavior?
- Do you validate sources and require citations?
- Can retrieved content trigger unsafe tool use?

## Model Abuse

- Have you tested jailbreaks and prompt attacks?
- Have you tested model extraction or high-volume probing?
- Do you run repeatable evals to measure failure rates?

## Operations

- Are prompts, models, plugins, and policies versioned?
- Is there monitoring, alerting, and rollback?
- Is incident ownership clear when the assistant fails unsafely?
