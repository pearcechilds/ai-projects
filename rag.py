import re
import anthropic

client = anthropic.Anthropic()

# 1. Load the document and split it into chunks (one per paragraph)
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
    # crude stemming: treat "returns" and "return" as the same word
    return {w.rstrip("s") for w in found if w not in STOP_WORDS}


def find_relevant(question, top_n=3):
    question_words = words(question)
    scored = []
    for i, chunk in enumerate(chunks):
        score = len(question_words & words(chunk))
        scored.append((score, i))
    scored.sort(reverse=True)
    return [i for score, i in scored[:top_n] if score > 0]


system_prompt = (
    "You are a customer support assistant. Answer using ONLY the excerpts "
    "provided. If the answer is not in the excerpts, say you don't have that "
    "information. Do not guess. Cite the sources you used, like [Source 2]. "
    "Reply in plain text with no Markdown formatting."
)

print(f"Loaded {len(chunks)} chunks. Ask a question, or type 'quit'.\n")

while True:
    question = input("You: ")
    if question.lower() == "quit":
        break

    # 2. Retrieve the most relevant chunks
    ids = find_relevant(question)
    if not ids:
        print("\nClaude: I couldn't find anything relevant in the documents.\n")
        continue

    context = "\n\n".join(f"[Source {i + 1}]\n{chunks[i]}" for i in ids)

    # 3. Ask Claude to answer from those chunks only
    prompt = f"""Excerpts:

{context}

Question: {question}"""

    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1500,
        system=system_prompt,
        messages=[{"role": "user", "content": prompt}],
    )

    answer = "".join(b.text for b in response.content if b.type == "text")
    print(f"\nClaude: {answer}")
    print(f"  (chunks retrieved: {[i + 1 for i in ids]})\n")
