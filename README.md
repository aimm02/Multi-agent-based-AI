# Autonomous Multi-Agent RAG for Enterprise Operational Data

An auditable, local-first **Agentic RAG** system built with **LangGraph**, **ChromaDB**, and **SQLite** to automate operational inventory lookups and deterministic financial calculations for medium-sized enterprises (case study: *PT Ade Pasir Berjuang Sakti*, 355 construction material SKUs).

Designed to run on resource-constrained local hardware using quantized **Qwen2.5-3B** (via Ollama) and **Qwen2.5-0.5B** embeddings under an **Evaluation-Driven Development (EDD)** workflow, achieving a **0.9576 cumulative RAGAS score** across 45 test queries.

---

## Architecture Overview

```mermaid
flowchart TD
    U[User Query<br/>Flask Web UI / CLI] --> S[Supervisor Node<br/>Intent Routing & Final Synthesis]
    
    S -->|Price, Stock, Math, Profit| O[Operational Node<br/>Text-to-SQL + Function Calling]
    S -->|Product Specs / Unstructured| D[Document Node<br/>Semantic Vector Retrieval]
    
    O --> SQL[(SQLite<br/>stok_harga Table)]
    O --> CALC[Calculator Tool<br/>Deterministic Arithmetic]
    D --> VDB[(ChromaDB<br/>Qwen2.5-0.5B Embeddings)]
    
    O --> V[Validator Node<br/>Data Audit & Self-Correction]
    D --> V
    
    V -->|Status: PASS| S
    V -->|Status: FAIL<br/>loop_count < 3| S
    V -->|Max Retries Reached<br/>loop_count >= 3| FALLBACK[Safe Fallback Response<br/>No Hallucination]
    S --> OUT[Final Grounded Response]
```

### Agent Roles
* **Supervisor (`supervisor_node`):** Routes user intent between structured (`Operational`) and unstructured (`Document`) paths, enforces the `loop_count < 3` retry cap, and synthesizes the final response.
* **Operational (`operasional_node`):** Translates natural language into SQLite queries (`stok_harga`) and triggers the deterministic calculator tool when arithmetic keywords are detected.
* **Document (`dokumen_node`):** Retrieves unstructured product descriptions from ChromaDB using `SemanticChunker` splits and `Qwen/Qwen2.5-0.5B` (896-dim) normalized embeddings.
* **Validator (`validator_node`):** Audits retrieved outputs against the user query and triggers LangGraph self-correction loops on empty, malformed, or ungrounded data.

---

## Evaluation Results (RAGAS)

Evaluated using **RAGAS** on **45 operational test queries** spanning three categories (*Retrieval*, *Function Calling*, and *Multi-Context*), against a minimum operational readiness threshold of **0.80**.

| Metric | Score | Threshold | Status |
| :--- | :---: | :---: | :---: |
| **Context Precision** | `1.0000` | `0.80` | Pass |
| **Context Recall** | `1.0000` | `0.80` | Pass |
| **Answer Relevancy** | `0.9305` | `0.80` | Pass |
| **Faithfulness** | `0.9000` | `0.80` | Pass |
| **Cumulative Average** | **`0.9576`** | **`0.80`** | **Pass** |

Raw evaluation logs are stored in the repository JSON files (`eval_function_calling.json`, `eval_multi_context.json`, `eval_retrieval.json` — *rename from `hasil_evaluasi_*.json` for consistency*).

### Baseline Failures & Fixes (EDD Iterations)
1. **Conversational SQL Crashes:** The 3B model emitted prose alongside SQL queries. Fixed via few-shot prompting and regex extraction.
2. **Rigid Intent Routing:** Operational phrasing (*"terjual"*, *"pcs"*, *"pendapatan"*) missed basic math triggers. Fixed by expanding `math_keywords` routing.
3. **SLM Arithmetic Hallucinations:** Direct LLM multiplication produced incorrect values (`148,750 × 6 = 89,250`). Fixed by offloading arithmetic to a deterministic tool call.
4. **Validator Tuple Bias & Infinite Loops:** Raw SQLite tuples `[(148750,)]` triggered repeated rejections. Fixed with symbol stripping and a `loop_count >= 3` circuit breaker.
5. **Pattern Mimicry:** Static numeric examples in system prompts leaked into final answers. Fixed by removing static numeric examples from the Supervisor prompt.

### Known Limitations & Engineering Roadmap
* **Multi-Context Degradation (3B SLM):** On multi-row synthesis queries (e.g., combining two separate SKUs in one calculation), the quantized 3B model occasionally drops or mixes numeric parameters. Production deployment should use structured JSON parameter extraction or a larger routing model.
* **Calculator Sandboxing:** The current prototype uses Python `eval(expression, {"__builtins__": None}, {})`. Planned refactor replaces this with an AST-based arithmetic parser (`ast.parse`) to eliminate code-execution risk.
* **Database Scale:** Currently backed by SQLite + ChromaDB tested on a MacBook Air 2017 (Intel i5, 8 GB RAM). Recommended production stack migrates structured inventory to PostgreSQL.

---

## Quickstart

### Prerequisites
* **Python 3.11+**
* **Ollama** running locally with `qwen2.5:3b`

```bash
# 1. Pull the local SLM
ollama pull qwen2.5:3b

# 2. Clone and set up virtual environment
git clone https://github.com/aimm02/Multi-agent-based-AI.git
cd Multi-agent-based-AI
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Build the Hybrid Database (SQLite + ChromaDB)
python data_pipeline.py

# 5. Run the CLI or Web Prototype (Flask on 127.0.0.1:5000)
python main.py

# 6. Run RAGAS Evaluation
python eval_ragas.py
```

---

## Tech Stack
* **Orchestration:** LangGraph, LangChain
* **Local LLM & Embeddings:** Ollama (`qwen2.5:3b`, `temperature=0`), HuggingFace (`Qwen/Qwen2.5-0.5B`)
* **Hybrid Storage:** SQLite (structured stock/pricing), ChromaDB (semantic vector store)
* **Evaluation & UI:** RAGAS, Flask (prototype UI), Pandas