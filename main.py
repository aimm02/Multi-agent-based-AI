from graph import app
from langchain_core.messages import HumanMessage

def main():
    print("Agentic Multi-Agent System")

    while True:
        query = input("\nUser : ")
        if query.lower() in ['exit', 'quit', 'keluar']:
            print("Sistem dimatikan.")
            break
        
        # State Awal
        inisial_state = {
            "messages": [HumanMessage(content=query)], 
            "raw_data": "",
            "validation_status": "",
            "loop_count": 0
        }

        jawaban_ai = "Sistem gagal memproses."
        
        # Stream proses agar LOG terlihat berurutan
        for output in app.stream(inisial_state, config={"recursion_limit": 15}):
            for node_name, node_state in output.items():
                if node_name == "Supervisor" and node_state.get("next_agent") == "FINISH":
                    jawaban_ai = node_state["messages"][-1].content

        print(f"\nJawaban Akhir Agent : \n{jawaban_ai}")

if __name__ == "__main__":
    main()