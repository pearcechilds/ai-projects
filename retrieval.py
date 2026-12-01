import json
import re

import anthropic

client = anthropic.Anthropic()

with open("knowledge.txt", "r", encoding="utf-8") as f:
    text = f.read()

chunks = [c.strip() for c in text.split("\n\n") if c.strip()]

STOP_WORDS = {
    "the", "a", "an", "is", "are", "do", "does", "i", "you", "we", "to", "of",
    "and", "or", "for", "in", "on", "at", "my", "can", "how", "what", "when",
    "it", "be", "with", "if", "that", "this", "your", "our", "any",
}


def words(s):
    found = re.findall(r"[a-z0-9]+", s.lower())
    return {w.rstrip("s") for w in found if w not in STOP_WORDS}


def find_relevant(question, top_n=3):
    question_words = words(question)
    scored = []
    for i, chunk in enumerate(chunks):
        scored.append((len(question_words & words(chunk)), i))
    scored.sort(reverse=True)
    return [i for score, i in scored[:top_n] if score > 0]


def parse_numbers(raw):
    """Pull the list of excerpt numbers out of Claude's reply, tolerating extra text."""
    # If there's a fenced block, prefer the list inside it
    fenced = re.findall(r"```(?:json)?\s*(\[.*?\])\s*```", raw, re.DOTALL)
    candidates = fenced if fenced else re.findall(r"\[[\d,\s]*\]", raw)
    for candidate in reversed(candidates):
        try:
            numbers = json.loads(candidate)
            if isinstance(numbers, list):
                return numbers
        except json.JSONDecodeError:
            continue
    return None


def find_relevant_llm(question, top_n=3):
    numbered = "\n\n".join(f"[{i + 1}] {chunk}" for i,
                           chunk in enumerate(chunks))
    prompt = f"""Here are numbered excerpts from a company's documents:

{numbered}

Question: {question}

Return ONLY a JSON list of the excerpt numbers that contain information needed
to answer the question, most relevant first, at most {top_n}. Return [] if none
of the excerpts help. Your entire reply must be the JSON list and nothing else:
no explanation, no code fences."""

    for attempt in range(2):
        response = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = "".join(b.text for b in response.content if b.type == "text")
        numbers = parse_numbers(raw)
        if numbers is not None:
            return [n - 1 for n in numbers if isinstance(n, int) and 1 <= n <= len(chunks)]
        print(
            f"  [retrieval warning (attempt {attempt + 1}): could not find a list in: {raw!r}]")
    return []
