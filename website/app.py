import sys
import os
from flask import Flask, render_template, request, jsonify

folder_utama = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if folder_utama not in sys.path:
    sys.path.append(folder_utama)

# Import Agentic RAG

from graph import app as agent_app 
from langchain_core.messages import HumanMessage

app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return render_template('index.html')

@app_flask.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message')
    
    try:
        # Menyiapkan pertanyaan user
        input_state = {
            "messages": [HumanMessage(content=user_message)]
        }
        
        # Menjalankan Agentic RAG
        output_state = agent_app.invoke(input_state)
        
        # engambil pesan terakhir dari balasan AI
        bot_reply = output_state["messages"][-1].content
        
    except Exception as e:
        bot_reply = f"Maaf, terjadi gangguan pada sistem AI: {str(e)}"
        
    return jsonify({'response': bot_reply})

if __name__ == '__main__':

    app_flask.run(debug=True, port=5000)