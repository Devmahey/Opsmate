# OpsMate — Secure Role-Based Chat with Document Intelligence

OpsMate is a secure, role-based Streamlit application that allows authenticated users to ingest documents and interact with them through a chat interface. The application uses Retrieval-Augmented Generation (RAG) to provide contextual answers based on the uploaded `.pdf`, `.docx`, or `.xlsx` files. Admin users have access to file ingestion, while viewers can interact with the document through a conversational interface.

## Features

- Role-based user authentication (login, signup, logout)
- Chat with documents using a retrieval-based LLM pipeline
- File ingestion for PDF, DOCX, XLSX (admin-only)
- Vector store powered by Chroma and FastEmbed
- Uses Meta LLaMA via OpenRouter for contextual generation
- Auto-cleans up Chroma DB on exit to conserve space
- Secure password hashing using bcrypt

## File Structure

```
.
├── auth_app.py           # Handles login, signup, logout, session state
├── chat_app.py           # Main chat application (protected route)
├── utils.py              # Password hashing and verification
├── config.yaml           # Stores user credentials and cookie config
├── requirements.txt      # (Optional) Python dependencies
```

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/OpsMate.git
cd OpsMate
```

### Step 2: (Optional) Create and Activate Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

You must also have:
- Tesseract (for OCR-based document parsing if needed)
- Poppler (for PDF parsing on some systems)

### Step 4: Add API Keys

Create a `.env` file in the root directory with the following:

```
OPENAI_API_KEY=your_openrouter_api_key
HUGGINGFACE_TOKEN=your_huggingface_token
```

Or manually load them as in `chat_app.py`.

## Running the Application

### Step 1: Start the App

```bash
streamlit run auth_app.py
```

### Step 2: Access in Browser

Once Streamlit starts, open the local URL it provides (usually http://localhost:8501) in your browser.

### Step 3: Use the App

- Sign up or log in
- Admins can upload files via the sidebar
- Ask questions based on the uploaded content in the chat interface

## config.yaml Structure

```yaml
cookie:
  expiry_days: 30
  key: some_signature_key
  name: some_cookie_name
credentials:
  usernames:
    DevMahey:
      email: dmahey@gmail.com
      name: Dev Mahey
      password: <bcrypt-hashed-password>
      role: admin
```
> Passwords are securely hashed using bcrypt. Never store raw passwords.

## Dependencies

- streamlit
- bcrypt
- openai
- huggingface_hub
- langchain
- chromadb
- python-dotenv
- pyyaml

Make sure to include these in `requirements.txt` or install them manually with pip.

## Security Notes

- API keys should never be hardcoded. Use environment variables or `.env` files.
- Ensure hashed passwords are used in `config.yaml`.
- ChromaDB is deleted on app exit to maintain a clean state.

## Acknowledgments

This project integrates tools from OpenAI (via OpenRouter), Hugging Face, LangChain, ChromaDB, and Streamlit.
