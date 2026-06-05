from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from state import AgentState

llm = ChatOllama(model="qwen2.5:3b", temperature=0)

def validator_node(state: AgentState):
    print("\nAgent Validator mengaudit kebenaran data hasil pencarian...")
    query = state["messages"][0].content
    raw = state.get("raw_data", "")
    
    # Sistem Validasi
    system_prompt = SystemMessage(content="""Anda adalah Auditor Data AI.
    Tugas: Memvalidasi 'Data Sistem' dan merapikannya.

    ATURAN MUTLAK (BERLAKU UNTUK SEMUA DATA):
    1. JIKA Data kosong ([], None, Error), balas: GAGAL | Data tidak ditemukan.
    2. JIKA Data berisi angka mentah, balas: Lulus | [Rangkuman Data].
    3. SANGAT PENTING: DILARANG KERAS mengubah nominal angka asli dari Data Sistem! Dilarang menambah atau mengurangi jumlah angka nol. Pindahkan angka mentah dengan teliti persis seperti aslinya, lalu tambahkan format Rupiah (contoh: angka 10000 WAJIB ditulis Rp10.000).
    """)
    
    respon = llm.invoke([system_prompt, HumanMessage(content=f"User: {query}\nData: {raw}")]).content.strip()

    status = "Lulus" if "LULUS" in respon.upper() else "GAGAL"
    print(f"\nHasil Audit: {status} ({respon})")
    
    return {"validation_status": status, "correction_feedback": respon}