from tools import tool_product_rag
from state import AgentState

def dokumen_node(state: AgentState):
    print("Agent Dokumen menelusuri spesifikasi material di Vector Database (PDF)...")
    query = state["messages"][0].content
    
    hasil_vektor = tool_product_rag.invoke(query)
    print("Konteks semantik berhasil diekstrak.")
    
    return {"raw_data": f"Data Dokumen: {hasil_vektor}"}