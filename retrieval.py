import json
import anthropic

import re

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


client = anthropic.Anthropic()


def find_relevant_llm(question, top_n=3):
    numbered = "\n\n".join(f"[{i + 1}] {chunk}" for i,
                           chunk in enumerate(chunks))
    prompt = f"""Here are numbered excerpts from a company's documents:

{numbered}

Question: {question}

Return ONLY a JSON list of the excerpt numbers that contain information needed
to answer the question, most relevant first, at most {top_n}. Return [] if none
of the excerpts help."""

    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    text = text.strip().removeprefix("```json").removeprefix(
        "```").removesuffix("```").strip()
    try:
        numbers = json.loads(text)
    except json.JSONDecodeError:
        return []
    # convert to 0-based positions, ignoring anything invalid
    return [n - 1 for n in numbers if isinstance(n, int) and 1 <= n <= len(chunks)]
