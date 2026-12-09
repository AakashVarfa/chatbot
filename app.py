import streamlit as st
from src.rag import answer_question, collection_stats
from src.config import CHAT_MODEL, EMBEDDING_MODEL, OLLAMA_BASE_URL

st.set_page_config(page_title="E-commerce Policy Assistant", page_icon="🛍️", layout="centered")
st.title("🛍️ E-commerce Policy Assistant")
st.caption("Ask questions about exchange, account help, payment refunds, returns, and shipping.")

with st.sidebar:
    st.header("Configuration")
    # st.write(f"**Chat model:** `{CHAT_MODEL}`")
    #st.write(f"**Embedding model:** `{EMBEDDING_MODEL}`")
    # st.write(f"**Ollama URL:** `{OLLAMA_BASE_URL}`")
    #try:
      #  count = collection_stats()
    #    st.metric("Indexed policy chunks", count)
    #except Exception:
    #    st.warning("Policy index not available yet. Run `python ingest.py` after adding PDFs.")
    st.markdown("---")
    st.markdown("**Setup:** add your PDFs to `data/policies/`, then run `python ingest.py`.")

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Hello! I can help you understand our e-commerce policies. Ask me about returns, refunds, exchanges, shipping, delivery, or account help."
    }]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Policy sources"):
                for source in message["sources"]:
                    st.markdown(f"- **{source['file']}**, page {source['page']}")

question = st.chat_input("Ask a question about an e-commerce policy...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching policy documents and generating an answer..."):
            try:
                result = answer_question(question)
                st.markdown(result["answer"])
                if result["sources"]:
                    with st.expander("Policy sources", expanded=True):
                        for source in result["sources"]:
                            st.markdown(f"- **{source['file']}**, page {source['page']}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"]
                })
            except Exception as exc:
                msg = f"Something went wrong: {exc}\n\nCheck that Ollama is running, the models are downloaded, and you have indexed your policy PDFs."
                st.error(msg)
                st.session_state.messages.append({"role": "assistant", "content": msg})
