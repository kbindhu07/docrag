# Project Architecture

## High-Level Design

DocRAG is built on a modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                    REST API Layer (FastAPI)                     │
│  - Request validation with Pydantic                             │
│  - CORS middleware for cross-origin requests                    │
│  - Async request handling                                       │
└────────────────┬───────────────────────────────────┬────────────┘
                 │                                   │
                 │                                   │
    ┌────────────▼──────────────┐      ┌────────────▼──────────────┐
    │   Endee Manager Module    │      │    RAG Engine Module      │
    │  - Collection management  │      │  - Query processing       │
    │  - Document ingestion     │      │  - Answer generation      │
    │  - Vector embedding       │      │  - Conversation tracking  │
    │  - Semantic search        │      │  - Multi-turn support     │
    └────────────┬──────────────┘      └────────────┬──────────────┘
                 │                                   │
                 └────────────┬───────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │  Endee Vector DB   │
                    │  - Document index  │
                    │  - Embeddings      │
                    │  - Search engine   │
                    └────────────────────┘
```

## Module Responsibilities

### 1. API Layer (`src/api/main.py`)

**Responsibilities:**
- HTTP request handling and routing
- Input validation using Pydantic models
- Response serialization
- Error handling and HTTP status codes
- CORS configuration
- Logging

**Key Routes:**
- Document ingestion endpoints
- RAG query endpoints
- Statistics endpoints
- Conversation management

**Dependencies:**
- FastAPI framework
- Pydantic models
- EndeeManager
- RAGEngine

---

### 2. Endee Manager (`src/endee_manager/manager.py`)

**Responsibilities:**
- Vector database abstraction
- Document lifecycle management
- Embedding generation and storage
- Semantic search implementation
- Collection management

**Key Methods:**
```python
create_collection()      # Initialize collection
ingest_documents()       # Store documents
embed_and_store()        # Create embeddings
semantic_search()        # Find similar documents
delete_document()        # Remove documents
export_collection()      # Backup data
```

**Design Decisions:**
- Single collection per instance (extensible to multiple)
- Mock embeddings for development (integrates with real Endee API)
- In-memory storage for demo (persistent in production)
- Similarity scoring using Jaccard index for basic demo

---

### 3. RAG Engine (`src/rag_engine/rag.py`)

**Responsibilities:**
- RAG pipeline orchestration
- Document retrieval coordination
- Context building from retrieved documents
- LLM prompt generation and augmentation
- Answer generation
- Conversation history management

**RAG Pipeline:**
```
User Query
    ↓
Semantic Search (via Endee Manager)
    ↓
Context Building
    ↓
LLM Prompt Generation
    ↓
Answer Generation
    ↓
Response with Sources
```

**Key Methods:**
```python
process_query()              # Single-turn RAG
multi_turn_conversation()    # Multi-turn support
_build_context()             # Format documents as context
_generate_answer()           # LLM integration
_generate_with_openai()      # OpenAI API call
_generate_simple_answer()    # Fallback extraction
```

---

## Data Flow

### Document Ingestion Flow

```
User provides documents
    ↓
FastAPI validates input (Pydantic)
    ↓
Endee Manager ingest_documents()
    ↓
Store documents with metadata
    ↓
Create embeddings for each document
    ↓
Store embeddings in Endee
    ↓
Return confirmation with stats
```

### Query Processing Flow

```
User submits query
    ↓
FastAPI validates query (Pydantic)
    ↓
RAG Engine process_query()
    ↓
Endee Manager semantic_search()
    ↓
Retrieve top-k most similar documents
    ↓
Build context from documents
    ↓
Generate LLM prompt with context
    ↓
Call LLM API (OpenAI) or fallback
    ↓
Extract/generate answer
    ↓
Add to conversation history
    ↓
Return answer with sources
```

### Multi-Turn Conversation Flow

```
User submits query N
    ↓
Retrieve conversation history (last 3 exchanges)
    ↓
Enhance query with conversation context
    ↓
Execute normal query processing
    ↓
Add to conversation history
    ↓
Return contextualized answer
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Web Framework** | FastAPI | REST API, async support |
| **Server** | Uvicorn | ASGI server |
| **Data Validation** | Pydantic | Input/output validation |
| **Vector Database** | Endee | Semantic search, embeddings |
| **LLM** | OpenAI GPT | Answer generation |
| **Testing** | pytest | Unit testing |
| **Language** | Python 3.9+ | Core implementation |

---

## Design Patterns

