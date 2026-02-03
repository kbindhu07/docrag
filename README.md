# DocRAG — RAG with Endee Vector Search

## Project Overview
DocRAG is an advanced Retrieval Augmented Generation (RAG) system with Endee vector database integration, including intelligent recommendations and agentic AI workflows. It provides:

- **Semantic search** over ingested documents using Endee
- **RAG answers** with citations and multi-turn conversations
- **Recommendations engine** (content-based, personalized, trending)
- **Agentic AI workflows** for multi-step task execution
- **User interaction tracking** for behavior-driven insights
- **FastAPI service** for all operations

## Problem Statement
Teams store critical information in documents (policies, research, manuals) but struggle to retrieve answers reliably. Keyword search misses semantics, while standalone LLMs hallucinate. DocRAG solves this by indexing documents in a vector database (Endee) and retrieving the most relevant context before generation.

## Practical Use Case: RAG-powered Semantic Search
1. Ingest internal documents into Endee.
2. Embed user queries and retrieve top-K similar documents.
3. Assemble context and generate grounded answers.
4. Track user interactions and surface personalized recommendations.
5. Execute multi-step agent workflows for complex queries.

This workflow improves answer accuracy, traceability, and user engagement.

## System Design / Technical Approach

### High-level Architecture
```
User / Client
     │
     ▼
FastAPI (src/api/main.py)
     │
     ├── EndeeManager (src/endee_manager/manager.py)
     │       └── Vector indexing + semantic search
     │
     ├── RAGEngine (src/rag_engine/rag.py)
     │       └── Retrieval + prompt building + answer generation
     │
     ├── RecommendationsEngine (src/rag_engine/recommendations.py) [NEW]
     │       └── Content-based & personalized recommendations
     │
     └── Agent (src/rag_engine/agent.py) [NEW]
             └── Multi-step agentic workflows
```

### Data Flow
1. **Ingestion** → Documents → EndeeManager → embeddings + metadata
2. **Retrieval** → Query → Endee semantic search → top-K matches
3. **Generation** → RAGEngine builds context → LLM answer

## How Endee Is Used
Endee is the vector database integration point that stores embeddings and provides semantic similarity search.

- **Ingest**: documents are stored with metadata and embeddings.
- **Search**: queries are embedded and compared to indexed vectors.
- **Retrieve**: top-K documents form the context for RAG.

Key integration file: [src/endee_manager/manager.py](src/endee_manager/manager.py)

> Note: The current implementation includes a local, in-memory mock for development. The integration surface mirrors Endee operations so the backend can be replaced with real Endee API calls without changing the RAG pipeline.

## Setup Instructions

### Prerequisites
- Python 3.9+
- pip
- (Optional) OpenAI API key for LLM responses
- (Optional) Endee API key for production deployment

### Install
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Configure
Create a .env file from the template:
```bash
cp .env.example .env
```
Edit .env with your keys:
```
ENDEE_API_KEY=your_endee_api_key
ENDEE_API_URL=https://api.endee.ai
OPENAI_API_KEY=your_openai_api_key
```

## Run the Project

### 1) Example Script
```bash
python example_usage.py
```

### 2) Test New Features (Recommendations & Agent Workflows)
```bash
python test_new_features.py
```

### 3) API Server
```bash
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 4) API Client Example
```bash
python api_client_example.py
```

## API Quick Start

**Ingest**
```bash
curl -X POST http://localhost:8000/documents/ingest \
  -H "Content-Type: application/json" \
  -d '{"documents": [{"id": "doc1", "text": "Endee enables vector search", "metadata": {"source": "demo"}}]}'
```

**Search**
```bash
curl "http://localhost:8000/documents/search?q=vector%20search&top_k=3"
```

**RAG Query**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Endee used for?", "top_k": 3}'
```

**Track User Interaction** (NEW)
```bash
curl -X POST "http://localhost:8000/recommendations/track-interaction?user_id=user1&doc_id=doc1&interaction_type=view&score=0.9"
```

**Get Similar Documents** (NEW)
```bash
curl "http://localhost:8000/recommendations/similar/doc1?top_k=3"
```

**Get Personalized Recommendations** (NEW)
```bash
curl "http://localhost:8000/recommendations/personalized/user1?top_k=3"
```

**Execute Agent Workflow** (NEW)
```bash
curl -X POST http://localhost:8000/agent/execute-workflow \
  -H "Content-Type: application/json" \
  -d '{"query": "Explain the difference between ML and DL", "top_k": 5}'
```

## Testing
```bash
pytest -v
```

## Project Structure
```
.
├── src/
│   ├── api/                    # FastAPI app
│   ├── endee_manager/          # Endee vector DB integration
│   ├── rag_engine/
│   │   ├── rag.py              # RAG pipeline
│   │   ├── recommendations.py  # Recommendations engine (NEW)
│   │   └── agent.py            # Agentic workflows (NEW)
├── tests/                      # Unit tests
├── data/                       # Sample documents
├── docs/                       # Architecture + API docs
├── example_usage.py            # Basic RAG examples
├── example_usage_enhanced.py   # Full feature demo
├── test_new_features.py        # Recommendations & agent test
└── README.md
```

## GitHub Hosting
Push this repository to GitHub and update the link here:
- Repository: https://github.com/<your-org-or-user>/docrag

## License
MIT — see LICENSE.
