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
        else:
            jawaban = llm.invoke([prompt_jawaban, HumanMessage(content=f"User: {query}\nData Sistem: {raw}")]).content
            
        return {"messages": [AIMessage(content=jawaban)], "next_agent": "FINISH"}

    # JIKA Belum Lulus Validasi
    print("\nAgent Supervisor menganalisis pertanyaan dan menentukan rute pencarian data...")
    
    catatan = f"Hindari Kesalahan Ini : {feedback}" if feedback else ""
    system_prompt = SystemMessage(content=f"""Anda adalah AI Router Sistem.
    Tugas: Mengklasifikasikan pertanyaan user ke salah satu agen spesifik.
    
    ATURAN KLASIFIKASI:
    - RUTE 'Operasional': Pilih ini jika user menanyakan angka operasional seperti harga, stok, ketersediaan barang, modal, keuntungan, total biaya, atau melakukan perhitungan jumlah barang.
    - RUTE 'Dokumen': Pilih ini jika user menanyakan informasi tekstual atau deskripsi seperti spesifikasi, bahan material, ukuran, fungsi, cara pakai, garansi, atau detail produk.
    
    ATURAN MUTLAK: Jawab HANYA dengan satu kata ("Operasional" ATAU "Dokumen") tanpa tanda baca tambahan. {catatan}""")
    
    respon = llm.invoke([system_prompt, HumanMessage(content=query)]).content.strip()
    
    next_agent = "Dokumen" if "dokumen" in respon.lower() else "Operasional"
    print(f"\nKeputusan Rute : Diarahkan ke Agen {next_agent}")
    
    return {"next_agent": next_agent, "loop_count": loop_count + 1}