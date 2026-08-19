import sqlite3
import pandas as pd
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

def tampilkan_hasil_pipeline():
    print("\nHasil Hybrid Database SQLite")
    try:
        conn = sqlite3.connect("database/operasional.db")
        # Mengambil 10 data
        df = pd.read_sql_query("SELECT * FROM stok_harga LIMIT 10", conn)
        print("\nData berhasil diekstrak dari CSV dan masuk ke SQL:")
        print(df.to_string(index=False))
        conn.close()
    except Exception as e:
        print(f"Gagal membaca SQL: {e}")

    print("\nHasil Semantic Chunking & Embedding (CHROMA DB)")
    try:
        # Load embedding model (harus sama persis dengan yang di data_pipeline)
        embeddings = HuggingFaceEmbeddings(
            model_name="Qwen/Qwen2.5-0.5B",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Load Chroma DB
        vector_db = Chroma(
            persist_directory="database/chroma_db", 
            embedding_function=embeddings
        )
        
        # Mengambil 2 potongan data (chunks) beserta vektor embedding-nya
        data = vector_db.get(limit=2, include=["documents", "embeddings", "metadatas"])
        
        for i in range(len(data['documents'])):
            print(f"\nPotongan Data Ke {i+1}")
            print(f"\nSemantic Chunking :\n{data['documents'][i]}")
            print(f"Sumber File (Metadata):\n{data['metadatas'][i]}")
            
            vektor = data['embeddings'][i]
            print(f"\nProses Embedding :")
            print(f"\nTotal Dimensi Vektor : {len(vektor)} dimensi")
            print(f"\nAngka Vektor : {vektor[:20]}")
            
    except Exception as e:
        print(f"Gagal membaca Vector Database: {e}")

    print("\nProses Pengecekan Selesai")

if __name__ == "__main__":
    tampilkan_hasil_pipeline()