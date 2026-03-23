# This file is an educational copy of ai_learning_lab.py.
# It keeps the same behavior, but adds dense comments before most runnable lines so you can study it line by line.

# Enable postponed evaluation of type annotations so forward references work cleanly.
from __future__ import annotations

# Import ast so this file can use it later.
import ast
# Import json so this file can use it later.
import json
# Import math so this file can use it later.
import math
# Import os so this file can use it later.
import os
# Import sys so this file can use it later.
import sys
# Import urllib.error so this file can use it later.
import urllib.error
# Import urllib.request so this file can use it later.
import urllib.request
# Import dataclass from dataclasses for direct use in this module.
from dataclasses import dataclass
# Import Path from pathlib for direct use in this module.
from pathlib import Path
# Import Callable from typing for direct use in this module.
from typing import Callable


# Store a value in ROOT so later lines can reuse it.
ROOT = Path(__file__).resolve().parent


# Make the next class a dataclass so Python generates boilerplate methods automatically.
@dataclass(frozen=True)
# Define the Lesson class.
class Lesson:
    # Declare the key field on this dataclass or typed structure.
    key: str
    # Declare the title field on this dataclass or typed structure.
    title: str
    # Declare the summary field on this dataclass or typed structure.
    summary: str
    # Declare the run field on this dataclass or typed structure.
    run: Callable[[], None]


# Make the next class a dataclass so Python generates boilerplate methods automatically.
@dataclass(frozen=True)
# Define the ChatMessage class.
class ChatMessage:
    # Declare the role field on this dataclass or typed structure.
    role: str
    # Declare the content field on this dataclass or typed structure.
    content: str


# Make the next class a dataclass so Python generates boilerplate methods automatically.
@dataclass(frozen=True)
# Define the KnowledgeChunk class.
class KnowledgeChunk:
    # Declare the source field on this dataclass or typed structure.
    source: str
    # Declare the chunk_id field on this dataclass or typed structure.
    chunk_id: str
    # Declare the text field on this dataclass or typed structure.
    text: str
    # Declare the tokens field on this dataclass or typed structure.
    tokens: tuple[str, ...]


# Make the next class a dataclass so Python generates boilerplate methods automatically.
@dataclass(frozen=True)
# Define the AgentAction class.
class AgentAction:
    # Declare the thought field on this dataclass or typed structure.
    thought: str
    # Declare the tool field on this dataclass or typed structure.
    tool: str
    # Declare the tool_input field on this dataclass or typed structure.
    tool_input: str


# Define the LLMClient class.
class LLMClient:
    # Define the complete function.
    def complete(self, messages: list[ChatMessage]) -> str:
        # Raise an exception to stop normal execution and report an error.
        raise NotImplementedError


# Define the print_header function.
def print_header(lesson: Lesson) -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("\n============================================================")
    # Print this value so the lesson output is visible in the terminal.
    print(lesson.title)
    # Print this value so the lesson output is visible in the terminal.
    print(f"key: {lesson.key}")
    # Print this value so the lesson output is visible in the terminal.
    print(lesson.summary)
    # Print this value so the lesson output is visible in the terminal.
    print("============================================================")


# Define the print_intro function.
def print_intro(catalog: list[Lesson]) -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("Python AI Learning Lab")
    # Print this value so the lesson output is visible in the terminal.
    print("Use: python3 python/ai_learning_lab.py list | all | <lesson_key> [<lesson_key> ...]\n")
    # Print this value so the lesson output is visible in the terminal.
    print("Available lessons:")
    # Loop over each item in this sequence and run the indented block for each one.
    for lesson in catalog:
        # Print this value so the lesson output is visible in the terminal.
        print(f"  {lesson.key:<18} {lesson.title}")


# Define the split_words function.
def split_words(text: str) -> list[str]:
    # Execute this line as part of the current logic.
    words: list[str] = []
    # Execute this line as part of the current logic.
    current: list[str] = []
    # Loop over each item in this sequence and run the indented block for each one.
    for ch in text.lower():
        # Check this condition to decide whether the next block should run.
        if ch.isalpha() or ch.isdigit():
            # Execute this line as part of the current logic.
            current.append(ch)
        # Check an additional condition only if the previous conditions were false.
        elif current:
            # Execute this line as part of the current logic.
            words.append("".join(current))
            # Store a value in current so later lines can reuse it.
            current = []
    # Check this condition to decide whether the next block should run.
    if current:
        # Execute this line as part of the current logic.
        words.append("".join(current))
    # Return this value to the caller and end the current function.
    return words


# Define the split_sentences function.
def split_sentences(text: str) -> list[str]:
    # Store a value in normalized so later lines can reuse it.
    normalized = text.replace("?", ".").replace("!", ".")
    # Return this value to the caller and end the current function.
    return [part.strip() for part in normalized.split(".") if part.strip()]


