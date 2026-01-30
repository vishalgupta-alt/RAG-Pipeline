import os
import tempfile
from typing import List

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferMemory
from langchain_core.documents import Document

class RAGEngine:
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-flash"):
        self.api_key = api_key
        if not api_key:
            raise ValueError("API Key is required")
        
        # Configure Google API
        os.environ["GOOGLE_API_KEY"] = api_key
        


        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=0.3, google_api_key=api_key)
        self.vector_store = None
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        self.chain = None

    def process_files(self, files) -> str:
        """
        Process uploaded files, create embeddings, and initialize vector store.
        Returns a success message or error string.
        """
        documents = []
        
        try:
            for file in files:
                # Create a temporary file to save the uploaded content
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.name)[1]) as tmp_file:
                    tmp_file.write(file.getvalue())
                    tmp_path = tmp_file.name

                try:
                    # Load document based on file type
                    if file.name.lower().endswith('.pdf'):
                        loader = PyPDFLoader(tmp_path)
                        documents.extend(loader.load())
                    elif file.name.lower().endswith('.txt'):
                        loader = TextLoader(tmp_path)
                        documents.extend(loader.load())
                    else:
                        # For now, skip unsupported files or add simple text reading
                        pass
                finally:
                    # Clean up temp file
                    os.remove(tmp_path)

            if not documents:
                return "No valid documents found to process."

            # Split text
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                separators=["\n\n", "\n", " ", ""]
            )
            splits = text_splitter.split_documents(documents)

            # Create Vector Store
            # Using FAISS for simpler local setup without build tools
            self.vector_store = FAISS.from_documents(
                documents=splits,
                embedding=self.embeddings
            )

            # Create Chain
            self.chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 5}),
                memory=self.memory,
                return_source_documents=True,
                verbose=True
            )

            return f"Successfully processed {len(documents)} pages/documents into {len(splits)} chunks."

        except Exception as e:
            return f"Error processing files: {str(e)}"

    def chat(self, query: str):
        """
        Ask a question to the processed documents.
        """
        if not self.chain:
            return {"answer": "Please process documents first.", "source_documents": []}
        
        result = self.chain.invoke({"question": query})
        return result
