import os
import tempfile
import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from config import OPENAI_API_KEY
from pypdf import PdfReader

@st.cache_resource
def get_llm():
    return ChatOpenAI(
        model="gpt-4o",
        api_key=OPENAI_API_KEY,
        temperature=0.7, 
    )

@st.cache_resource
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

def process_pdf(uploaded_file):
    """
    Saves uploaded file to temp, loads it, and splits it.
    Returns the list of document chunks and the FAISS vector store.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    try:
        # Check page count
        reader = PdfReader(tmp_path)
        if len(reader.pages) > 200:
            st.error(f"Document has {len(reader.pages)} pages. Please upload a document with 200 pages or fewer.")
            return None, None

        loader = PyPDFLoader(tmp_path)
        docs = loader.load()
        
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(docs)
        
        # Create Vector Store (optional for this specific flow, but good for validation)
        embeddings = get_embeddings()
        vectorstore = FAISS.from_documents(documents=splits, embedding=embeddings)
        
        return splits, vectorstore
    except Exception as e:
        st.error(f"Error processing PDF: {e}")
        return None, None
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
