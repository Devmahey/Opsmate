import streamlit as st
import os
from dotenv import load_dotenv
from networkx.algorithms.distance_measures import center
from openai import OpenAI
from huggingface_hub import login
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredExcelLoader
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import shutil
import atexit



# Redirect if not logged in
if not st.session_state.get("authentication_status"):
    st.warning("You must be logged in to access this page.")
    st.stop()

# Show user info
st.sidebar.image('Company_Logo', use_container_width=True)

st.sidebar.success(f"Welcome {st.session_state['name']} ({st.session_state['role']})")
if st.sidebar.button("Logout"):
    st.cache_resource.clear()  # Clears @st.cache_resource cached functions
    st.session_state.pop("chat_history", None)  # Optional: Clear chat history
    for key in ["authentication_status", "username", "name", "role"]:
        st.session_state[key] = None if key == "authentication_status" else ""
    st.success("You have been logged out.")
    st.rerun()

# Load API Keys
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="api-key",
)
login(token="HF-Token")
persist_directory = "./sql_chroma_db"

# Cleanup function to purge vector store on exit
def cleanup_chroma_db():
    if os.path.exists(persist_directory):
        shutil.rmtree(persist_directory)
        print(f"✅ {persist_directory} has been deleted on exit.")

atexit.register(cleanup_chroma_db)
embedding = FastEmbedEmbeddings()

def ingest_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    loader = {
        ".pdf": PyPDFLoader,
        ".docx": Docx2txtLoader,
        ".xlsx": UnstructuredExcelLoader,
    }.get(ext)
    if not loader:
        return 0, 0, f"❌ Unsupported file type: {ext}"

    pages = loader(file_path).load_and_split()
    chunks = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=100).split_documents(pages)
    Chroma.from_documents(chunks, embedding=embedding, persist_directory=persist_directory)
    return len(chunks), len(pages), "✅ Ingestion successful."

@st.cache_resource
def load_retriever():
    vector_store = Chroma(persist_directory=persist_directory, embedding_function=embedding)
    return vector_store.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"k": 3, "score_threshold": 0.3},
    )

# Ingestion only for admin
if st.session_state["role"] == "admin":
    with st.sidebar:
        st.title("📥 Admin Ingestion")
        st.markdown("Upload `.pdf`, `.docx`, or `.xlsx` to store in vector DB.")
        file_path = st.text_input("Enter full file path:")
        if st.button("Ingest"):
            if os.path.exists(file_path):
                chunks, pages, status = ingest_file(file_path)
                st.success(f"{status} Pages: {pages}, Chunks: {chunks}")
            else:
                st.error("❌ File not found.")

# Chat UI
col1, col2 = st.columns([3, 13])
with col1:
    st.image('app_logo', width=140)
with col2:
    st.title("Chat with your Operations Mate")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.chat_input("Ask something about your document...")

if user_input:
    retriever = load_retriever()
    context_docs = retriever.get_relevant_documents(user_input)
    context_text = "\n\n".join(doc.page_content for doc in context_docs).strip()

    history_prompt = ""
    for entry in st.session_state.chat_history[-5:]:
        history_prompt += f"User: {entry['user']}\nAI: {entry['ai']}\n"

    if not context_text:
        response = "I don't know the answer to this."
        st.warning("⚠️ No relevant context found.")
    else:
        full_prompt = f"""
You are a helpful assistant. Use ONLY the provided context to answer the question.
If the answer is not in the context, respond with: "I don't know the answer to this."

{history_prompt}
Question: {user_input}

Context:
{context_text}

Answer:
        """.strip()

        completion = client.chat.completions.create(
            model="meta-llama/llama-3.3-70b-instruct:free",
            messages=[{"role": "user", "content": full_prompt}],
        )
        response = completion.choices[0].message.content.strip()

    st.session_state.chat_history.append({
        "user": user_input,
        "ai": response
    })

for entry in st.session_state.chat_history:
    with st.chat_message("user"):
        st.markdown(entry["user"])
    with st.chat_message("assistant"):
        st.markdown(entry["ai"])
