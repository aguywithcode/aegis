# 🛡️ Aegis — Air-Gapped Enterprise Service Desk & Emergency Dispatch Agent

> **Aegis** is an autonomous, 100% local AI Support Coordinator that triages corporate IT and Facilities emergencies, executes local database actions via function calling, and dispatches on-call staff—protecting corporate infrastructure data behind an invincible local firewall on Dell Pro Max hardware.

---

## 💡 Elevator Pitch
Corporate IT, Facilities, and Security teams handle highly sensitive internal infrastructure data daily—server room locations, employee badge numbers, and critical failure logs. Uploading this operational data to cloud-based LLM APIs creates unacceptable SOC2, HIPAA, and data privacy risks.

**Aegis** runs 100% air-gapped on the **Dell Pro Max with GB10 (NVIDIA GB10 GPU)**. When an employee reports an issue, Aegis autonomously assesses urgency, triggers local tool calls via **OpenClaw**, logs tickets in a local database, and dispatches on-call emergency staff in real time.

---

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure **Ollama** is running locally on the machine with `mistral-nemo:12b-instruct-2407-q4_K_M`:

```bash
ollama list
# Should display: mistral-nemo:12b-instruct-2407-q4_K_M
```

### 2. Install Dependencies
```bash
cd ~/projects/aegis
pip install -r requirements.txt
```

### 3. Initialize the Local Database
```bash
python3 init_db.py
```

### 4. Launch Aegis Command Center UI
```bash
streamlit run app.py
```

Open your browser at **`http://localhost:8501`**.

---

## 🛠️ Architecture Overview

```text
┌─────────────────────────┐       ┌─────────────────────────────────┐
│ Streamlit UI            │ ────> │ OpenClaw Agent (agent.py)       │
│ (Chat + Command Center) │ <──── │ - System Prompt                 │
└─────────────────────────┘       │ - Function / Tool Definitions   │
                                  └─────────────────────────────────┘
                                                  │
                                                  ▼
                                  ┌─────────────────────────────────┐
                                  │ Ollama Local API                │
                                  │ (http://localhost:11434/v1)     │
                                  │ - Model: mistral-nemo:12b       │
                                  └─────────────────────────────────┘
                                                  │
                                  ┌───────────────┴─────────────────┐
                                  ▼                                 ▼
                    ┌─────────────────────────┐       ┌─────────────────────────┐
                    │ sqlite3: aegis.db       │       │ On-Call Dispatcher      │
                    │ - tickets               │       │ - Facilities / IT /     │
                    │ - on_call roster        │       │   Security             │
                    └─────────────────────────┘       └─────────────────────────┘
```

---

## 📄 License
MIT License — Built for Dell x NVIDIA Hackathon.
