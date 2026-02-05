# Infinite Trivia RAG

A Retrieval-Augmented Generation (RAG) Trivia game built with Streamlit, LangChain, and OpenAI. Upload a PDF, and the AI will generate trivia questions based on its content!

## Prerequisites

- Python 3.8 or higher
- An OpenAI API Key

## Setup

1.  **Clone the repository** (if you haven't already).

2.  **Create a virtual environment**:
    ```bash
    # Windows
    python -m venv .venv
    .venv\Scripts\activate

    # Mac/Linux
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables**:
    - Create a file named `.env` in the root directory.
    - Add your OpenAI API key to it:
      ```env
      OPENAI_API_KEY=sk-your-openai-api-key-here
      ```

## Running the App

Run the Streamlit app with the following command:

```bash
streamlit run main.py
```

## Structure

- `main.py`: The entry point for the Streamlit application.
- `config.py`: Configuration and environment variable management.
- `logic.py`: Core game logic (question generation, answer validation).
- `models.py`: Data models using Pydantic.
- `utils.py`: Helper functions for PDF processing and LLM setup.
