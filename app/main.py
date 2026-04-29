import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import tempfile
import streamlit as st

from src.rag.pipeline import RAGPipeline

st.set_page_config(page_title="Research Assistant", page_icon="📚", layout="wide")


@st.cache_resource
def get_pipeline() -> RAGPipeline:
    return RAGPipeline(persist_dir="./data/chroma")


pipeline = get_pipeline()

st.title("📚 Research Assistant")
st.caption("Faça perguntas sobre seus papers e artigos em pt-BR ou English.")

with st.sidebar:
    st.header("Documentos")

    uploaded = st.file_uploader("Upload PDF", type="pdf", accept_multiple_files=True)
    if uploaded:
        for file in uploaded:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(file.read())
                tmp_path = tmp.name
            with st.spinner(f"Indexando {file.name}…"):
                n = pipeline.ingest_file(tmp_path)
                Path(tmp_path).unlink(missing_ok=True)
            st.success(f"{file.name}: {n} chunks indexados")

    sources = pipeline.list_sources()
    if sources:
        st.divider()
        st.subheader("Base de conhecimento")
        for src in sources:
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"- `{src}`")
            if col2.button("🗑", key=f"del_{src}"):
                pipeline.delete_source(src)
                st.rerun()
    else:
        st.info("Nenhum documento indexado ainda.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Fontes consultadas"):
                for src in msg["sources"]:
                    st.markdown(f"- `{src}`")

if question := st.chat_input("Faça uma pergunta sobre seus documentos…"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Buscando e sintetizando…"):
            result = pipeline.query(question)
        st.markdown(result["answer"])
        if result["sources"]:
            with st.expander("Fontes consultadas"):
                for src in result["sources"]:
                    st.markdown(f"- `{src}`")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"],
    })