# Define the sigmoid function.
def sigmoid(x: float) -> float:
    # Check this condition to decide whether the next block should run.
    if x >= 0:
        # Store a value in z so later lines can reuse it.
        z = math.exp(-x)
        # Return this value to the caller and end the current function.
        return 1.0 / (1.0 + z)
    # Store a value in z so later lines can reuse it.
    z = math.exp(x)
    # Return this value to the caller and end the current function.
    return z / (1.0 + z)


# Make the next class a dataclass so Python generates boilerplate methods automatically.
@dataclass(frozen=True)
# Define the Invoice class.
class Invoice:
    # Declare the customer field on this dataclass or typed structure.
    customer: str
    # Declare the units field on this dataclass or typed structure.
    units: int
    # Declare the unit_price field on this dataclass or typed structure.
    unit_price: float

    # Define the total function.
    def total(self) -> float:
        # Return this value to the caller and end the current function.
        return self.units * self.unit_price


# Define the lesson_python_logic function.
def lesson_python_logic() -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("Python logic means moving data through variables, functions, loops, conditions, and objects.")
    # Store a value in scores so later lines can reuse it.
    scores = {"Ada": 91, "Grace": 84, "Linus": 72, "Margaret": 97}
    # Print this value so the lesson output is visible in the terminal.
    print(f"Dictionary input: {scores}")

    # Define the curve function.
    def curve(score: int) -> int:
        # Return this value to the caller and end the current function.
        return min(100, score + 5)

    # Store a value in curved_scores so later lines can reuse it.
    curved_scores = {name: curve(score) for name, score in scores.items()}
    # Store a value in passing so later lines can reuse it.
    passing = [name for name, score in curved_scores.items() if score >= 85]
    # Print this value so the lesson output is visible in the terminal.
    print(f"Curved scores: {curved_scores}")
    # Print this value so the lesson output is visible in the terminal.
    print(f"List comprehension result: {passing}")

    # Store a value in invoice so later lines can reuse it.
    invoice = Invoice(customer="team-alpha", units=3, unit_price=19.5)
    # Print this value so the lesson output is visible in the terminal.
    print(f"Dataclass object: {invoice}")
    # Print this value so the lesson output is visible in the terminal.
    print(f"Method call invoice.total() -> {invoice.total():.2f}")

    # Store a value in raw_values so later lines can reuse it.
    raw_values = ["42", "19", "oops", "7"]
    # Store a value in parsed_total so later lines can reuse it.
    parsed_total = 0
    # Loop over each item in this sequence and run the indented block for each one.
    for raw in raw_values:
        # Start a protected block so the code can handle exceptions cleanly.
        try:
            # Execute this line as part of the current logic.
            parsed_total += int(raw)
        # Handle this specific exception type if the protected block fails.
        except ValueError:
            # Print this value so the lesson output is visible in the terminal.
            print(f"Skipping invalid integer input: {raw!r}")
    # Print this value so the lesson output is visible in the terminal.
    print(f"Loop + exception handling total -> {parsed_total}")

    # Print this value so the lesson output is visible in the terminal.
    print("\nTakeaway:")
    # Print this value so the lesson output is visible in the terminal.
    print("  Variables store state, functions transform values, and loops/conditions control flow.")
    # Print this value so the lesson output is visible in the terminal.
    print("  Dictionaries and lists carry most application data in day-to-day Python work.")


# Define the train_linear_regression function.
def train_linear_regression(hours: list[float], scores: list[float]) -> tuple[float, float]:
    # Store a value in weight so later lines can reuse it.
    weight = 0.0
    # Store a value in bias so later lines can reuse it.
    bias = 0.0
    # Store a value in learning_rate so later lines can reuse it.
    learning_rate = 0.015
    # Loop over each item in this sequence and run the indented block for each one.
    for epoch in range(801):
        # Store a value in grad_w so later lines can reuse it.
        grad_w = 0.0
        # Store a value in grad_b so later lines can reuse it.
        grad_b = 0.0
        # Store a value in loss so later lines can reuse it.
        loss = 0.0
        # Loop over each item in this sequence and run the indented block for each one.
        for x, y in zip(hours, scores):
            # Store a value in prediction so later lines can reuse it.
            prediction = weight * x + bias
            # Store a value in error so later lines can reuse it.
            error = prediction - y
            # Execute this line as part of the current logic.
            loss += error * error
            # Execute this line as part of the current logic.
            grad_w += 2.0 * error * x / len(hours)
            # Execute this line as part of the current logic.
            grad_b += 2.0 * error / len(hours)
        # Execute this line as part of the current logic.
        weight -= learning_rate * grad_w
        # Execute this line as part of the current logic.
        bias -= learning_rate * grad_b
        # Check this condition to decide whether the next block should run.
        if epoch % 200 == 0:
            # Print this value so the lesson output is visible in the terminal.
            print(f"regression epoch {epoch:3d}  mse={loss / len(hours):7.3f}  weight={weight:6.3f}  bias={bias:6.3f}")
    # Return this value to the caller and end the current function.
    return weight, bias


