# Simple RAG Pipeline (NotebookLM Clone)

This is a local RAG application built with Streamlit, LangChain, and Google Gemini.

## Prerequisites
- Python 3.9+
- A Google Cloud API Key (with access to Gemini models)

## How to Run in VS Code

1.  **Open the Project**:
    - Open VS Code.
    - Go to **File > Open Folder**.
    - Select this folder: `c:\Projects\RAG-Pipeline`.

2.  **Open Terminal**:
    - Go to **Terminal > New Terminal** (or press `` Ctrl+` ``).

3.  **Install Dependencies** (First time only):
    ```powershell
    python -m pip install -r requirements.txt
    ```
    *(If you just installed them, you can skip this)*

4.  **Run the App**:
    ```powershell
    python -m streamlit run app.py
    ```

5.  **Use the App**:
    - The app will open in your browser (usually `http://localhost:8501`).
    - Enter your **Google API Key** in the sidebar.
    - Upload your PDF/TXT files.
    - Click **Process Documents**.
    - Chat!

## Troubleshooting
- **Command not found?**: Try using `py -m streamlit run app.py` or ensure Python is in your system PATH.
- **Model 404 Error?**: Use the "Check Available Models" button in the app to find a valid model name for your API key.
