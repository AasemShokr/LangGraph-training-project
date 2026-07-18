# Customer Support CLI Ecosystem

LangGraph support agent with SQLite RAG, plus customer and admin CLIs.

## Setup

```bash
cd project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull embeddinggemma
# ensure gemma4:31b-cloud is available in Ollama
```

## Ingest knowledge base

```bash
./scripts/ingest.sh --clear
```

## Run apps

```bash
# Terminal A — customer chat
./scripts/customer.sh

# Terminal B — admin ticket desk
./scripts/admin.sh
```

## Architecture

```
START → intent_classifier
          ├─ query      → rag_retriever → normal_responder → END
          ├─ complaint  → ticket_creator → END
          └─ complete   → END
```
