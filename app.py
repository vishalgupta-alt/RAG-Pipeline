import streamlit as st
import os
from rag_engine import RAGEngine

# Page Config
st.set_page_config(
    page_title="NotebookLM Clone",
    page_icon="📚",
    layout="wide"
)

# Custom CSS for that "NotebookLM" feel
st.markdown("""
<style>
    .stChatInput {
        position: fixed;
        bottom: 30px;
        width: 70%;
        margin-left: 15%;
        z-index: 1000;
    }
    .main-content {
        margin-bottom: 100px;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("📚 NotebookLM Clone (RAG Pipeline)")

    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        api_key = st.text_input("Enter Google API Key", type="password", help="Get it from aistudio.google.com")
        model_name = st.text_input("Model Name", value="models/gemini-2.0-flash", help="e.g. models/gemini-2.0-flash, models/gemini-1.5-flash")
        
        if st.button("Check Available Models"):
             if not api_key:
                 st.error("Enter API Key first!")
             else:
                 import google.generativeai as genai
                 try:
                     genai.configure(api_key=api_key)
                     models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
                     st.success(f"Found {len(models)} models!")
                     st.json(models)
                 except Exception as e:
                     st.error(f"Error listing models: {e}")

        st.header("Upload Documents")
        uploaded_files = st.file_uploader(
            "Upload PDF or TXT files", 
            type=["pdf", "txt"], 
            accept_multiple_files=True
        )
        
        if st.button("Process Documents"):
            if not api_key:
                st.error("Please enter a Google API Key.")
            elif not uploaded_files:
                st.error("Please upload at least one file.")
            else:
                with st.status("Processing documents...", expanded=True) as status:
                    st.write("Initializing RAG Engine...")
                    try:
                        rag = RAGEngine(api_key=api_key, model_name=model_name)
                        st.write("Reading and splitting files...")
                        result = rag.process_files(uploaded_files)
                        st.write("Creating Embeddings and Vector Store...")
                        if result.startswith("Error") or result.startswith("No valid"):
                            status.update(label="Failed!", state="error", expanded=True)
                            st.error(result)
                        else:
                            st.session_state.rag_engine = rag
                            status.update(label="Complete!", state="complete", expanded=False)
                            st.success(result)
                    except Exception as e:
                        status.update(label="Error!", state="error")
                        st.error(f"An error occurred: {str(e)}")

    # Initialize Chat History
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display Chat History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "sources" in message:
                with st.expander("Sources"):
                    for i, source in enumerate(message["sources"]):
                        st.markdown(f"**Source {i+1}**: {source.metadata.get('source', 'Unknown')}, Page: {source.metadata.get('page', 'N/A')}")
                        st.text(source.page_content[:300] + "...")


    # Chat Input
    if prompt := st.chat_input("Ask something about your documents..."):
        if "rag_engine" not in st.session_state:
            st.error("Please upload and process documents first.")
        else:
            # Add user message to state and display
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Generate response
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                message_placeholder.markdown("Thinking...")
                
                try:
                    response = st.session_state.rag_engine.chat(prompt)
                    answer = response["answer"]
                    sources = response.get("source_documents", [])
                    
                    message_placeholder.markdown(answer)
                    
                    if sources:
                        with st.expander("Sources"):
                             for i, source in enumerate(sources):
                                st.markdown(f"**Source {i+1}**: {source.metadata.get('source', 'Unknown')}, Page: {source.metadata.get('page', 'N/A')}")
                                st.text(source.page_content[:300] + "...")

                    # Add assistant response to state
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "sources": sources
                    })
                    
                except Exception as e:
                    message_placeholder.error(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