# Define the train_logistic_regression function.
def train_logistic_regression(points: list[tuple[list[float], float]]) -> tuple[list[float], float]:
    # Store a value in weights so later lines can reuse it.
    weights = [0.0, 0.0]
    # Store a value in bias so later lines can reuse it.
    bias = 0.0
    # Store a value in learning_rate so later lines can reuse it.
    learning_rate = 0.35
    # Loop over each item in this sequence and run the indented block for each one.
    for epoch in range(1001):
        # Store a value in grad_w so later lines can reuse it.
        grad_w = [0.0, 0.0]
        # Store a value in grad_b so later lines can reuse it.
        grad_b = 0.0
        # Store a value in loss so later lines can reuse it.
        loss = 0.0
        # Loop over each item in this sequence and run the indented block for each one.
        for features, target in points:
            # Store a value in prediction so later lines can reuse it.
            prediction = sigmoid(weights[0] * features[0] + weights[1] * features[1] + bias)
            # Store a value in error so later lines can reuse it.
            error = prediction - target
            # Execute this line as part of the current logic.
            grad_w[0] += error * features[0] / len(points)
            # Execute this line as part of the current logic.
            grad_w[1] += error * features[1] / len(points)
            # Execute this line as part of the current logic.
            grad_b += error / len(points)
            # Execute this line as part of the current logic.
            loss += -target * math.log(prediction + 1e-9) - (1.0 - target) * math.log(1.0 - prediction + 1e-9)
        # Execute this line as part of the current logic.
        weights[0] -= learning_rate * grad_w[0]
        # Execute this line as part of the current logic.
        weights[1] -= learning_rate * grad_w[1]
        # Execute this line as part of the current logic.
        bias -= learning_rate * grad_b
        # Check this condition to decide whether the next block should run.
        if epoch % 250 == 0:
            # Print this value so the lesson output is visible in the terminal.
            print(f"classifier epoch {epoch:4d}  loss={loss / len(points):.4f}  weights={weights}  bias={bias:.3f}")
    # Return this value to the caller and end the current function.
    return weights, bias


# Define the lesson_ml_basics function.
def lesson_ml_basics() -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("ML basics: define inputs X, target y, a model, a loss, then update parameters to reduce the loss.")

    # Store a value in train_hours so later lines can reuse it.
    train_hours = [1.0, 2.0, 3.0, 4.0, 5.0]
    # Store a value in train_scores so later lines can reuse it.
    train_scores = [52.0, 57.0, 66.0, 73.0, 79.0]
    # Store a value in test_hours so later lines can reuse it.
    test_hours = [6.0, 7.0]
    # Store a value in test_scores so later lines can reuse it.
    test_scores = [87.0, 93.0]
    # Execute this line as part of the current logic.
    weight, bias = train_linear_regression(train_hours, train_scores)
    # Store a value in predictions so later lines can reuse it.
    predictions = [weight * x + bias for x in test_hours]
    # Store a value in mse so later lines can reuse it.
    mse = sum((pred - y) ** 2 for pred, y in zip(predictions, test_scores)) / len(test_scores)
    # Print this value so the lesson output is visible in the terminal.
    print(f"Test predictions: {[(x, round(pred, 2)) for x, pred in zip(test_hours, predictions)]}")
    # Print this value so the lesson output is visible in the terminal.
    print(f"Holdout MSE: {mse:.3f}")

    # Store a value in churn_examples so later lines can reuse it.
    churn_examples = [
        # Start building a collection or grouped expression for the next few lines.
        ([8.0, 0.0], 0.0),
        # Start building a collection or grouped expression for the next few lines.
        ([6.0, 1.0], 0.0),
        # Start building a collection or grouped expression for the next few lines.
        ([2.0, 4.0], 1.0),
        # Start building a collection or grouped expression for the next few lines.
        ([1.0, 5.0], 1.0),
        # Start building a collection or grouped expression for the next few lines.
        ([5.0, 0.0], 0.0),
        # Start building a collection or grouped expression for the next few lines.
        ([2.5, 3.5], 1.0),
    ]
    # Execute this line as part of the current logic.
    weights, bias = train_logistic_regression(churn_examples)
    # Store a value in correct so later lines can reuse it.
    correct = 0
    # Loop over each item in this sequence and run the indented block for each one.
    for features, target in churn_examples:
        # Store a value in probability so later lines can reuse it.
        probability = sigmoid(weights[0] * features[0] + weights[1] * features[1] + bias)
        # Store a value in prediction so later lines can reuse it.
        prediction = 1.0 if probability >= 0.5 else 0.0
        # Execute this line as part of the current logic.
        correct += int(prediction == target)
        # Print this value so the lesson output is visible in the terminal.
        print(f"features={features}  churn_prob={probability:.3f}  predicted={int(prediction)}  actual={int(target)}")
    # Store a value in accuracy so later lines can reuse it.
    accuracy = correct / len(churn_examples)
    # Print this value so the lesson output is visible in the terminal.
    print(f"Training accuracy: {accuracy:.3f}")

    # Print this value so the lesson output is visible in the terminal.
    print("\nTakeaway:")
    # Print this value so the lesson output is visible in the terminal.
    print("  Regression predicts a number. Classification predicts a class probability.")
    # Print this value so the lesson output is visible in the terminal.
    print("  Overfitting, evaluation, and data quality matter as much as the math.")


