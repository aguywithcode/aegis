import sqlite3
import json
import requests
import numpy as np

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"

def get_embedding(text: str) -> list[float]:
    """Generates a 768-dimensional vector embedding using local Ollama model."""
    if not text or not text.strip():
        return [0.0] * 768
    try:
        response = requests.post(
            OLLAMA_EMBED_URL,
            json={"model": EMBED_MODEL, "prompt": text},
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get("embedding", [0.0] * 768)
    except Exception as e:
        print(f"Error fetching embedding from Ollama: {e}")
    return [0.0] * 768

def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Computes cosine similarity between two 768-dim float vectors."""
    a = np.array(vec_a, dtype=float)
    b = np.array(vec_b, dtype=float)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))

def init_kb_table(db_path='aegis.db'):
    """Ensures knowledge_base table exists in aegis.db."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS knowledge_base (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT,
        content TEXT NOT NULL,
        tags TEXT,
        created_by TEXT DEFAULT 'Support Tech',
        embedding TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    conn.commit()
    conn.close()

def add_kb_article(title: str, category: str, content: str, tags: str = "", created_by: str = "Support Tech", db_path='aegis.db') -> dict:
    """Adds a new knowledge base article with vector embedding."""
    init_kb_table(db_path)
    text_to_embed = f"Title: {title}\nCategory: {category}\nTags: {tags}\nContent: {content}"
    embedding = get_embedding(text_to_embed)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO knowledge_base (title, category, content, tags, created_by, embedding)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (title, category, content, tags, created_by, json.dumps(embedding)))
    kb_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return {"status": "success", "kb_id": kb_id, "title": title}

def search_kb_similar(query_text: str, top_k: int = 3, threshold: float = 0.50, db_path='aegis.db') -> list[dict]:
    """Performs vector similarity search over Knowledge Base articles."""
    init_kb_table(db_path)
    query_vector = get_embedding(query_text)
    if not any(query_vector):
        return []

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, category, content, tags, created_by, embedding, created_at FROM knowledge_base")
    rows = cursor.fetchall()
    conn.close()

    matches = []
    for row in rows:
        kb_id, title, category, content, tags, created_by, embed_json, created_at = row
        if not embed_json:
            continue
        try:
            doc_vector = json.loads(embed_json)
            score = cosine_similarity(query_vector, doc_vector)
            if score >= threshold:
                matches.append({
                    "id": kb_id,
                    "title": title,
                    "category": category,
                    "content": content,
                    "tags": tags,
                    "created_by": created_by,
                    "created_at": created_at,
                    "similarity_score": round(score * 100, 1)
                })
        except Exception as e:
            print(f"Error parsing embedding for KB #{kb_id}: {e}")

    matches.sort(key=lambda x: x["similarity_score"], reverse=True)
    return matches[:top_k]

def populate_sample_kb(db_path='aegis.db'):
    """Populates default sample knowledge base articles if table is empty."""
    init_kb_table(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM knowledge_base")
    cnt = cursor.fetchone()[0]
    conn.close()

    if cnt == 0:
        print("Populating initial Knowledge Base sample articles...")
        add_kb_article(
            title="Local LLM Installation & Setup SOP",
            category="IT",
            content="1. Ensure local workstation GPU drivers are up to date.\n2. Run Ollama binary installer or start `ollama serve`.\n3. Run model pull command: `ollama run mistral-nemo:12b` or `ollama run llama3:8b`.\n4. Verify local API endpoint availability at `http://localhost:11434/v1`.\n5. Test response with `curl http://localhost:11434/v1/models`.",
            tags="llm, ollama, local, AI, installation, model",
            created_by="Alex Rivera (IT)",
            db_path=db_path
        )
        add_kb_article(
            title="Server Room Air Conditioning / HVAC Emergency Protocol",
            category="Facilities",
            content="1. If room temperature exceeds 80°F, immediately dispatch Facilities on-call engineer.\n2. Open auxiliary portable cooling exhaust units in Rack Row B.\n3. Check primary chiller pressure gauge on Wall East.\n4. Log ticket priority as CRITICAL to trigger automated dispatch.",
            tags="cooling, ac, HVAC, server room, temperature, facilities",
            created_by="Sarah Jenkins (Facilities)",
            db_path=db_path
        )
        add_kb_article(
            title="Employee Badge Access & Smart Lock Reset",
            category="Security",
            content="1. Connect to Security Management Portal.\n2. Search employee badge RFID serial number.\n3. Click 'Reprovision RFID' and tap card against reader LED.\n4. Test door strike release on North Entrance.",
            tags="badge, RFID, lock, security, access control",
            created_by="Marcus Vance (Security)",
            db_path=db_path
        )

if __name__ == "__main__":
    populate_sample_kb()
    results = search_kb_similar("User needs local LLM installed on workstation")
    print("Search Results:", results)
