# Python AI Methods Playground

This is a standard-library Python port of the C++ AI playground.

## Run

From the repository root:

```bash
python3 python/ai_playground.py list
python3 python/ai_playground.py all
python3 python/ai_playground.py self_attention
python3 python/ai_playground.py robotics_stack
python3 python/ai_playground.py ai_security_path
python3 python/ai_playground.py secure_rag_demo prompt_injection_lab
```

## Hands-On Learning Lab

This repository now also includes a focused Python learning lab for:

- Python logic
- ML basics
- LLM API usage
- RAG
- AI agents
- A dense line-by-line annotated study copy at `python/ai_learning_lab_annotated.py`
- A dense line-by-line annotated copy of the larger playground at `python/ai_playground_annotated.py`

Run it from the repository root:

```bash
python3 python/ai_learning_lab.py list
python3 python/ai_learning_lab.py python_logic
python3 python/ai_learning_lab.py ml_basics
python3 python/ai_learning_lab.py llm_api
python3 python/ai_learning_lab.py rag_pipeline
python3 python/ai_learning_lab.py agent_loop
python3 python/ai_learning_lab.py all
```

Python does not need compilation to run, but you can still byte-compile it to verify syntax:

```bash
python3 -m py_compile python/ai_learning_lab.py python/ai_playground.py
```

Optional live LLM API mode:

```bash
export LLM_API_BASE_URL="https://your-endpoint.example/v1"
export LLM_API_KEY="your-key"
export LLM_MODEL="your-model"
python3 python/ai_learning_lab.py llm_api
```

## Notes

- No external dependencies are required.
- The demo keys match the C++ version so you can compare the same method across languages.
- The Python version is better for fast reading and experimentation.
