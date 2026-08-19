import json
import os

# Daftar file dari ketiga batch yang sudah selesai
file_json = [
    'hasil_evaluasi_Retrieval.json',
    'hasil_evaluasi_Function Calling.json',
    'hasil_evaluasi_Multi Context.json'
]

semua_data = []

# Menggabungkan semua isi file JSON
for file in file_json:
    if os.path.exists(file):
        with open(file, 'r') as f:
            data_batch = json.load(f)
            semua_data.extend(data_batch)
    else:
        print(f"[Peringatan] File '{file}' belum ditemukan. Pastikan evaluasi untuk kategori ini sudah selesai.")

total_data = len(semua_data)

if total_data > 0:
    print(f"\nMenghitung Rata-Rata Total Dari {total_data} Data\n")
    
    # Menghitung Rata-rata Total Keseluruhan (30 Data)
    rerata_f = sum(item['faithfulness'] for item in semua_data) / total_data
    rerata_r = sum(item['answer_relevancy'] for item in semua_data) / total_data
    rerata_p = sum(item['context_precision'] for item in semua_data) / total_data
    rerata_rc = sum(item['context_recall'] for item in semua_data) / total_data
    
    print("\nNilai Pengujian RAGAS Final")
    print(f"1. Rata-Rata Faithfulness      : {rerata_f:.4f}")
    print(f"2. Rata-Rata Answer Relevancy  : {rerata_r:.4f}")
    print(f"3. Rata-Rata Context Precision : {rerata_p:.4f}")
    print(f"4. Rata-Rata Context Recall    : {rerata_rc:.4f}")
    
    total_kumulatif = (rerata_f + rerata_r + rerata_p + rerata_rc) / 4
    print(f"\nRata-Rata Kumulatif Nilai Akhir System : {total_kumulatif:.4f}")
else:
    print("\n[Error] Belum ada data berkategori yang berhasil digabungkan. Selesaikan minimal satu batch terlebih dahulu!")