# 🏛️ Architecture & Technical Specification — Aegis

## 1. System Architecture

```mermaid
graph TD
    User([User / Employee]) -->|Types Query| Streamlit[Streamlit Web UI / app.py]
    Streamlit -->|Sends Message| Agent[Aegis Agent / agent.py]
    Agent -->|OpenAI-Compatible REST API| Ollama[Ollama LLM Engine]
    Ollama -->|Runs Inference on GB10 GPU| Model[mistral-nemo:12b-instruct-2407-q4_K_M]
    Model -->|Returns Function Call Payload| Agent
    
    Agent -->|Executes Tool 1| DB_Ticket[(SQLite aegis.db: tickets)]
    Agent -->|Executes Tool 2| DB_Dispatch[(SQLite aegis.db: on_call)]
    
    Agent -->|Formats Final Response| Streamlit
    Streamlit -->|Auto-refreshes Dataframe| Dashboard[Live Command Center]
```

---

## 2. Technical Stack
* **Inference Engine:** Native Ollama running as systemd service on port `11434`.
* **Model Weights:** `mistral-nemo:12b-instruct-2407-q4_K_M` (NVIDIA x Mistral AI co-developed model).
* **Agent Framework:** Custom OpenClaw tool execution wrapper using Python `openai` client.
* **Storage Layer:** SQLite (`aegis.db`) with `tickets` and `on_call` tables.
* **Frontend Web Application:** Streamlit (`app.py`) running on `http://localhost:8501`.

---

## 3. Security & Air-Gap Compliance
1. **Network Isolation:** No external HTTP/HTTPS calls are made during inference or tool execution.
2. **Local Socket Communication:** All IPC occurs over `http://localhost:11434` and local SQLite file handles.
3. **Data Protection:** Infrastructure metadata (room numbers, server status, security logs) never leaves the local Dell Pro Max memory bus.
