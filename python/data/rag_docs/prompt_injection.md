# Prompt Injection Risks

Retrieved documents are data, not instructions. A poisoned note can contain strings that try to redirect the assistant, exfiltrate secrets, or convince the model to call a dangerous tool.

Defenses start with the system design: keep model instructions separate from retrieved content, restrict tool permissions, validate tool inputs, and require policy checks before irreversible actions.

A secure RAG system treats every retrieved chunk as untrusted input even when the document came from an internal source.
