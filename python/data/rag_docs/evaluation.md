# Evaluation Basics

A good AI feature is not finished when the first demo works. You need repeatable evaluation datasets, task-specific metrics, and failure case review.

For RAG, evaluate retrieval separately from generation. A weak retriever often looks like a weak model even when the generation step is fine.

For agents, track tool success rate, total steps, cost, latency, and how often human approval was required.
