# RuleMirror Documentation

**Version:** 1.0.0  
**Last Updated:** December 31, 2025  
**Status:** Production-Ready

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Core Components](#core-components)
6. [API Reference](#api-reference)
7. [Usage Examples](#usage-examples)
8. [Testing](#testing)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)
11. [Contributing](#contributing)
12. [License](#license)

---

## Overview

### What is RuleMirror?

RuleMirror is an AI-powered legal compliance auditor that automatically reviews draft contracts against organizational policies. It uses advanced RAG (Retrieval-Augmented Generation) technology powered by Mistral Small 3 to identify violations, omissions, and ambiguities in seconds.

### Key Features

- ✅ **Automated Compliance Auditing** - Review contracts in seconds
- ✅ **AI-Powered Analysis** - Mistral Small 3 optimized for legal reasoning
- ✅ **Severity Classification** - High/Medium/Low risk assessment
- ✅ **Citation Tracking** - Links violations to specific policy sections
- ✅ **REST API** - Full HTTP API for integration
- ✅ **Vector Database** - Semantic search with ChromaDB
- ✅ **Configurable Strictness** - Low/Medium/High audit levels

### Use Cases

- Legal teams reviewing vendor contracts
- Procurement officers validating agreements
- Compliance officers auditing legal documents
- Contract managers ensuring policy adherence

---

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Applications                      │
│              (Web UI, CLI, External Systems)                 │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/REST
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI REST API                          │
│                    (api_server.py)                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  POST /api/v1/audit                                  │   │
│  │  GET  /api/v1/audits                                 │   │
│  │  POST /api/v1/policies/ingest                        │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Backend Core Layer                          │
│                (backend/api_interface.py)                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  perform_audit()                                     │   │
│  │  ingest_document()                                   │   │
│  │  get_database_status()                               │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────┬───────────────────────┬────────────────────────┘
             │                       │
             ▼                       ▼
┌────────────────────────┐  ┌──────────────────────────────┐
│    RAG Engine          │  │    Vector Store              │
│  (rag_engine.py)       │  │  (vector_store.py)           │
│                        │  │                              │
│  • retrieve_context()  │  │  • ChromaDB                  │
│  • audit_clause()      │  │  • Embeddings                │
│  • assess_severity()   │  │  • Similarity Search         │
└────────┬───────────────┘  └──────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Mistral Small 3 API                       │
│              (Legal-Optimized LLM - 128k context)            │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **API Layer** | FastAPI, Uvicorn | REST API server |
| **Core Logic** | Python 3.10+ | Business logic |
| **AI/LLM** | Mistral Small 3 | Legal reasoning & analysis |
| **Vector DB** | ChromaDB | Semantic search & retrieval |
| **Embeddings** | Google Text Embedding 004 | Document vectorization |
| **PDF Processing** | PyPDF | Policy document parsing |
| **Validation** | Pydantic | Request/response validation |

### Data Flow

```
1. User submits contract text via API
2. API validates request (Pydantic)
3. Backend segments contract into clauses
4. For each clause:
   a. Vector DB retrieves relevant policy context
   b. Mistral Small 3 audits clause against context
   c. If violation found, assess severity
5. Aggregate all issues
6. Determine overall verdict
7. Return structured JSON response
```

---

## Installation

### Prerequisites

- **Python**: 3.8 or higher (3.10+ recommended)
- **pip**: Latest version
- **Git**: For cloning repository
- **Mistral API Key**: From [console.mistral.ai](https://console.mistral.ai/)

### Step-by-Step Installation

#### 1. Clone Repository

```bash
git clone https://github.com/yourusername/rulemirror.git
cd rulemirror
```

#### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required Packages:**
```txt
langchain-google-genai
langchain-mistralai
langchain-community
langchain-text-splitters
chromadb
pypdf
python-dotenv
fastapi
uvicorn[standard]
pydantic
reportlab  # Optional: for PDF generation
```

#### 4. Configure Environment

Create `.env` file in project root:

```env
# Mistral AI Configuration
MISTRAL_API_KEY=your_mistral_api_key_here

# Vector Database
CHROMA_DB_DIR=./chroma_db_data

# Document Processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Embeddings (Google)
GOOGLE_API_KEY=your_google_api_key_here  # For embeddings only
EMBEDDING_MODEL=models/text-embedding-004
```

#### 5. Initialize Database

```bash
python -c "from backend.vector_store import initialize_db; initialize_db()"
```

#### 6. Verify Installation

```bash
# Run backend tests
python test_backend.py

# Check API setup
python verify_api_setup.py
```

---

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MISTRAL_API_KEY` | ✅ Yes | - | Mistral AI API key for LLM |
| `GOOGLE_API_KEY` | ✅ Yes | - | Google API key for embeddings |
| `CHROMA_DB_DIR` | ❌ No | `./chroma_db_data` | Vector database directory |
| `CHUNK_SIZE` | ❌ No | `1000` | Document chunk size (tokens) |
| `CHUNK_OVERLAP` | ❌ No | `200` | Overlap between chunks |
| `EMBEDDING_MODEL` | ❌ No | `models/text-embedding-004` | Google embedding model |

### API Configuration

Edit `api_server.py` for API settings:

```python
# Server Configuration
HOST = "0.0.0.0"  # Listen on all interfaces
PORT = 8000       # API port

# CORS Configuration
ALLOWED_ORIGINS = [
    "http://localhost:3000",  # Frontend URL
    "https://yourdomain.com"
]

# Rate Limiting (future)
MAX_REQUESTS_PER_MINUTE = 60
```

### Strictness Levels

| Level | Behavior | Use Case |
|-------|----------|----------|
| **Low** | Only flags clear violations | Quick initial review |
| **Medium** | Flags moderate risks and violations | Standard compliance check |
| **High** | Flags any ambiguity or potential issue | Final review before signing |

---

## Core Components

### 1. API Interface (`backend/api_interface.py`)

**Purpose:** Main facade for frontend interactions

**Key Functions:**

```python
def perform_audit(contract_text: str, strictness_level: str = "Medium") -> Dict[str, Any]
```
- Performs complete compliance audit
- Segments contract into clauses
- Audits each clause against policies
- Returns structured audit report

```python
def ingest_document(file_path: str) -> Dict[str, Any]
```
- Ingests policy PDF into vector database
- Extracts text and creates embeddings
- Returns ingestion status

```python
def get_database_status() -> Dict[str, Any]
```
- Returns vector database statistics
- Document count and initialization status

### 2. RAG Engine (`backend/rag_engine.py`)

**Purpose:** LLM interactions and retrieval logic

**Key Functions:**

```python
def retrieve_context(query_text: str, k: int = 3) -> List[Document]
```
- Retrieves top-k relevant policy sections
- Uses semantic similarity search
- Returns ChromaDB documents

```python
def audit_clause(clause_text: str, retrieved_context: List[Document], 
                strictness_level: str = "Medium") -> Dict[str, Any]
```
- Audits single clause using Mistral Small 3
- Formats prompt with context and clause
- Returns violation status and reasoning

```python
def assess_severity(clause_text: str, violation_reason: str, 
                   cited_rule: str) -> Dict[str, Any]
```
- Assesses severity of detected violation
- Returns High/Medium/Low classification
- Provides justification and recommended action

### 3. Vector Store (`backend/vector_store.py`)

**Purpose:** ChromaDB interface for semantic search

**Key Functions:**

```python
def initialize_db() -> Chroma
```
- Initializes ChromaDB instance
- Sets up embeddings and collections
- Returns database object

```python
def add_document_to_db(file_path: str) -> bool
```
- Processes PDF document
- Creates text chunks with overlap
- Adds to vector database with metadata

```python
def get_db() -> Chroma
```
- Returns singleton database instance
- Lazy initialization pattern

### 4. Prompts (`backend/prompts.py`)

**Purpose:** Centralized prompt engineering

**Key Functions:**

```python
def get_audit_prompt(persona: str, context_str: str, query_str: str, 
                    strictness_level: str) -> str
```
- Generates audit prompt with strictness guidance
- Formats context and clause for LLM
- Returns structured prompt string

```python
def get_severity_prompt(persona: str, clause_text: str, 
                       violation_reason: str, cited_rule: str) -> str
```
- Generates severity assessment prompt
- Includes violation context
- Returns formatted prompt

### 5. REST API Server (`api_server.py`)

**Purpose:** HTTP API for external integrations

**Key Endpoints:**

- `POST /api/v1/audit` - Perform audit
- `GET /api/v1/audits` - List audit history
- `GET /api/v1/audits/{id}` - Get specific audit
- `POST /api/v1/policies/ingest` - Ingest policy
- `GET /api/v1/database/status` - Database status
- `GET /api/v1/health` - Health check

---

## API Reference

### POST /api/v1/audit

Perform contract compliance audit.

**Request Body:**
```json
{
  "contract_text": "Payment shall be made within 90 days...",
  "strictness_level": "Medium",
  "policy_ids": ["uuid1"],
  "options": {
    "detailed_citations": true,
    "export_format": "json"
  }
}
```

**Response (200 OK):**
```json
{
  "audit_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2025-01-01T12:00:00Z",
  "status": "Success",
  "overall_verdict": "Non-Compliant",
  "summary": {
    "total_clauses_checked": 12,
    "issues_found": 3,
    "high_severity": 1,
    "medium_severity": 2,
    "low_severity": 0,
    "processing_time_seconds": 8.3
  },
  "flagged_issues": [
    {
      "clause_id": "clause_1",
      "severity": "High",
      "issue_description": "Payment terms exceed policy maximum",
      "citation_text": "Payment shall not exceed Net-45 days",
      "citation_source": "procurement_policy.pdf, Page 7",
      "policy_id": null,
      "confidence_score": 0.95
    }
  ]
}
```

**Error Responses:**
- `400 Bad Request` - Invalid input
- `500 Internal Server Error` - Audit processing failed

### GET /api/v1/audits

List audit history with pagination.

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `limit` (int, default: 20, max: 100) - Items per page
- `start_date` (ISO datetime) - Filter start date
- `end_date` (ISO datetime) - Filter end date
- `verdict` (string) - Filter by verdict

**Response (200 OK):**
```json
{
  "total": 127,
  "page": 1,
  "limit": 20,
  "audits": [
    {
      "audit_id": "uuid",
      "timestamp": "2025-01-01T12:00:00Z",
      "contract_name": "Vendor Agreement",
      "verdict": "Compliant",
      "issues_count": 0
    }
  ]
}
```

### GET /api/v1/audits/{audit_id}

Get specific audit details.

**Path Parameters:**
- `audit_id` (string, required) - Audit UUID

**Response (200 OK):**
Same structure as POST /api/v1/audit response

**Error Responses:**
- `404 Not Found` - Audit ID doesn't exist

### POST /api/v1/policies/ingest

Ingest policy document into vector database.

**Request Body:**
```json
{
  "file_path": "data/clean_source/procurement_policy.pdf"
}
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Document successfully ingested: procurement_policy.pdf"
}
```

### GET /api/v1/database/status

Get vector database status.

**Response (200 OK):**
```json
{
  "status": "Success",
  "database_initialized": true,
  "document_count": 9,
  "message": "Database contains 9 document chunks"
}
```

### GET /api/v1/health

Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-01T12:00:00Z"
}
```

---

## Usage Examples

### Python SDK

```python
import requests

# Initialize client
BASE_URL = "http://localhost:8000"

# Perform audit
def audit_contract(contract_text, strictness="Medium"):
    response = requests.post(
        f"{BASE_URL}/api/v1/audit",
        json={
            "contract_text": contract_text,
            "strictness_level": strictness
        }
    )
    return response.json()

# Example usage
contract = """
Payment shall be made within 90 days of invoice receipt.
Either party may terminate at any time without notice.
"""

result = audit_contract(contract, "High")
print(f"Verdict: {result['overall_verdict']}")
print(f"Issues: {result['summary']['issues_found']}")

for issue in result['flagged_issues']:
    print(f"\n{issue['severity']}: {issue['issue_description']}")
    print(f"Citation: {issue['citation_text']}")
```

### JavaScript/Node.js

```javascript
const axios = require('axios');

const BASE_URL = 'http://localhost:8000';

async function auditContract(contractText, strictness = 'Medium') {
  const response = await axios.post(`${BASE_URL}/api/v1/audit`, {
    contract_text: contractText,
    strictness_level: strictness
  });
  return response.data;
}

// Example usage
const contract = `
Payment shall be made within 90 days of invoice receipt.
Either party may terminate at any time without notice.
`;

auditContract(contract, 'High')
  .then(result => {
    console.log(`Verdict: ${result.overall_verdict}`);
    console.log(`Issues: ${result.summary.issues_found}`);
    
    result.flagged_issues.forEach(issue => {
      console.log(`\n${issue.severity}: ${issue.issue_description}`);
      console.log(`Citation: ${issue.citation_text}`);
    });
  });
```

### cURL

```bash
# Perform audit
curl -X POST "http://localhost:8000/api/v1/audit" \
  -H "Content-Type: application/json" \
  -d '{
    "contract_text": "Payment shall be made within 90 days of invoice receipt.",
    "strictness_level": "Medium"
  }'

# List audits
curl "http://localhost:8000/api/v1/audits?page=1&limit=10"

# Get specific audit
curl "http://localhost:8000/api/v1/audits/550e8400-e29b-41d4-a716-446655440000"

# Check database status
curl "http://localhost:8000/api/v1/database/status"

# Health check
curl "http://localhost:8000/api/v1/health"
```

### Direct Backend Usage

```python
from backend.api_interface import perform_audit, ingest_document

# Ingest policy
result = ingest_document('data/clean_source/test_policy.pdf')
print(result['message'])

# Perform audit
contract = "Payment terms are Net-90."
audit_result = perform_audit(contract, strictness_level="High")

print(f"Status: {audit_result['status']}")
print(f"Verdict: {audit_result['overall_verdict']}")

for issue in audit_result['flagged_issues']:
    print(f"\n{issue['severity']}: {issue['issue_description']}")
    print(f"Source: {issue['citation_source']}")
```

---

## Testing

### Backend Unit Tests

```bash
# Run all backend tests
python test_backend.py

# Expected output:
# ✅ Database Initialization
# ✅ Database Status Check
# ❌ Document Ingestion (no PDF - expected)
# ✅ Basic Audit
# ✅ Violation Audit
# ✅ Strictness Levels
# ✅ Error Handling
# Result: 6/7 tests passed
```

### Adversarial Tests

```bash
# Run adversarial test suite
python tests/run_adversarial_tests.py

# Tests 15 trap clauses:
# - Blatant violations
# - Omissions
# - Ambiguities
# - Edge cases
# - False positives
```

### API Tests

```bash
# Start server
python api_server.py

# In another terminal, test endpoints
curl http://localhost:8000/api/v1/health

# Use Swagger UI for interactive testing
# Visit: http://localhost:8000/docs
```

### Test Data

Located in `tests/test_data/`:
- `trap_clauses.txt` - 15 adversarial test cases
- `test_log.csv` - Test results tracking

---

## Deployment

### Development

```bash
# Start with auto-reload
python api_server.py

# Or with uvicorn
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

### Production

#### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn api_server:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

#### Using Docker

**Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run server
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and run:**
```bash
# Build image
docker build -t rulemirror:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/chroma_db_data:/app/chroma_db_data \
  -e MISTRAL_API_KEY=your_key \
  --name rulemirror \
  rulemirror:latest
```

#### Using Docker Compose

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./chroma_db_data:/app/chroma_db_data
      - ./data:/app/data
    environment:
      - MISTRAL_API_KEY=${MISTRAL_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    restart: unless-stopped
```

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Cloud Deployment

#### AWS EC2

1. Launch EC2 instance (t2.medium or larger)
2. Install Docker
3. Clone repository
4. Configure `.env` file
5. Run Docker container
6. Configure security group (port 8000)
7. Set up reverse proxy (Nginx)

#### Google Cloud Run

```bash
# Build and push to GCR
gcloud builds submit --tag gcr.io/PROJECT_ID/rulemirror

# Deploy to Cloud Run
gcloud run deploy rulemirror \
  --image gcr.io/PROJECT_ID/rulemirror \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### Heroku

```bash
# Create app
heroku create rulemirror-api

# Set environment variables
heroku config:set MISTRAL_API_KEY=your_key

# Deploy
git push heroku main
```

---

## Troubleshooting

### Common Issues

#### 1. "MISTRAL_API_KEY not found"

**Cause:** Environment variable not set

**Solution:**
```bash
# Check .env file exists
ls -la .env

# Verify key is set
cat .env | grep MISTRAL_API_KEY

# Ensure no extra spaces
MISTRAL_API_KEY=your_key  # ✅ Correct
MISTRAL_API_KEY = your_key  # ❌ Wrong (spaces)
```

#### 2. "ChromaDB initialization failed"

**Cause:** Database corruption or permission issues

**Solution:**
```bash
# Delete and reinitialize
rm -rf chroma_db_data/
python -c "from backend.vector_store import initialize_db; initialize_db()"
```

#### 3. "ModuleNotFoundError: No module named 'backend'"

**Cause:** Python path not set correctly

**Solution:**
```bash
# Ensure you're in project root
pwd  # Should show .../RuleMirror

# Check __init__.py exists
ls backend/__init__.py

# If missing, create it
touch backend/__init__.py
```

#### 4. "Rate limit exceeded" (Mistral API)

**Cause:** Too many API requests

**Solution:**
- Free tier has limits (check console.mistral.ai)
- Add delays between requests
- Upgrade to paid tier
- Implement caching

#### 5. "PDF extraction failed"

**Cause:** PDF is scanned image or corrupted

**Solution:**
- Use OCR tool (Tesseract, Adobe Acrobat)
- Ensure PDF is text-searchable
- Check file isn't password-protected

### Debug Mode

Enable detailed logging:

```python
# In api_server.py
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add to endpoints
logger.debug(f"Received audit request: {request.contract_text[:100]}")
```

### Performance Optimization

```python
# Cache database instance
from functools import lru_cache

@lru_cache(maxsize=1)
def get_cached_db():
    return get_db()

# Batch processing
def batch_audit(contracts: List[str]):
    # Process multiple contracts efficiently
    pass
```

---

## Contributing

### Development Setup

1. Fork repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Install dev dependencies: `pip install -r requirements-dev.txt`
4. Make changes
5. Run tests: `python test_backend.py`
6. Commit: `git commit -m 'Add amazing feature'`
7. Push: `git push origin feature/amazing-feature`
8. Open Pull Request

### Code Style

- **Python**: Follow PEP 8
- **Formatting**: Use `black` formatter
- **Linting**: Use `flake8`
- **Type Hints**: Use type annotations
- **Docstrings**: Google-style docstrings

```python
def example_function(param1: str, param2: int) -> Dict[str, Any]:
    """
    Brief description of function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When param1 is invalid
    """
    pass
```

### Testing Guidelines

- Write tests for new features
- Maintain >80% code coverage
- Test edge cases
- Use descriptive test names

---

## License

MIT License - see LICENSE file for details

---

## Support

- **Documentation**: This file
- **API Docs**: http://localhost:8000/docs
- **Issues**: GitHub Issues
- **Email**: support@rulemirror.example.com

---

## Changelog

### Version 1.0.0 (2025-01-01)
- ✅ Initial release
- ✅ Mistral Small 3 integration
- ✅ REST API implementation
- ✅ ChromaDB vector store
- ✅ Comprehensive testing suite
- ✅ Full documentation

---

**Last Updated:** December 31, 2025  
**Maintained By:** RuleMirror Development Team
