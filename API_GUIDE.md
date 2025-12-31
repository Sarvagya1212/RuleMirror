# RuleMirror REST API Guide

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install fastapi uvicorn pydantic
```

### 2. Start the API Server
```bash
# Development mode (with auto-reload)
python api_server.py

# Or using uvicorn directly
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access the API
- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

---

## 📡 API Endpoints

### Core Audit Endpoints

#### POST /api/v1/audit
Perform contract compliance audit

**Request:**
```json
{
  "contract_text": "Payment shall be made within 90 days...",
  "strictness_level": "Medium",
  "policy_ids": ["uuid1", "uuid2"],
  "options": {
    "detailed_citations": true,
    "export_format": "json"
  }
}
```

**Response:**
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
  ],
  "export_url": "/api/v1/exports/550e8400-e29b-41d4-a716-446655440000.pdf"
}
```

#### GET /api/v1/audits
List audit history with pagination

**Query Parameters:**
- `page` (int, default: 1)
- `limit` (int, default: 20, max: 100)
- `start_date` (ISO datetime)
- `end_date` (ISO datetime)
- `verdict` (Compliant | Non-Compliant | Review Needed)

**Example:**
```bash
curl "http://localhost:8000/api/v1/audits?page=1&limit=10&verdict=Non-Compliant"
```

#### GET /api/v1/audits/{audit_id}
Get specific audit details

**Example:**
```bash
curl "http://localhost:8000/api/v1/audits/550e8400-e29b-41d4-a716-446655440000"
```

---

### Policy Management Endpoints

#### POST /api/v1/policies/ingest
Ingest a policy document

**Request:**
```json
{
  "file_path": "data/clean_source/procurement_policy.pdf"
}
```

**Response:**
```json
{
  "status": "Success",
  "message": "Document successfully ingested: procurement_policy.pdf"
}
```

#### GET /api/v1/database/status
Get vector database status

**Response:**
```json
{
  "status": "Success",
  "database_initialized": true,
  "document_count": 9,
  "message": "Database contains 9 document chunks"
}
```

---

### Health Check

#### GET /api/v1/health
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-01T12:00:00Z"
}
```

---

## 🧪 Testing the API

### Using cURL

**1. Perform an audit:**
```bash
curl -X POST "http://localhost:8000/api/v1/audit" \
  -H "Content-Type: application/json" \
  -d '{
    "contract_text": "Payment shall be made within 90 days of invoice receipt.",
    "strictness_level": "Medium"
  }'
```

**2. List audits:**
```bash
curl "http://localhost:8000/api/v1/audits?page=1&limit=5"
```

**3. Check database status:**
```bash
curl "http://localhost:8000/api/v1/database/status"
```

### Using Python requests

```python
import requests

# Perform audit
response = requests.post(
    "http://localhost:8000/api/v1/audit",
    json={
        "contract_text": "Payment terms are Net-90.",
        "strictness_level": "High"
    }
)
print(response.json())

# Get audit history
audits = requests.get("http://localhost:8000/api/v1/audits").json()
print(f"Total audits: {audits['total']}")
```

### Using JavaScript/Fetch

```javascript
// Perform audit
fetch('http://localhost:8000/api/v1/audit', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    contract_text: 'Payment shall be made within 90 days...',
    strictness_level: 'Medium'
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

---

## 🔧 Configuration

### Environment Variables
Same as backend - uses `.env` file:
```env
MISTRAL_API_KEY=your_key_here
CHROMA_DB_DIR=./chroma_db_data
```

### CORS Configuration
Update in `api_server.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📊 Response Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 404 | Not Found (audit ID doesn't exist) |
| 500 | Internal Server Error |

---

## 🚀 Production Deployment

### Using Docker
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn api_server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 📝 Notes

- **In-Memory Storage**: Current implementation uses in-memory dict for audit history. Replace with database (PostgreSQL, MongoDB) for production.
- **Authentication**: Add JWT or API key authentication for production use.
- **Rate Limiting**: Implement rate limiting to prevent abuse.
- **Export Feature**: PDF export endpoint is placeholder - implement actual PDF generation.

---

**Status**: API Ready ✅ | Documentation Complete ✅ | Production-Ready with DB 🔄
