import json
import os
from datetime import datetime

LOG_PATH = "rag_logs/retrieval_log.jsonl"
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

def log_retrieved_chunks(question: str, docs: list):
    """Appends a retrieval record to the log file."""
    entry = {
        "timestamp": datetime.now(datetime.timezone.utc).isoformat(),
        "question": question,
        "retrieved_chunks": [
            {
                "content": d.page_content,
                "metadata": d.metadata
            }
            for d in docs
        ]
    }

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry))
        f.write("\n")
