import streamlit as st

from pipeline import answer_question
from retrieval import chunks

MAX_QUESTIONS = 10   # per browser session
MAX_LENGTH = 300     # characters per question

st.set_page_config(page_title="Brightway Support", page_icon="💡")
st.title("Brightway Support Assistant")
st.caption("Answers come from our company documents.")

if "history" not in st.session_state:
    st.session_state.history = []
if "count" not in st.session_state:
    st.session_state.count = 0


def show_sources(ids):
    if ids:
        with st.expander("Sources used"):
            for i in ids:
                st.write(f"**Source {i + 1}:** {chunks[i]}")


for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        show_sources(msg.get("ids"))

question = st.chat_input("Ask a question about our policies...")

if question:
    if len(question) > MAX_LENGTH:
        st.warning(f"Please keep questions under {MAX_LENGTH} characters.")
    elif st.session_state.count >= MAX_QUESTIONS:
        st.warning("You've reached the question limit for this session.")
    else:
        st.session_state.count += 1
        st.session_state.history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.spinner("Thinking..."):
            answer, ids = answer_question(question)

        with st.chat_message("assistant"):
            st.write(answer)
            show_sources(ids)

        st.session_state.history.append(
            {"role": "assistant", "content": answer, "ids": ids}
        )