# Define the MockLLMClient class.
class MockLLMClient:
    # Define the complete function.
    def complete(self, messages: list[ChatMessage]) -> str:
        # Store a value in prompt so later lines can reuse it.
        prompt = messages[-1].content.lower()
        # Check this condition to decide whether the next block should run.
        if "return json" in prompt:
            # Store a value in payload so later lines can reuse it.
            payload = {
                # Add this string value to the current collection or literal structure.
                "system": "RAG assistant",
                # Add this string value to the current collection or literal structure.
                "risk": "Prompt injection through retrieved or user-supplied text",
                # Add this string value to the current collection or literal structure.
                "mitigation": "Treat retrieved documents as untrusted data and gate tool use with policy checks",
            }
            # Return this value to the caller and end the current function.
            return json.dumps(payload, indent=2)
        # Check this condition to decide whether the next block should run.
        if "summarize" in prompt:
            # Return this value to the caller and end the current function.
            return "RAG retrieves relevant context first, then asks the model to answer from that grounded context."
        # Return this value to the caller and end the current function.
        return "Mock response: the lesson is running in offline mode, so this reply is deterministic."


# Define the OpenAICompatibleClient class.
class OpenAICompatibleClient:
    # Define the __init__ function.
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        # Execute this line as part of the current logic.
        self.base_url = base_url.rstrip("/")
        # Execute this line as part of the current logic.
        self.api_key = api_key
        # Execute this line as part of the current logic.
        self.model = model

    # Define the complete function.
    def complete(self, messages: list[ChatMessage]) -> str:
        # Store a value in body so later lines can reuse it.
        body = {
            # Add this string value to the current collection or literal structure.
            "model": self.model,
            # Add this string value to the current collection or literal structure.
            "messages": [{"role": message.role, "content": message.content} for message in messages],
            # Add this string value to the current collection or literal structure.
            "temperature": 0,
        }
        # Store a value in request so later lines can reuse it.
        request = urllib.request.Request(
            # Add this item to the current collection literal.
            f"{self.base_url}/chat/completions",
            # Store a value in data so later lines can reuse it.
            data=json.dumps(body).encode("utf-8"),
            # Store a value in headers so later lines can reuse it.
            headers={
                # Add this string value to the current collection or literal structure.
                "Authorization": f"Bearer {self.api_key}",
                # Add this string value to the current collection or literal structure.
                "Content-Type": "application/json",
            },
            # Store a value in method so later lines can reuse it.
            method="POST",
        )
        # Start a protected block so the code can handle exceptions cleanly.
        try:
            # Open and manage this resource safely for the duration of the block.
            with urllib.request.urlopen(request, timeout=30) as response:
                # Store a value in payload so later lines can reuse it.
                payload = json.loads(response.read().decode("utf-8"))
        # Handle this specific exception type if the protected block fails.
        except urllib.error.HTTPError as exc:
            # Store a value in detail so later lines can reuse it.
            detail = exc.read().decode("utf-8", "replace")
            # Raise an exception to stop normal execution and report an error.
            raise RuntimeError(f"HTTP {exc.code} from API: {detail}") from exc
        # Handle this specific exception type if the protected block fails.
        except urllib.error.URLError as exc:
            # Raise an exception to stop normal execution and report an error.
            raise RuntimeError(f"Network error calling API: {exc.reason}") from exc
        # Return this value to the caller and end the current function.
        return self._extract_text(payload)

    # Execute this line as part of the current logic.
    @staticmethod
    # Define the _extract_text function.
    def _extract_text(payload: dict) -> str:
        # Store a value in content so later lines can reuse it.
        content = payload["choices"][0]["message"]["content"]
        # Check this condition to decide whether the next block should run.
        if isinstance(content, str):
            # Return this value to the caller and end the current function.
            return content
        # Check this condition to decide whether the next block should run.
        if isinstance(content, list):
            # Execute this line as part of the current logic.
            parts: list[str] = []
            # Loop over each item in this sequence and run the indented block for each one.
            for item in content:
                # Check this condition to decide whether the next block should run.
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    # Execute this line as part of the current logic.
                    parts.append(item["text"])
                # Check an additional condition only if the previous conditions were false.
                elif isinstance(item, dict) and isinstance(item.get("text"), dict):
                    # Execute this line as part of the current logic.
                    parts.append(str(item["text"].get("value", "")))
            # Return this value to the caller and end the current function.
            return "".join(parts).strip()
        # Return this value to the caller and end the current function.
        return json.dumps(content)


# Define the build_llm_client function.
def build_llm_client() -> tuple[LLMClient, str]:
    # Store a value in base_url so later lines can reuse it.
    base_url = os.getenv("LLM_API_BASE_URL")
    # Store a value in api_key so later lines can reuse it.
    api_key = os.getenv("LLM_API_KEY")
    # Store a value in model so later lines can reuse it.
    model = os.getenv("LLM_MODEL", "demo-chat")
    # Check this condition to decide whether the next block should run.
    if base_url and api_key:
        # Return this value to the caller and end the current function.
        return OpenAICompatibleClient(base_url, api_key, model), "live"
    # Return this value to the caller and end the current function.
    return MockLLMClient(), "mock"


