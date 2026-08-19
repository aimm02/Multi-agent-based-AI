from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from state import AgentState

llm = ChatOllama(model="qwen2.5:3b", temperature=0)

def supervisor_node(state: AgentState):
    query = state["messages"][0].content
    status = state.get("validation_status", "")
    feedback = state.get("correction_feedback", "")
    raw = state.get("raw_data", "")
    loop_count = state.get("loop_count", 0)

    # Jika Data Sudah Lulus Validasi
    if status == "Lulus" or loop_count >= 3:
        print("\nAgent Supervisor merangkum jawaban akhir untuk dikirim ke User...")
        
<<<<<<< HEAD
=======
<<<<<<< HEAD
        # Prompt AI
        prompt_jawaban = SystemMessage(content="""Anda adalah Asisten Virtual Cerdas PT Ade Pasir Berjuang Sakti.
        Tugas Anda adalah merangkum 'Data Sistem' menjadi jawaban akhir yang ramah untuk pengguna.

        ATURAN MUTLAK:
        1. Jawab HANYA berdasarkan 'Data Sistem'. DILARANG KERAS berhalusinasi atau mengarang angka sendiri.
        2. Jika 'Data Sistem' membahas LEBIH DARI SATU barang, pastikan SEMUA barang disebutkan beserta nominalnya masing-masing.
        3. DILARANG merubah nilai angka yang sudah ditetapkan oleh sistem sebelumnya. Gunakan gaya bahasa profesional dan langsung pada intinya.

        POLA UMUM JAWABAN:
        - Input: Data Sistem: "Lulus | Harga [Barang A] Rp[Angka A] dan [Barang B] Rp[Angka B]"
        - Output: "Berdasarkan data pangkalan, harga [Barang A] adalah Rp[Angka A], sedangkan [Barang B] adalah Rp[Angka B]."
        """)
        
        if loop_count >= 3 and status != "Lulus":
            jawaban = f"Mohon maaf, sistem kami kesulitan menemukan data yang valid terkait: '{query}'. Mohon periksa kembali nama barangnya."
=======
>>>>>>> edde42d
        # Prompt AI Perangkum Jawaban
        prompt_jawaban = SystemMessage(content="""Anda adalah Asisten Virtual Cerdas.
        Tugas: Merangkum 'Data Sistem' menjadi jawaban akhir yang natural dan informatif untuk pengguna.

        ATURAN MUTLAK:
        1. Jawab HANYA berdasarkan 'Data Sistem' yang diberikan. DILARANG KERAS berhalusinasi, menebak, atau mengarang informasi.
        2. Jika 'Data Sistem' berisi lebih dari satu entitas, sebutkan semuanya secara jelas.
        3. DILARANG mengubah nominal angka yang sudah ada di 'Data Sistem'. Gunakan format bahasa yang profesional dan mudah dipahami.
        4. DILARANG KERAS menambahkan teks "Penjelasan:", poin-poin (-), atau kalimat tambahan apapun di bawah jawaban utama!
        5. Output HANYA boleh berupa 1-2 kalimat langsung pada intinya.
        """)
        
        if loop_count >= 3 and status != "Lulus":
            jawaban = f"Mohon maaf, sistem kami kesulitan menemukan data yang valid terkait: '{query}'. Mohon periksa kembali kueri Anda."
<<<<<<< HEAD
=======
>>>>>>> Initial commit
>>>>>>> edde42d
        else:
            jawaban = llm.invoke([prompt_jawaban, HumanMessage(content=f"User: {query}\nData Sistem: {raw}")]).content
            
        return {"messages": [AIMessage(content=jawaban)], "next_agent": "FINISH"}

    # JIKA Belum Lulus Validasi
    print("\nAgent Supervisor menganalisis pertanyaan dan menentukan rute pencarian data...")
    
    catatan = f"Hindari Kesalahan Ini : {feedback}" if feedback else ""
<<<<<<< HEAD
=======
<<<<<<< HEAD
    system_prompt = SystemMessage(content=f"""Anda adalah Supervisor Router.
    PILIH SATU RUTE BERDASARKAN INTENSI PERTANYAAN USER:
    
    - POLA 1 (Angka/Kuantitas): Jika ada kata 'harga', 'stok', 'modal', 'jual', 'profit', 'total', 'berapa', 'selisih', ATAU ada kata yang menyebut nominal jumlah (misal: 3 pcs, 5 buah, 10 biji) -> WAJIB RUTE: Operasional
    
    - POLA 2 (Teks/Deskripsi): Jika ada kata 'spesifikasi', 'material', 'bahan', 'kegunaan', 'ukuran', 'jenis' -> WAJIB RUTE: Dokumen
    
    ATURAN MUTLAK: JAWAB HANYA DENGAN SATU KATA (Operasional ATAU Dokumen) TANPA TITIK DAN TANPA PENJELASAN. {catatan}""")
=======
>>>>>>> edde42d
    system_prompt = SystemMessage(content=f"""Anda adalah AI Router Sistem.
    Tugas: Mengklasifikasikan pertanyaan user ke salah satu agen spesifik.
    
    ATURAN KLASIFIKASI:
    - RUTE 'Operasional': Pilih ini jika user menanyakan angka operasional seperti harga, stok, ketersediaan barang, modal, keuntungan, total biaya, atau melakukan perhitungan jumlah barang.
    - RUTE 'Dokumen': Pilih ini jika user menanyakan informasi tekstual atau deskripsi seperti spesifikasi, bahan material, ukuran, fungsi, cara pakai, garansi, atau detail produk.
    
    ATURAN MUTLAK: Jawab HANYA dengan satu kata ("Operasional" ATAU "Dokumen") tanpa tanda baca tambahan. {catatan}""")
<<<<<<< HEAD
=======
>>>>>>> Initial commit
>>>>>>> edde42d
    
    respon = llm.invoke([system_prompt, HumanMessage(content=query)]).content.strip()
    
    next_agent = "Dokumen" if "dokumen" in respon.lower() else "Operasional"
    print(f"\nKeputusan Rute : Diarahkan ke Agen {next_agent}")
    
    return {"next_agent": next_agent, "loop_count": loop_count + 1}