from __future__ import annotations

import ast
import json
import math
import os
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Lesson:
    key: str
    title: str
    summary: str
    run: Callable[[], None]


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class KnowledgeChunk:
    source: str
    chunk_id: str
    text: str
    tokens: tuple[str, ...]


@dataclass(frozen=True)
class AgentAction:
    thought: str
    tool: str
    tool_input: str


class LLMClient:
    def complete(self, messages: list[ChatMessage]) -> str:
        raise NotImplementedError


def print_header(lesson: Lesson) -> None:
    print("\n============================================================")
    print(lesson.title)
    print(f"key: {lesson.key}")
    print(lesson.summary)
    print("============================================================")


def print_intro(catalog: list[Lesson]) -> None:
    print("Python AI Learning Lab")
    print("Use: python3 python/ai_learning_lab.py list | all | <lesson_key> [<lesson_key> ...]\n")
    print("Available lessons:")
    for lesson in catalog:
        print(f"  {lesson.key:<18} {lesson.title}")


def split_words(text: str) -> list[str]:
    words: list[str] = []
    current: list[str] = []
    for ch in text.lower():
        if ch.isalpha() or ch.isdigit():
            current.append(ch)
        elif current:
            words.append("".join(current))
            current = []
    if current:
        words.append("".join(current))
    return words


def split_sentences(text: str) -> list[str]:
    normalized = text.replace("?", ".").replace("!", ".")
    return [part.strip() for part in normalized.split(".") if part.strip()]


def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


@dataclass(frozen=True)
class Invoice:
    customer: str
    units: int
    unit_price: float

    def total(self) -> float:
        return self.units * self.unit_price


def lesson_python_logic() -> None:
    print("Python logic means moving data through variables, functions, loops, conditions, and objects.")
    scores = {"Ada": 91, "Grace": 84, "Linus": 72, "Margaret": 97}
    print(f"Dictionary input: {scores}")

    def curve(score: int) -> int:
        return min(100, score + 5)

    curved_scores = {name: curve(score) for name, score in scores.items()}
    passing = [name for name, score in curved_scores.items() if score >= 85]
    print(f"Curved scores: {curved_scores}")
    print(f"List comprehension result: {passing}")

    invoice = Invoice(customer="team-alpha", units=3, unit_price=19.5)
    print(f"Dataclass object: {invoice}")
    print(f"Method call invoice.total() -> {invoice.total():.2f}")

    raw_values = ["42", "19", "oops", "7"]
    parsed_total = 0
    for raw in raw_values:
        try:
            parsed_total += int(raw)
        except ValueError:
            print(f"Skipping invalid integer input: {raw!r}")
    print(f"Loop + exception handling total -> {parsed_total}")

    print("\nTakeaway:")
    print("  Variables store state, functions transform values, and loops/conditions control flow.")
    print("  Dictionaries and lists carry most application data in day-to-day Python work.")


def train_linear_regression(hours: list[float], scores: list[float]) -> tuple[float, float]:
    weight = 0.0
    bias = 0.0
    learning_rate = 0.015
    for epoch in range(801):
        grad_w = 0.0
        grad_b = 0.0
        loss = 0.0
        for x, y in zip(hours, scores):
            prediction = weight * x + bias
            error = prediction - y
            loss += error * error
            grad_w += 2.0 * error * x / len(hours)
            grad_b += 2.0 * error / len(hours)
        weight -= learning_rate * grad_w
        bias -= learning_rate * grad_b
        if epoch % 200 == 0:
            print(f"regression epoch {epoch:3d}  mse={loss / len(hours):7.3f}  weight={weight:6.3f}  bias={bias:6.3f}")
    return weight, bias


def train_logistic_regression(points: list[tuple[list[float], float]]) -> tuple[list[float], float]:
    weights = [0.0, 0.0]
    bias = 0.0
    learning_rate = 0.35
    for epoch in range(1001):
        grad_w = [0.0, 0.0]
        grad_b = 0.0
        loss = 0.0
        for features, target in points:
            prediction = sigmoid(weights[0] * features[0] + weights[1] * features[1] + bias)
            error = prediction - target
            grad_w[0] += error * features[0] / len(points)
            grad_w[1] += error * features[1] / len(points)
            grad_b += error / len(points)
            loss += -target * math.log(prediction + 1e-9) - (1.0 - target) * math.log(1.0 - prediction + 1e-9)
        weights[0] -= learning_rate * grad_w[0]
        weights[1] -= learning_rate * grad_w[1]
        bias -= learning_rate * grad_b
        if epoch % 250 == 0:
            print(f"classifier epoch {epoch:4d}  loss={loss / len(points):.4f}  weights={weights}  bias={bias:.3f}")
    return weights, bias