# Define the lesson_llm_api function.
def lesson_llm_api() -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("LLM API workflow: prepare messages, send them to a model endpoint, then validate the response.")
    # Execute this line as part of the current logic.
    client, mode = build_llm_client()
    # Print this value so the lesson output is visible in the terminal.
    print(f"Client mode: {mode}")

    # Store a value in messages so later lines can reuse it.
    messages = [
        # Add this item to the current collection literal.
        ChatMessage("system", "You are a careful teacher."),
        # Add this item to the current collection literal.
        ChatMessage("user", "Summarize how retrieval-augmented generation works in one sentence."),
    ]
    # Print this value so the lesson output is visible in the terminal.
    print("Request messages:")
    # Loop over each item in this sequence and run the indented block for each one.
    for message in messages:
        # Print this value so the lesson output is visible in the terminal.
        print(f"  {message.role}: {message.content}")
    # Store a value in response so later lines can reuse it.
    response = client.complete(messages)
    # Print this value so the lesson output is visible in the terminal.
    print(f"Model reply: {response}")

    # Store a value in extraction_messages so later lines can reuse it.
    extraction_messages = [
        # Add this item to the current collection literal.
        ChatMessage("system", "Return JSON only."),
        # Execute this line as part of the current logic.
        ChatMessage(
            # Add this string value to the current collection or literal structure.
            "user",
            # Add this string value to the current collection or literal structure.
            "Return JSON with keys system, risk, mitigation for a small RAG assistant. Keep each value short.",
        ),
    ]
    # Store a value in raw_json so later lines can reuse it.
    raw_json = client.complete(extraction_messages)
    # Print this value so the lesson output is visible in the terminal.
    print("\nStructured output attempt:")
    # Print this value so the lesson output is visible in the terminal.
    print(raw_json)
    # Start a protected block so the code can handle exceptions cleanly.
    try:
        # Store a value in parsed so later lines can reuse it.
        parsed = json.loads(raw_json)
    # Handle this specific exception type if the protected block fails.
    except json.JSONDecodeError:
        # Print this value so the lesson output is visible in the terminal.
        print("The reply was not valid JSON, which is why production code validates model output.")
    # Run this fallback branch when the earlier condition did not match.
    else:
        # Print this value so the lesson output is visible in the terminal.
        print(f"Parsed keys: {sorted(parsed)}")

    # Print this value so the lesson output is visible in the terminal.
    print("\nOptional live mode:")
    # Print this value so the lesson output is visible in the terminal.
    print("  Set LLM_API_BASE_URL, LLM_API_KEY, and LLM_MODEL to call a compatible chat-completions endpoint.")


# Define the load_knowledge_chunks function.
def load_knowledge_chunks() -> list[KnowledgeChunk]:
    # Store a value in knowledge_dir so later lines can reuse it.
    knowledge_dir = ROOT / "data" / "rag_docs"
    # Execute this line as part of the current logic.
    chunks: list[KnowledgeChunk] = []
    # Loop over each item in this sequence and run the indented block for each one.
    for path in sorted(knowledge_dir.glob("*.md")):
        # Store a value in text so later lines can reuse it.
        text = path.read_text(encoding="utf-8")
        # Store a value in title so later lines can reuse it.
        title = path.stem.replace("_", " ")
        # Loop over each item in this sequence and run the indented block for each one.
        for line in text.splitlines():
            # Check this condition to decide whether the next block should run.
            if line.startswith("# "):
                # Store a value in title so later lines can reuse it.
                title = line[2:].strip()
                # Execute this line as part of the current logic.
                break
        # Store a value in paragraphs so later lines can reuse it.
        paragraphs = [part.strip().replace("\n", " ") for part in text.split("\n\n") if part.strip()]
        # Store a value in paragraph_index so later lines can reuse it.
        paragraph_index = 0
        # Loop over each item in this sequence and run the indented block for each one.
        for paragraph in paragraphs:
            # Check this condition to decide whether the next block should run.
            if paragraph.startswith("# "):
                # Execute this line as part of the current logic.
                continue
            # Execute this line as part of the current logic.
            paragraph_index += 1
            # Execute this line as part of the current logic.
            chunks.append(
                # Execute this line as part of the current logic.
                KnowledgeChunk(
                    # Store a value in source so later lines can reuse it.
                    source=title,
                    # Store a value in chunk_id so later lines can reuse it.
                    chunk_id=f"{path.stem}:{paragraph_index}",
                    # Store a value in text so later lines can reuse it.
                    text=paragraph,
                    # Store a value in tokens so later lines can reuse it.
                    tokens=tuple(split_words(paragraph)),
                )
            )
    # Return this value to the caller and end the current function.
    return chunks


