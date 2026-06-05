import os
from langchain_core.tools import tool
from langchain_community.utilities import SQLDatabase
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from sqlalchemy import create_engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")

VECTOR_DB_PATH = os.path.join(DB_DIR, "chroma_db")
SQL_DB_PATH = f"sqlite:///{os.path.join(DB_DIR, 'operasional.db')}"

# Koneksi Database
engine = create_engine(SQL_DB_PATH)
db = SQLDatabase(engine)
embeddings = HuggingFaceEmbeddings(model_name="Qwen/Qwen2.5-0.5B", model_kwargs={'device': 'cpu'}, encode_kwargs={'normalize_embeddings': True})
vector_store = Chroma(persist_directory=VECTOR_DB_PATH, embedding_function=embeddings)

@tool
def tool_warehouse_sql(query: str) -> str:
    """Eksekusi query SQL SQLite untuk tabel stok_harga."""
    try:
        return db.run(query)
    except Exception as e:
        return f"Error SQL : {e}"

@tool
def tool_product_rag(query: str) -> str:
    """Cari informasi spesifikasi material dari Vector Database (PDF)."""
    try:
        docs = vector_store.similarity_search(query, k=2)
        return "\n".join([doc.page_content for doc in docs])
    except Exception as e:
        return f"Error Vector : {e}"

@tool
def tool_finance_calculator(expression: str) -> str:
    """Kalkulator matematika absolut. Hanya menerima rumus angka (contoh: 10 * 15000)."""
    try:
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "Error: Hanya karakter matematika yang diizinkan."
        result = eval(expression, {"builtins": None}, {})
        return str(result)
    except Exception as e:
        return f"Error Kalkulator : {e}"