def lesson_ml_basics() -> None:
    print("ML basics: define inputs X, target y, a model, a loss, then update parameters to reduce the loss.")

    train_hours = [1.0, 2.0, 3.0, 4.0, 5.0]
    train_scores = [52.0, 57.0, 66.0, 73.0, 79.0]
    test_hours = [6.0, 7.0]
    test_scores = [87.0, 93.0]
    weight, bias = train_linear_regression(train_hours, train_scores)
    predictions = [weight * x + bias for x in test_hours]
    mse = sum((pred - y) ** 2 for pred, y in zip(predictions, test_scores)) / len(test_scores)
    print(f"Test predictions: {[(x, round(pred, 2)) for x, pred in zip(test_hours, predictions)]}")
    print(f"Holdout MSE: {mse:.3f}")

    churn_examples = [
        ([8.0, 0.0], 0.0),
        ([6.0, 1.0], 0.0),
        ([2.0, 4.0], 1.0),
        ([1.0, 5.0], 1.0),
        ([5.0, 0.0], 0.0),
        ([2.5, 3.5], 1.0),
    ]
    weights, bias = train_logistic_regression(churn_examples)
    correct = 0
    for features, target in churn_examples:
        probability = sigmoid(weights[0] * features[0] + weights[1] * features[1] + bias)
        prediction = 1.0 if probability >= 0.5 else 0.0
        correct += int(prediction == target)
        print(f"features={features}  churn_prob={probability:.3f}  predicted={int(prediction)}  actual={int(target)}")
    accuracy = correct / len(churn_examples)
    print(f"Training accuracy: {accuracy:.3f}")

    print("\nTakeaway:")
    print("  Regression predicts a number. Classification predicts a class probability.")
    print("  Overfitting, evaluation, and data quality matter as much as the math.")


class MockLLMClient:
    def complete(self, messages: list[ChatMessage]) -> str:
        prompt = messages[-1].content.lower()
        if "return json" in prompt:
            payload = {
                "system": "RAG assistant",
                "risk": "Prompt injection through retrieved or user-supplied text",
                "mitigation": "Treat retrieved documents as untrusted data and gate tool use with policy checks",
            }
            return json.dumps(payload, indent=2)
        if "summarize" in prompt:
            return "RAG retrieves relevant context first, then asks the model to answer from that grounded context."
        return "Mock response: the lesson is running in offline mode, so this reply is deterministic."


