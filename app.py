import streamlit as st

from pipeline import answer_question
from retrieval import chunks

st.set_page_config(page_title="Brightway Support", page_icon="💡")
st.title("Brightway Support Assistant")
st.caption("Answers come from our company documents.")

# Streamlit re-runs this whole script on every interaction,
# so the chat history has to be stored in session_state.
if "history" not in st.session_state:
    st.session_state.history = []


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