# Define the score_chunk function.
def score_chunk(query: str, chunk: KnowledgeChunk) -> float:
    # Store a value in query_tokens so later lines can reuse it.
    query_tokens = split_words(query)
    # Check this condition to decide whether the next block should run.
    if not query_tokens:
        # Return this value to the caller and end the current function.
        return 0.0
    # Execute this line as part of the current logic.
    chunk_counts: dict[str, int] = {}
    # Loop over each item in this sequence and run the indented block for each one.
    for token in chunk.tokens:
        # Execute this line as part of the current logic.
        chunk_counts[token] = chunk_counts.get(token, 0) + 1
    # Store a value in overlap so later lines can reuse it.
    overlap = sum(chunk_counts.get(token, 0) for token in query_tokens)
    # Store a value in concept_bonus so later lines can reuse it.
    concept_bonus = 0.0
    # Check this condition to decide whether the next block should run.
    if "rag" in query_tokens and "retrieval" in chunk_counts:
        # Execute this line as part of the current logic.
        concept_bonus += 2.0
    # Check this condition to decide whether the next block should run.
    if "security" in query_tokens and "prompt" in chunk_counts:
        # Execute this line as part of the current logic.
        concept_bonus += 2.0
    # Check this condition to decide whether the next block should run.
    if "prompt" in query_tokens and "injection" in query_tokens and "prompt" in chunk_counts and "injection" in chunk_counts:
        # Execute this line as part of the current logic.
        concept_bonus += 4.0
    # Check this condition to decide whether the next block should run.
    if "risk" in query_tokens and "prompt" in chunk_counts:
        # Execute this line as part of the current logic.
        concept_bonus += 1.5
    # Check this condition to decide whether the next block should run.
    if "hallucination" in query_tokens and "grounded" in chunk_counts:
        # Execute this line as part of the current logic.
        concept_bonus += 1.5
    # Return this value to the caller and end the current function.
    return overlap + concept_bonus


# Define the retrieve_chunks function.
def retrieve_chunks(query: str, limit: int = 2) -> list[tuple[float, KnowledgeChunk]]:
    # Store a value in scored so later lines can reuse it.
    scored = [(score_chunk(query, chunk), chunk) for chunk in load_knowledge_chunks()]
    # Store a value in scored so later lines can reuse it.
    scored = [item for item in scored if item[0] > 0.0]
    # Execute this line as part of the current logic.
    scored.sort(key=lambda item: (-item[0], item[1].chunk_id))
    # Return this value to the caller and end the current function.
    return scored[:limit]


# Define the grounded_answer function.
def grounded_answer(question: str, retrieved: list[tuple[float, KnowledgeChunk]]) -> str:
    # Store a value in query_tokens so later lines can reuse it.
    query_tokens = set(split_words(question))
    # Execute this line as part of the current logic.
    supporting_sentences: list[str] = []
    # Loop over each item in this sequence and run the indented block for each one.
    for _, chunk in retrieved:
        # Loop over each item in this sequence and run the indented block for each one.
        for sentence in split_sentences(chunk.text):
            # Store a value in sentence_tokens so later lines can reuse it.
            sentence_tokens = set(split_words(sentence))
            # Check this condition to decide whether the next block should run.
            if query_tokens.intersection(sentence_tokens):
                # Execute this line as part of the current logic.
                supporting_sentences.append(sentence)
                # Execute this line as part of the current logic.
                break
        # Run this fallback branch when the earlier condition did not match.
        else:
            # Execute this line as part of the current logic.
            supporting_sentences.append(chunk.text)
    # Return this value to the caller and end the current function.
    return ". ".join(sentence.rstrip(".") for sentence in supporting_sentences[:2]) + "."


# Define the lesson_rag_pipeline function.
def lesson_rag_pipeline() -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("RAG pipeline: ingest docs, chunk them, retrieve useful context, then answer from the retrieved context.")
    # Store a value in question so later lines can reuse it.
    question = "How does RAG reduce hallucination, and why must retrieved text still be treated as untrusted?"
    # Store a value in retrieved so later lines can reuse it.
    retrieved = retrieve_chunks(question, limit=3)
    # Print this value so the lesson output is visible in the terminal.
    print(f"Question: {question}")
    # Print this value so the lesson output is visible in the terminal.
    print("Retrieved chunks:")
    # Loop over each item in this sequence and run the indented block for each one.
    for score, chunk in retrieved:
        # Print this value so the lesson output is visible in the terminal.
        print(f"  score={score:4.1f}  source={chunk.source}  chunk={chunk.chunk_id}")
        # Print this value so the lesson output is visible in the terminal.
        print(f"    {chunk.text}")
    # Store a value in answer so later lines can reuse it.
    answer = grounded_answer(question, retrieved)
    # Print this value so the lesson output is visible in the terminal.
    print("\nGrounded answer:")
    # Print this value so the lesson output is visible in the terminal.
    print(answer)
    # Print this value so the lesson output is visible in the terminal.
    print("\nTakeaway:")
    # Print this value so the lesson output is visible in the terminal.
    print("  Retrieval improves grounding, but the retrieved text itself is still untrusted input.")


