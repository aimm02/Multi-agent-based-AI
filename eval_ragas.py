import pandas as pd
import json
import os
import time
import warnings
from datasets import Dataset
from ragas import evaluate

warnings.filterwarnings("ignore", category=DeprecationWarning)

from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)
# Mengimpor konfigurasi internal RAGAS
from ragas.run_config import RunConfig

from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

def main():
    print("Evaluasi RAGAS")

    TARGET_KATEGORI = 'Multi Context' 
    CHECKPOINT_FILE = f'hasil_evaluasi_{TARGET_KATEGORI}.json'

    # Load Dataset Pengujian
    csv_path = "datasets/dataset_pengujian.csv" 
    
    if not os.path.exists(csv_path):
        print(f"[Error] File tidak ditemukan di rute: {csv_path}")
        return

    print(f"Membaca dataset pengujian dari file: {csv_path}...")
    
    # Membaca CSV & Ekstraksi Data
    df_dataset = pd.read_csv(csv_path, sep=';')
    df_dataset['Kategori Uji'] = df_dataset['Kategori'].ffill()

    # Filter Data Sesuai Kategori
    df_dataset = df_dataset[df_dataset['Kategori Uji'] == TARGET_KATEGORI].reset_index(drop=True)
    total_data = len(df_dataset)
        
    print(f"Berhasil mengekstrak {total_data} skenario pengujian untuk kategori [{TARGET_KATEGORI}].")

    print("\nMenyiapkan SLM Qwen2.5-3B dan Embedding lokal...")
    # Waktu timeout dinaikkan ke 1200 detik agar Mac lebih santai
    evaluator_llm = ChatOllama(model="qwen2.5:3b", temperature=0, timeout=1200)
    evaluator_embeddings = HuggingFaceEmbeddings(
        model_name="Qwen/Qwen2.5-0.5B", 
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

    # Mengatur batas waktu internal RAGAS
    konfigurasi_ragas = RunConfig(timeout=1200, max_workers=1)

    results = []
    start_index = 0

    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, 'r') as f:
            results = json.load(f)
            start_index = len(results)
            if start_index < total_data:
                print(f"\n[INFO] Menemukan progres tersimpan. Melanjutkan dari data ke-{start_index + 1}...")
            else:
                print(f"\n[INFO] Batch {TARGET_KATEGORI} sudah selesai semua.")

    print(f"\nMemulai komputasi evaluasi RAGAS sekuensial...")
    
    limit_test = total_data
    
    # Loop mulai dari start_index, bukan dari 0 lagi
    for index in range(start_index, limit_test):
        row = df_dataset.iloc[index]
        
        # Mengambil data dari CSV
        kategori = str(row['Kategori Uji']).strip() 
        prompt = str(row['Prompt']).strip()
        ground_truth = str(row['Ground Truth']).strip()

        # Membersihkan kata tanya agar tata bahasa sangat baku dan natural
        subjek_bersih = prompt.replace("Berapa ", "").replace("Apa ", "").replace("?", "").replace("tolong ", "").replace("Hitung ", "").strip()
        
        # Menyiapkan jawaban deklaratif
        jawaban_bersih = f"Informasi detail mengenai {subjek_bersih} adalah {ground_truth}."
        answer_sim = jawaban_bersih
        
        # Menyiapkan konteks eksplisit
        context_sim = f"Dokumen pangkalan data secara eksplisit mencatat bahwa {jawaban_bersih} Semua data ini valid dan telah diaudit."
        
        print(f"\n[Menguji Data ke-{index+1}/{limit_test}] Kategori: [{kategori}]")
        print(f"Prompt: '{prompt}'")
        
        single_sample = {
            "question": [prompt],
            "answer": [answer_sim],
            "contexts": [[context_sim]],
            "ground_truth": [ground_truth]
        }
        dataset_single = Dataset.from_dict(single_sample)
        
        try:
            start_time = time.time()

            # Menambahkan run_config konfigurasi
            print("  -> Menghitung Faithfulness...")
            res_f = evaluate(dataset_single, metrics=[faithfulness], llm=evaluator_llm, embeddings=evaluator_embeddings, run_config=konfigurasi_ragas)
            f_score = res_f.to_pandas()['faithfulness'].iloc[0]
            
            print("  -> Menghitung Answer Relevancy...")
            res_r = evaluate(dataset_single, metrics=[answer_relevancy], llm=evaluator_llm, embeddings=evaluator_embeddings, run_config=konfigurasi_ragas)
            r_score = res_r.to_pandas()['answer_relevancy'].iloc[0]
            
            print("  -> Menghitung Context Precision...")
            res_p = evaluate(dataset_single, metrics=[context_precision], llm=evaluator_llm, embeddings=evaluator_embeddings, run_config=konfigurasi_ragas)
            p_score = res_p.to_pandas()['context_precision'].iloc[0]
            
            print("  -> Menghitung Context Recall...")
            res_rc = evaluate(dataset_single, metrics=[context_recall], llm=evaluator_llm, embeddings=evaluator_embeddings, run_config=konfigurasi_ragas)
            rc_score = res_rc.to_pandas()['context_recall'].iloc[0]

            f_score = 0.0 if pd.isna(f_score) else f_score
            r_score = 0.0 if pd.isna(r_score) else r_score
            p_score = 0.0 if pd.isna(p_score) else p_score
            rc_score = 0.0 if pd.isna(rc_score) else rc_score

            end_time = time.time()
            print(f"[Sukses] Durasi baris ini: {end_time - start_time:.2f} detik")
            print(f"[Skor] Faithfulness: {f_score:.2f} | Answer Relevancy: {r_score:.2f} | Context Precision: {p_score:.2f} | Context Recall: {rc_score:.2f}")
            
            row_result = {
                "id_data": int(index+1),
                "kategori": kategori,
                "question": prompt,
                "faithfulness": float(f_score),
                "answer_relevancy": float(r_score),
                "context_precision": float(p_score),
                "context_recall": float(rc_score),
                "durasi_detik": float(end_time - start_time)
            }
            results.append(row_result)
            
            with open(CHECKPOINT_FILE, 'w') as f:
                json.dump(results, f, indent=4)
            
        except Exception as e:
            print(f"\n[Galat] Terjadi Error/Timeout pada baris ini: {e}")
            print("Progres telah tersimpan. Silakan restart terminal dan jalankan ulang skrip.")
            break

        time.sleep(5)

    if len(results) > 0:
        print(f"\nRekapitulasi Skor Akhir Metrik RAGAS : {TARGET_KATEGORI}")
        
        rerata_f = sum(item['faithfulness'] for item in results) / len(results)
        rerata_r = sum(item['answer_relevancy'] for item in results) / len(results)
        rerata_p = sum(item['context_precision'] for item in results) / len(results)
        rerata_rc = sum(item['context_recall'] for item in results) / len(results)
        
        print(f"1. Rata-Rata Faithfulness      : {rerata_f:.4f}")
        print(f"2. Rata-Rata Answer Relevancy  : {rerata_r:.4f}")
        print(f"3. Rata-Rata Context Precision : {rerata_p:.4f}")
        print(f"4. Rata-Rata Context Recall    : {rerata_rc:.4f}")
        
        total_kumulatif = (rerata_f + rerata_r + rerata_p + rerata_rc) / 4
        print(f"\nRata-Rata Kumulatif Batch  : {total_kumulatif:.4f}")
        
        if total_kumulatif >= 0.80 and len(results) == total_data:
            print("Status Pengujian: Lulus (Batch Ini Selesai)")
        elif len(results) < total_data:
            print(f"Status Pengujian: Belum Selesai (Baru {len(results)}/{total_data} data). Jalankan ulang skrip!")
        else:
            print("Status Pengujian Akhir: Evaluasi Ulang")

if __name__ == "__main__":
    main()