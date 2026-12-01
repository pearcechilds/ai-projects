import anthropic

from retrieval import chunks, find_relevant_llm

client = anthropic.Anthropic()

SYSTEM_PROMPT = (
    "You are a friendly customer support assistant. Answer using ONLY the "
    "excerpts provided. If the answer is not in the excerpts, say you don't "
    "have that information. Do not guess. Keep answers short and clear."
    "Answer only what was asked, in 3 sentences or fewer."
)


def answer_question(question):
    """Run the full pipeline. Returns (answer_text, list_of_chunk_positions)."""
    ids = find_relevant_llm(question)
    if not ids:
        return "Sorry, I couldn't find anything about that in our documents.", ids

    context = "\n\n".join(f"[Source {i + 1}]\n{chunks[i]}" for i in ids)
    prompt = f"Excerpts:\n\n{context}\n\nQuestion: {question}"
    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    answer = "".join(b.text for b in response.content if b.type == "text")
    return answer, ids