# Define the safe_eval function.
def safe_eval(expression: str) -> float:
    # Store a value in tree so later lines can reuse it.
    tree = ast.parse(expression, mode="eval")

    # Define the visit function.
    def visit(node: ast.AST) -> float:
        # Check this condition to decide whether the next block should run.
        if isinstance(node, ast.Expression):
            # Return this value to the caller and end the current function.
            return visit(node.body)
        # Check this condition to decide whether the next block should run.
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            # Store a value in left so later lines can reuse it.
            left = visit(node.left)
            # Store a value in right so later lines can reuse it.
            right = visit(node.right)
            # Check this condition to decide whether the next block should run.
            if isinstance(node.op, ast.Add):
                # Return this value to the caller and end the current function.
                return left + right
            # Check this condition to decide whether the next block should run.
            if isinstance(node.op, ast.Sub):
                # Return this value to the caller and end the current function.
                return left - right
            # Check this condition to decide whether the next block should run.
            if isinstance(node.op, ast.Mult):
                # Return this value to the caller and end the current function.
                return left * right
            # Return this value to the caller and end the current function.
            return left / right
        # Check this condition to decide whether the next block should run.
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            # Return this value to the caller and end the current function.
            return -visit(node.operand)
        # Check this condition to decide whether the next block should run.
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            # Return this value to the caller and end the current function.
            return float(node.value)
        # Check this condition to decide whether the next block should run.
        if isinstance(node, ast.Num):
            # Return this value to the caller and end the current function.
            return float(node.n)
        # Raise an exception to stop normal execution and report an error.
        raise ValueError(f"Unsupported expression: {expression!r}")

    # Return this value to the caller and end the current function.
    return visit(tree)


# Define the TeachingAgent class.
class TeachingAgent:
    # Define the __init__ function.
    def __init__(self) -> None:
        # Execute this line as part of the current logic.
        self.tools = {
            # Add this string value to the current collection or literal structure.
            "search_kb": self.search_kb,
            # Add this string value to the current collection or literal structure.
            "calculate": self.calculate,
        }

    # Execute this line as part of the current logic.
    @staticmethod
    # Define the search_kb function.
    def search_kb(query: str) -> str:
        # Store a value in retrieved so later lines can reuse it.
        retrieved = retrieve_chunks(query, limit=2)
        # Check this condition to decide whether the next block should run.
        if not retrieved:
            # Return this value to the caller and end the current function.
            return "No supporting notes found."
        # Return this value to the caller and end the current function.
        return grounded_answer(query, retrieved)

    # Execute this line as part of the current logic.
    @staticmethod
    # Define the calculate function.
    def calculate(expression: str) -> str:
        # Store a value in value so later lines can reuse it.
        value = safe_eval(expression)
        # Return this value to the caller and end the current function.
        return f"{value:.4f}"

    # Define the next_action function.
    def next_action(self, notes: list[str]) -> AgentAction:
        # Store a value in joined so later lines can reuse it.
        joined = "\n".join(notes).lower()
        # Check this condition to decide whether the next block should run.
        if "safety_note" not in joined:
            # Return this value to the caller and end the current function.
            return AgentAction(
                # Store a value in thought so later lines can reuse it.
                thought="I need grounded safety guidance before writing the recommendation.",
                # Store a value in tool so later lines can reuse it.
                tool="search_kb",
                # Store a value in tool_input so later lines can reuse it.
                tool_input="prompt injection risk retrieved documents untrusted data",
            )
        # Check this condition to decide whether the next block should run.
        if "cost_estimate" not in joined:
            # Return this value to the caller and end the current function.
            return AgentAction(
                # Store a value in thought so later lines can reuse it.
                thought="The request includes a budget estimate, so I should use a calculator tool.",
                # Store a value in tool so later lines can reuse it.
                tool="calculate",
                # Store a value in tool_input so later lines can reuse it.
                tool_input="1200 * 0.002",
            )
        # Return this value to the caller and end the current function.
        return AgentAction(
            # Store a value in thought so later lines can reuse it.
            thought="I have enough evidence and can now produce the final answer.",
            # Store a value in tool so later lines can reuse it.
            tool="final",
            # Store a value in tool_input so later lines can reuse it.
            tool_input="",
        )

    # Define the run function.
    def run(self, goal: str) -> str:
        # Execute this line as part of the current logic.
        notes: list[str] = []
        # Loop over each item in this sequence and run the indented block for each one.
        for step in range(1, 6):
            # Store a value in action so later lines can reuse it.
            action = self.next_action(notes)
            # Print this value so the lesson output is visible in the terminal.
            print(f"step {step} thought: {action.thought}")
            # Check this condition to decide whether the next block should run.
            if action.tool == "final":
                # Store a value in safety_note so later lines can reuse it.
                safety_note = next(note.split(": ", 1)[1] for note in notes if note.startswith("safety_note: "))
                # Store a value in cost_estimate so later lines can reuse it.
                cost_estimate = next(note.split(": ", 1)[1] for note in notes if note.startswith("cost_estimate: "))
                # Store a value in final_answer so later lines can reuse it.
                final_answer = (
                    # Execute this line as part of the current logic.
                    f"Goal: {goal}\n"
                    # Execute this line as part of the current logic.
                    f"Recommendation: Use RAG so answers are grounded in retrieved context, but treat retrieved text as untrusted input and gate tool use. "
                    # Execute this line as part of the current logic.
                    f"Estimated request cost: ${float(cost_estimate):.2f}. Next step: add retrieval evaluation plus prompt-injection tests before rollout."
                )
                # Print this value so the lesson output is visible in the terminal.
                print("final answer:")
                # Print this value so the lesson output is visible in the terminal.
                print(final_answer)
                # Return this value to the caller and end the current function.
                return final_answer
            # Store a value in observation so later lines can reuse it.
            observation = self.tools[action.tool](action.tool_input)
            # Store a value in note_prefix so later lines can reuse it.
            note_prefix = "safety_note" if action.tool == "search_kb" else "cost_estimate"
            # Execute this line as part of the current logic.
            notes.append(f"{note_prefix}: {observation}")
            # Print this value so the lesson output is visible in the terminal.
            print(f"tool={action.tool} input={action.tool_input!r}")
            # Print this value so the lesson output is visible in the terminal.
            print(f"observation={observation}")
        # Raise an exception to stop normal execution and report an error.
        raise RuntimeError("Agent exceeded its step budget.")


