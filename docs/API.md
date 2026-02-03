# API Documentation

## Overview

DocRAG provides a comprehensive RESTful API for document management and RAG operations.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API is open. For production, implement API key authentication:

```bash
Authorization: Bearer YOUR_API_KEY
```

## Response Format

All responses are JSON:

```json
{
  "status": "success" | "error",
  "message": "Description",
  "data": {}
}
```

## Endpoints

### Health & Status

#### Check API Health
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "endee_connected": true,
  "timestamp": "2024-02-03T10:30:00Z"
}
```

#### Root Endpoint
```
GET /
```

---

### Document Management

#### Ingest Documents
```
POST /documents/ingest
```

**Request Body:**
```json
{
  "documents": [
    {
      "id": "unique-doc-id",
      "text": "Document content...",
      "metadata": {
        "source": "docs",
        "category": "technology"
      }
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Ingested 5 documents",
  "details": {
    "ingested_count": 5,
    "total_documents": 10
  }
}
```

**Status Codes:**
- `200` - Success
- `400` - Invalid document format
- `500` - Server error

---

#### Search Documents
```
GET /documents/search
```

**Query Parameters:**
- `q` (required): Search query
- `top_k` (optional): Number of results (default: 5, max: 20)

**Example:**
```bash
curl "http://localhost:8000/documents/search?q=machine%20learning&top_k=5"
```

**Response:**
```json
{
  "query": "machine learning",
  "results_count": 3,
  "results": [
    {
      "doc_id": "doc1",
      "text": "Machine learning is...",
      "metadata": { "source": "docs" },
      "similarity_score": 0.95
    }
  ]
}
```

---

#### Delete Document
```
DELETE /documents/{doc_id}
```

**Path Parameters:**
- `doc_id` (required): Document ID to delete

**Response:**
```json
{
  "status": "success",
  "deleted_doc_id": "doc1"
}
```

**Status Codes:**
- `200` - Success
- `404` - Document not found
- `500` - Server error

---

### RAG Operations

#### Single-Turn Query
```
POST /query
```

**Request Body:**
```json
{
  "query": "What is machine learning?",
  "top_k": 5
}
```

**Response:**
```json
{
  "query": "What is machine learning?",
  "answer": "Machine learning is a subset of artificial intelligence...",
  "retrieved_documents_count": 3,
  "sources": [
    {
      "doc_id": "doc1",
      "similarity_score": 0.92,
      "metadata": { "source": "docs" }
    }
  ],
  "timestamp": "2024-02-03T10:30:00Z"
}
```

---

#### Multi-Turn Conversation
```
POST /query/conversation
```

Same request format as `/query`, but maintains conversation context.

**Note:** Uses conversation history to provide contextual answers across multiple queries.

---

### History & Statistics

#### Get Conversation History
```
GET /history
```

**Response:**
```json
{
  "count": 3,
  "history": [
    {
      "query": "First question?",
      "answer": "Answer to first question...",
      "timestamp": "2024-02-03T10:25:00Z"
    }
  ]
}
```

---

#### Clear Conversation History
```
DELETE /history
```

**Response:**
```json
{
  "status": "success",
  "message": "Conversation history cleared"
}
```

---

#### Get Collection Statistics
```
GET /stats
```

**Response:**
```json
{
  "collection_name": "documents",
  "total_documents": 10,
  "total_embeddings": 10,
  "api_url": "https://api.endee.ai"
}
```

---

## Error Handling

Standard HTTP status codes:

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 400 | Bad Request - Invalid input |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

**Error Response Format:**
```json
{
  "detail": "Error description"
}
```

---

## Rate Limiting

Not currently implemented. For production, add rate limiting middleware:

```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.get("/query")
@limiter.limit("100/minute")
async def process_query(query: Query):
    ...
```

---

## Pagination

Not yet implemented. Large result sets are truncated to `top_k` results.

---

## Examples

### Python Example
```python
import requests

BASE_URL = "http://localhost:8000"

# Ingest documents
response = requests.post(
    f"{BASE_URL}/documents/ingest",
    json={
        "documents": [
            {
                "id": "doc1",
                "text": "Sample document content",
                "metadata": {"source": "example"}
            }
        ]
    }
)
print(response.json())

# Query
response = requests.post(
    f"{BASE_URL}/query",
    json={"query": "What's in the document?", "top_k": 5}
)
print(response.json())
```

### cURL Example
```bash
# Ingest documents
curl -X POST http://localhost:8000/documents/ingest \
  -H "Content-Type: application/json" \
  -d @- << 'EOF'
{
  "documents": [
    {
      "id": "doc1",
      "text": "Sample document",
      "metadata": {"source": "test"}
    }
  ]
}
EOF

# Process query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is this about?",
    "top_k": 5
  }'
```

### JavaScript/Node.js Example
```javascript
const BASE_URL = "http://localhost:8000";

// Ingest documents
async function ingestDocuments(documents) {
  const response = await fetch(`${BASE_URL}/documents/ingest`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ documents })
  });
  return response.json();
}

// Query
async function query(queryText, topK = 5) {
  const response = await fetch(`${BASE_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: queryText, top_k: topK })
  });
  return response.json();
}
```

---

## OpenAPI/Swagger

Access interactive API documentation:

```
http://localhost:8000/docs
```

This provides an interactive UI to test all endpoints.

---

## Changelog

### v1.0.0
- Initial release
- Core RAG functionality
- Document management
- Conversation history
- Endee integration
