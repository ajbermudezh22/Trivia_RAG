import os
from dotenv import load_dotenv
import streamlit as st

# Load environment variables
load_dotenv()
os.environ.setdefault("USER_AGENT", "RAG-Trivia-App/1.0")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    st.error("Please set OPENAI_API_KEY environment variable in your .env file.")
    st.stop()