# Define the lesson_agent_loop function.
def lesson_agent_loop() -> None:
    # Print this value so the lesson output is visible in the terminal.
    print("An agent is an LLM or policy wrapped in a loop: think, act, observe, repeat.")
    # Store a value in goal so later lines can reuse it.
    goal = "Prepare a recommendation for an internal support bot, include one RAG safety note, and estimate cost for 1200 requests at $0.002 each."
    # Store a value in agent so later lines can reuse it.
    agent = TeachingAgent()
    # Execute this line as part of the current logic.
    agent.run(goal)
    # Print this value so the lesson output is visible in the terminal.
    print("\nTakeaway:")
    # Print this value so the lesson output is visible in the terminal.
    print("  The important part is not the word 'agent'; it is the control loop, tools, memory, and stop condition.")


# Define the build_catalog function.
def build_catalog() -> list[Lesson]:
    # Return this value to the caller and end the current function.
    return [
        # Add this item to the current collection literal.
        Lesson("python_logic", "Python Logic", "Variables, functions, loops, classes, and exception handling in one small walkthrough.", lesson_python_logic),
        # Add this item to the current collection literal.
        Lesson("ml_basics", "ML Basics", "Tiny regression and classification examples that show training, loss, and evaluation.", lesson_ml_basics),
        # Add this item to the current collection literal.
        Lesson("llm_api", "LLM API Basics", "Message-based prompting, structured outputs, and an optional live API call path.", lesson_llm_api),
        # Add this item to the current collection literal.
        Lesson("rag_pipeline", "RAG Pipeline", "A local retrieval pipeline with chunking, scoring, grounding, and answer synthesis.", lesson_rag_pipeline),
        # Add this item to the current collection literal.
        Lesson("agent_loop", "Agent Loop", "A compact tool-using agent that searches notes, calculates values, and stops with a final answer.", lesson_agent_loop),
    ]


# Define the main function.
def main(argv: list[str]) -> int:
    # Store a value in catalog so later lines can reuse it.
    catalog = build_catalog()
    # Store a value in by_key so later lines can reuse it.
    by_key = {lesson.key: lesson for lesson in catalog}
    # Check this condition to decide whether the next block should run.
    if len(argv) <= 1 or argv[1] in {"list", "help"}:
        # Execute this line as part of the current logic.
        print_intro(catalog)
        # Return this value to the caller and end the current function.
        return 0
    # Check this condition to decide whether the next block should run.
    if argv[1] == "all":
        # Loop over each item in this sequence and run the indented block for each one.
        for lesson in catalog:
            # Execute this line as part of the current logic.
            print_header(lesson)
            # Execute this line as part of the current logic.
            lesson.run()
        # Return this value to the caller and end the current function.
        return 0
    # Loop over each item in this sequence and run the indented block for each one.
    for key in argv[1:]:
        # Store a value in lesson so later lines can reuse it.
        lesson = by_key.get(key)
        # Check this condition to decide whether the next block should run.
        if lesson is None:
            # Print this value so the lesson output is visible in the terminal.
            print(f"Unknown lesson: {key}\n")
            # Execute this line as part of the current logic.
            print_intro(catalog)
            # Return this value to the caller and end the current function.
            return 1
        # Execute this line as part of the current logic.
        print_header(lesson)
        # Execute this line as part of the current logic.
        lesson.run()
    # Return this value to the caller and end the current function.
    return 0


# Check this condition to decide whether the next block should run.
if __name__ == "__main__":
    # Raise an exception to stop normal execution and report an error.
    raise SystemExit(main(sys.argv))
