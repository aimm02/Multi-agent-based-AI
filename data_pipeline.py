import os
import pandas as pd
import shutil
from sqlalchemy import create_engine
from langchain_community.document_loaders import PyPDFLoader
from langchain_experimental.text_splitter import SemanticChunker
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# Konfigurasi penyimpanan database
DB_DIR = "database"
VECTOR_DB_PATH = "database/chroma_db"
SQL_DB_PATH = f"sqlite:///database/operasional.db"

def run_hybrid_pipeline():
    print("\nMemulai Proses Pembuatan Hybrid Database")

    # Menghapus database lama jika ada
    if os.path.exists(DB_DIR):
        shutil.rmtree(DB_DIR)
    os.makedirs(DB_DIR)
    
    # Proses Embedding
    print("\nMenghubungkan ke Model Embedding Qwen2.5-0.5B...")
    embeddings = HuggingFaceEmbeddings(
        model_name="Qwen/Qwen2.5-0.5B",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    # Proses Vector Database 
    try:
        print("\nMembaca file deskripsi_produk_material.pdf...")
        loader = PyPDFLoader("datasets/deskripsi_produk_material.pdf")
        docs = loader.load()
        
    # Proses Semantic Chunking
        print("\nMelakukan Semantic Chunking...")
        text_splitter = SemanticChunker(embeddings, breakpoint_threshold_type="percentile")
        splits = text_splitter.split_documents(docs)

        print(f"\nMenyimpan {len(splits)} potongan data ke Vector Database (Chroma)")
        Chroma.from_documents(
            documents=splits, 
            embedding=embeddings, 
            persist_directory=VECTOR_DB_PATH
        )
    except Exception as e:
        print(f"ERROR PDF/Vector: {e}")

    # Proses SQL Database
    try:
        print("\nMemproses CSV ke SQL Database: dataset_operasional.csv...")
        df = pd.read_csv("datasets/dataset_operasional.csv")

        # Merapikan nama kolom agar mudah dibaca SQL
        df.columns = [c.replace(' ', '_').lower() for c in df.columns]
        
        engine = create_engine(SQL_DB_PATH)
        df.to_sql('stok_harga', engine, if_exists='replace', index=False)
        print(f"\nBerhasil memasukkan {len(df)} baris data ke tabel SQLite.")
    except Exception as e:
        print(f"\nERROR CSV/SQL: {e}")

    print("Agentic Rag Pipeline Selesai")

if __name__ == "__main__":
    run_hybrid_pipeline()