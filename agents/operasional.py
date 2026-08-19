import re
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from tools import tool_warehouse_sql, tool_finance_calculator
from state import AgentState

llm = ChatOllama(model="qwen2.5:3b", temperature=0)

def operasional_node(state: AgentState):
    print("\nAgent Operasional membaca database SQL dan menyiapkan kalkulasi...")
    query = state["messages"][0].content
    
    # Generate Query SQL
    sys_sql = SystemMessage(content="""Anda adalah AI Data Engineer untuk database SQLite.
    Tabel yang tersedia: 'stok_harga'.
    Kolom yang tersedia: 'nama_barang', 'stok', 'harga_jual', 'harga_modal'.

    ATURAN MUTLAK:
    1. Output HANYA berupa query SQL murni. DILARANG memberikan teks penjelasan, markdown, atau basa-basi.
    2. DILARANG menggunakan fungsi agregasi atau operasi matematika (SUM, COUNT, +, -, *, /) di dalam SQL.
    3. WAJIB gunakan klausa LIKE '%[kata_kunci]%' untuk pencarian nama barang yang fleksibel.
    4. Ekstrak nama produk dari pertanyaan user dan jadikan kata kunci pencarian.

    POLA QUERY:
    - 1 Entitas: SELECT harga_jual FROM stok_harga WHERE nama_barang LIKE '%[Entitas]%' LIMIT 1;
    - Multi-Entitas: SELECT nama_barang, harga_jual FROM stok_harga WHERE nama_barang LIKE '%[Entitas 1]%' OR nama_barang LIKE '%[Entitas 2]%';
    """)
    
    raw_response = llm.invoke([sys_sql, HumanMessage(content=query)]).content.strip()
    
    # Ekstraksi Query SQL menggunakan Regex
    match = re.search(r'(SELECT.*?(?:;|\n|$))', raw_response, re.IGNORECASE)
    if match:
        sql_query = match.group(1).replace("```sql", "").replace("```", "").strip()
        if not sql_query.endswith(";"):
            sql_query += ";"
    else:
        sql_query = raw_response.replace("```sql", "").replace("```", "").strip() + ";"
        
    print(f"\nMengeksekusi SQL: {sql_query}")
    
    # Mengambil data dari Database SQL
    data_sql = tool_warehouse_sql.invoke(sql_query)
    print(f"\nHasil Dari Database: {data_sql}")
    
    # Kata Kunci Matematika
    math_keywords = ["total", "profit", "selisih", "*", "terjual", "pendapatan", "pcs", "buah", "jumlah", "kali", "+", "-"]
    
    if any(keyword in query.lower() for keyword in math_keywords):
        print("\nInstruksi perhitungan terdeteksi, memicu Kalkulator...")
        
        # Generate Rumus Kalkulator
        sys_calc = SystemMessage(content="""Anda adalah AI Pengekstrak Rumus Matematika.
        Tugas: Mengubah teks pertanyaan dan data mentah menjadi rumus matematika absolut.

        ATURAN MUTLAK:
        1. Output HANYA berupa rumus angka (contoh: 50000*5).
        2. DILARANG menulis teks, mata uang (Rp), koma pemisah ribuan, atau spasi.
        3. Identifikasi 'Harga' dari Data DB dan kalikan/jumlahkan dengan 'Kuantitas' dari pertanyaan user.

        POLA RUMUS:
        - Jika 1 barang: [Harga]*[Kuantitas]
        - Jika banyak barang: ([Harga A]*[Kuantitas A])+([Harga B]*[Kuantitas B])
        """)
        
        rumus = llm.invoke([sys_calc, HumanMessage(content=f"Query: {query}\nData DB: {data_sql}")]).content.strip()
        
        # Membersihkan rumus
        rumus_clean = re.sub(r'[^\d\+\-\*\/\(\)\.]', '', rumus)
        print(f"\nRumus Kalkulator: {rumus_clean}")
        
        # Eksekusi kalkulasi numerik Function Calling
        hasil_hitung = tool_finance_calculator.invoke(rumus_clean)
        try:
            formatted_hitung = f"{int(hasil_hitung):,}".replace(",", ".")
        except:
            formatted_hitung = hasil_hitung
        
        # Optimasi
        hasil_akhir = f"Total hasil perhitungan matematika untuk memenuhi pertanyaan tersebut adalah sebesar: Rp {formatted_hitung}"
        
    else:
        clean_data = str(data_sql).replace("[", "").replace("]", "").replace("(", "").replace(")", "").replace(",", "").strip()
        
        if clean_data and clean_data != "None":
            hasil_akhir = f"Informasi data mentah yang ditemukan pada database untuk memenuhi pertanyaan tersebut adalah : {clean_data}"
        else:
            hasil_akhir = "Data tidak ditemukan di dalam database."

    return {"raw_data": hasil_akhir}