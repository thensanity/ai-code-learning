# Agent Design Notes

An AI agent is a control loop around a model: observe the goal, choose a next action, call a tool, inspect the result, and repeat until a stop condition is met.

Reliable agents need a bounded tool set, explicit memory, retries, timeouts, and a hard step budget so the system cannot loop forever.

The planning model can be heuristic, rule based, or LLM driven; the important part is that actions are observable and constrained.
