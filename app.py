import re
import anthropic
import streamlit as st

client = anthropic.Anthropic()

# ---------- Retrieval (same idea as rag.py) ----------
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


SYSTEM_PROMPT = (
    "You are a friendly customer support assistant. Answer using ONLY the "
    "excerpts provided. If the answer is not in the excerpts, say you don't "
    "have that information. Do not guess. Keep answers short and clear."
)

# ---------- The web page ----------
st.set_page_config(page_title="Brightway Support", page_icon="💡")
st.title("Brightway Support Assistant")
st.caption("Answers come from our company documents.")

# Streamlit re-runs this whole script on every interaction,
# so the chat history has to be stored in session_state.
if "history" not in st.session_state:
    st.session_state.history = []


def show_sources(sources):
    if sources:
        with st.expander("Sources used"):
            for number, chunk_text in sources:
                st.write(f"**Source {number}:** {chunk_text}")


# Redraw the conversation so far
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        show_sources(msg.get("sources"))

# The chat box at the bottom of the page
question = st.chat_input("Ask a question about our policies...")

if question:
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    ids = find_relevant(question)
    sources = [(i + 1, chunks[i]) for i in ids]

    if not ids:
        answer = "Sorry, I couldn't find anything about that in our documents."
    else:
        context = "\n\n".join(f"[Source {i + 1}]\n{chunks[i]}" for i in ids)
        prompt = f"Excerpts:\n\n{context}\n\nQuestion: {question}"
        with st.spinner("Thinking..."):
            response = client.messages.create(
                model="claude-sonnet-5-5",
                max_tokens=1500,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
        answer = "".join(b.text for b in response.content if b.type == "text")

    with st.chat_message("assistant"):
        st.write(answer)
        show_sources(sources)

    st.session_state.history.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