### 1. **Separation of Concerns**
- API layer handles HTTP
- Manager handles database operations
- Engine handles business logic

### 2. **Dependency Injection**
```python
# RAG Engine receives manager as dependency
rag_engine = RAGEngine(endee_manager=endee_manager)
```

### 3. **Repository Pattern**
- Endee Manager acts as repository for documents
- Abstracts database implementation

### 4. **Strategy Pattern**
- Multiple answer generation strategies
- Fallback from OpenAI to simple extraction

### 5. **Factory Pattern**
- Managers instantiated with configuration
- Easy to swap implementations

---

## Scalability Considerations

### Current Design (Demo)
- In-memory document storage
- Mock embeddings
- Single process

### Production Enhancements
```python
# 1. Real Endee API integration
ENDEE_API_URL = "https://api.endee.ai"

# 2. Async document processing
async def ingest_documents_async(documents):
    tasks = [embed_async(doc) for doc in documents]
    await asyncio.gather(*tasks)

# 3. Caching layer
from functools import lru_cache
@lru_cache(maxsize=1000)
def get_cached_embedding(text):
    ...

# 4. Database backend
from sqlalchemy import create_engine
engine = create_engine('postgresql://...')

# 5. Message queue for async processing
from celery import Celery
@app.task
def process_documents_batch(documents):
    ...
```

---

## Error Handling Strategy

### API Layer
- Pydantic validates all inputs
- HTTPException returns proper status codes
- Logging captures all errors

### Manager Layer
- Methods return status dictionaries
- Graceful degradation (mock vs real embeddings)
- Error logging with context

### Engine Layer
- Try/except with fallback generation methods
- Missing API keys handled gracefully
- Context-aware error messages

---

## Testing Architecture

### Unit Tests
```
tests/
├── test_endee_manager.py    # Database operations
├── test_rag_engine.py       # Pipeline logic
└── test_api.py              # API endpoints (future)
```

### Test Coverage Areas
- Document ingestion
- Semantic search
- Answer generation
- Query processing
- Conversation management
- Error handling

### Fixtures & Mocking
- Endee Manager fixture with test data
- Mock LLM responses
- Isolated test database

---

## Performance Optimization

### Embedding Dimension
- Default: 384 (balance of accuracy/speed)
- Configurable for throughput optimization

### Batch Processing
- Process multiple documents together
- Reduces API calls to Endee
- Improves throughput

### Caching
- Cache frequently searched documents
- Cache embedding calculations
- Reduce redundant processing

### Indexing
- Endee provides optimized indices
- Vector similarity optimized
- Metadata-based filtering ready

---

## Security Architecture

### Input Validation
- All inputs validated with Pydantic
- Type checking and constraints
- Length limits on text fields

### API Security (Future)
```python
# API key authentication
from fastapi.security import HTTPBearer
security = HTTPBearer()

@app.post("/query")
async def process_query(query: Query, credentials: HTTPAuthCredentials = Depends(security)):
    ...
```

### Environment Configuration
- API keys stored in .env
- Never committed to git
- Different keys for dev/prod

### Rate Limiting (Future)
```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post("/query")
@limiter.limit("100/minute")
async def process_query(query: Query):
    ...
```

---

## Deployment Topology

### Development
```
localhost:8000 (FastAPI + Uvicorn)
    ↓
In-memory Endee Manager
    ↓
Mock Embeddings
```

### Production (Single Server)
```
nginx (reverse proxy, load balancer)
    ↓
Uvicorn workers (process pool)
    ↓
Endee API (cloud)
    ↓
OpenAI API
```

### Production (Distributed)
```
Load Balancer
    ↓
┌─────────────────────────────────┐
│ Multiple Uvicorn Instances      │
│ (shared state in Endee)         │
└─────────────────────────────────┘
    ↓
    ├─→ Endee Cluster
    └─→ OpenAI API
```

---

## Future Architectural Improvements

1. **Event-Driven Architecture**
   - Document ingestion events
   - Query result caching events
   - Distributed processing

2. **Microservices**
   - Separate services for embedding generation
   - Independent scaling

3. **Message Queue Integration**
   - Async document processing
   - Rate limiting
   - Retry mechanisms

4. **GraphQL API**
   - More flexible querying
   - Better client-side caching

5. **Real-time Updates**
   - WebSocket support for live updates
   - Streaming responses

---

## References

- FastAPI: https://fastapi.tiangolo.com/
- Endee: https://github.com/EndeeLabs/endee
- Pydantic: https://docs.pydantic.dev/
- OpenAI API: https://platform.openai.com/docs/