class OpenAICompatibleClient:
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def complete(self, messages: list[ChatMessage]) -> str:
        body = {
            "model": self.model,
            "messages": [{"role": message.role, "content": message.content} for message in messages],
            "temperature": 0,
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise RuntimeError(f"HTTP {exc.code} from API: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Network error calling API: {exc.reason}") from exc
        return self._extract_text(payload)

    @staticmethod
    def _extract_text(payload: dict) -> str:
        content = payload["choices"][0]["message"]["content"]
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif isinstance(item, dict) and isinstance(item.get("text"), dict):
                    parts.append(str(item["text"].get("value", "")))
            return "".join(parts).strip()
        return json.dumps(content)


def build_llm_client() -> tuple[LLMClient, str]:
    base_url = os.getenv("LLM_API_BASE_URL")
    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL", "demo-chat")
    if base_url and api_key:
        return OpenAICompatibleClient(base_url, api_key, model), "live"
    return MockLLMClient(), "mock"


def lesson_llm_api() -> None:
    print("LLM API workflow: prepare messages, send them to a model endpoint, then validate the response.")
    client, mode = build_llm_client()
    print(f"Client mode: {mode}")

    messages = [
        ChatMessage("system", "You are a careful teacher."),
        ChatMessage("user", "Summarize how retrieval-augmented generation works in one sentence."),
    ]
    print("Request messages:")
    for message in messages:
        print(f"  {message.role}: {message.content}")
    response = client.complete(messages)
    print(f"Model reply: {response}")

    extraction_messages = [
        ChatMessage("system", "Return JSON only."),
        ChatMessage(
            "user",
            "Return JSON with keys system, risk, mitigation for a small RAG assistant. Keep each value short.",
        ),
    ]
    raw_json = client.complete(extraction_messages)
    print("\nStructured output attempt:")
    print(raw_json)
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError:
        print("The reply was not valid JSON, which is why production code validates model output.")
    else:
        print(f"Parsed keys: {sorted(parsed)}")

    print("\nOptional live mode:")
    print("  Set LLM_API_BASE_URL, LLM_API_KEY, and LLM_MODEL to call a compatible chat-completions endpoint.")


def load_knowledge_chunks() -> list[KnowledgeChunk]:
    knowledge_dir = ROOT / "data" / "rag_docs"
    chunks: list[KnowledgeChunk] = []
    for path in sorted(knowledge_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ")
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        paragraphs = [part.strip().replace("\n", " ") for part in text.split("\n\n") if part.strip()]
        paragraph_index = 0
        for paragraph in paragraphs:
            if paragraph.startswith("# "):
                continue
            paragraph_index += 1
            chunks.append(
                KnowledgeChunk(
                    source=title,
                    chunk_id=f"{path.stem}:{paragraph_index}",
                    text=paragraph,
                    tokens=tuple(split_words(paragraph)),
                )
            )
    return chunks


def score_chunk(query: str, chunk: KnowledgeChunk) -> float:
    query_tokens = split_words(query)
    if not query_tokens:
        return 0.0
    chunk_counts: dict[str, int] = {}
    for token in chunk.tokens:
        chunk_counts[token] = chunk_counts.get(token, 0) + 1
    overlap = sum(chunk_counts.get(token, 0) for token in query_tokens)
    concept_bonus = 0.0
    if "rag" in query_tokens and "retrieval" in chunk_counts:
        concept_bonus += 2.0
    if "security" in query_tokens and "prompt" in chunk_counts:
        concept_bonus += 2.0
    if "prompt" in query_tokens and "injection" in query_tokens and "prompt" in chunk_counts and "injection" in chunk_counts:
        concept_bonus += 4.0
    if "risk" in query_tokens and "prompt" in chunk_counts:
        concept_bonus += 1.5
    if "hallucination" in query_tokens and "grounded" in chunk_counts:
        concept_bonus += 1.5
    return overlap + concept_bonus


def retrieve_chunks(query: str, limit: int = 2) -> list[tuple[float, KnowledgeChunk]]:
    scored = [(score_chunk(query, chunk), chunk) for chunk in load_knowledge_chunks()]
    scored = [item for item in scored if item[0] > 0.0]
    scored.sort(key=lambda item: (-item[0], item[1].chunk_id))
    return scored[:limit]


def grounded_answer(question: str, retrieved: list[tuple[float, KnowledgeChunk]]) -> str:
    query_tokens = set(split_words(question))
    supporting_sentences: list[str] = []
    for _, chunk in retrieved:
        for sentence in split_sentences(chunk.text):
            sentence_tokens = set(split_words(sentence))
            if query_tokens.intersection(sentence_tokens):
                supporting_sentences.append(sentence)
                break
        else:
            supporting_sentences.append(chunk.text)
    return ". ".join(sentence.rstrip(".") for sentence in supporting_sentences[:2]) + "."


def lesson_rag_pipeline() -> None:
    print("RAG pipeline: ingest docs, chunk them, retrieve useful context, then answer from the retrieved context.")
    question = "How does RAG reduce hallucination, and why must retrieved text still be treated as untrusted?"
    retrieved = retrieve_chunks(question, limit=3)
    print(f"Question: {question}")
    print("Retrieved chunks:")
    for score, chunk in retrieved:
        print(f"  score={score:4.1f}  source={chunk.source}  chunk={chunk.chunk_id}")
        print(f"    {chunk.text}")
    answer = grounded_answer(question, retrieved)
    print("\nGrounded answer:")
    print(answer)
    print("\nTakeaway:")
    print("  Retrieval improves grounding, but the retrieved text itself is still untrusted input.")


def safe_eval(expression: str) -> float:
    tree = ast.parse(expression, mode="eval")

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            return left / right
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -visit(node.operand)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Num):
            return float(node.n)
        raise ValueError(f"Unsupported expression: {expression!r}")

    return visit(tree)


class TeachingAgent:
    def __init__(self) -> None:
        self.tools = {
            "search_kb": self.search_kb,
            "calculate": self.calculate,
        }

    @staticmethod
    def search_kb(query: str) -> str:
        retrieved = retrieve_chunks(query, limit=2)
        if not retrieved:
            return "No supporting notes found."
        return grounded_answer(query, retrieved)

    @staticmethod
    def calculate(expression: str) -> str:
        value = safe_eval(expression)
        return f"{value:.4f}"

    def next_action(self, notes: list[str]) -> AgentAction:
        joined = "\n".join(notes).lower()
        if "safety_note" not in joined:
            return AgentAction(
                thought="I need grounded safety guidance before writing the recommendation.",
                tool="search_kb",
                tool_input="prompt injection risk retrieved documents untrusted data",
            )
        if "cost_estimate" not in joined:
            return AgentAction(
                thought="The request includes a budget estimate, so I should use a calculator tool.",
                tool="calculate",
                tool_input="1200 * 0.002",
            )
        return AgentAction(
            thought="I have enough evidence and can now produce the final answer.",
            tool="final",
            tool_input="",
        )

    def run(self, goal: str) -> str:
        notes: list[str] = []
        for step in range(1, 6):
            action = self.next_action(notes)
            print(f"step {step} thought: {action.thought}")
            if action.tool == "final":
                safety_note = next(note.split(": ", 1)[1] for note in notes if note.startswith("safety_note: "))
                cost_estimate = next(note.split(": ", 1)[1] for note in notes if note.startswith("cost_estimate: "))
                final_answer = (
                    f"Goal: {goal}\n"
                    f"Recommendation: Use RAG so answers are grounded in retrieved context, but treat retrieved text as untrusted input and gate tool use. "
                    f"Estimated request cost: ${float(cost_estimate):.2f}. Next step: add retrieval evaluation plus prompt-injection tests before rollout."
                )
                print("final answer:")
                print(final_answer)
                return final_answer
            observation = self.tools[action.tool](action.tool_input)
            note_prefix = "safety_note" if action.tool == "search_kb" else "cost_estimate"
            notes.append(f"{note_prefix}: {observation}")
            print(f"tool={action.tool} input={action.tool_input!r}")
            print(f"observation={observation}")
        raise RuntimeError("Agent exceeded its step budget.")


def lesson_agent_loop() -> None:
    print("An agent is an LLM or policy wrapped in a loop: think, act, observe, repeat.")
    goal = "Prepare a recommendation for an internal support bot, include one RAG safety note, and estimate cost for 1200 requests at $0.002 each."
    agent = TeachingAgent()
    agent.run(goal)
    print("\nTakeaway:")
    print("  The important part is not the word 'agent'; it is the control loop, tools, memory, and stop condition.")


def build_catalog() -> list[Lesson]:
    return [
        Lesson("python_logic", "Python Logic", "Variables, functions, loops, classes, and exception handling in one small walkthrough.", lesson_python_logic),
        Lesson("ml_basics", "ML Basics", "Tiny regression and classification examples that show training, loss, and evaluation.", lesson_ml_basics),
        Lesson("llm_api", "LLM API Basics", "Message-based prompting, structured outputs, and an optional live API call path.", lesson_llm_api),
        Lesson("rag_pipeline", "RAG Pipeline", "A local retrieval pipeline with chunking, scoring, grounding, and answer synthesis.", lesson_rag_pipeline),
        Lesson("agent_loop", "Agent Loop", "A compact tool-using agent that searches notes, calculates values, and stops with a final answer.", lesson_agent_loop),
    ]


def main(argv: list[str]) -> int:
    catalog = build_catalog()
    by_key = {lesson.key: lesson for lesson in catalog}
    if len(argv) <= 1 or argv[1] in {"list", "help"}:
        print_intro(catalog)
        return 0
    if argv[1] == "all":
        for lesson in catalog:
            print_header(lesson)
            lesson.run()
        return 0
    for key in argv[1:]:
        lesson = by_key.get(key)
        if lesson is None:
            print(f"Unknown lesson: {key}\n")
            print_intro(catalog)
            return 1
        print_header(lesson)
        lesson.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
