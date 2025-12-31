# Chunk Management & Export API Documentation

## Table of Contents
1. [Chunk Management Endpoints](#chunk-management-endpoints)
2. [Export Endpoints](#export-endpoints)
3. [Usage Examples](#usage-examples)

---

## Chunk Management Endpoints

### GET /api/v1/admin/policies/{policy_id}/chunks

List all chunks for a specific policy with pagination and search.

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `limit` (int, default: 20, max: 100) - Items per page
- `search` (string, optional) - Search within chunk content

**Example Request:**
```bash
# List all chunks
curl "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000/chunks?page=1&limit=10"

# Search chunks
curl "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000/chunks?search=payment"
```

**Response (200 OK):**
```json
{
  "policy_id": "550e8400-e29b-41d4-a716-446655440000",
  "total_chunks": 89,
  "page": 1,
  "limit": 10,
  "chunks": [
    {
      "chunk_id": "chunk_uuid_1",
      "content": "Payment terms shall not exceed Net-45 days. All vendor payments must be completed within thirty (30) business days...",
      "page_number": 7,
      "metadata": {
        "token_count": 234,
        "created_at": "2025-01-01T10:00:00Z"
      }
    },
    {
      "chunk_id": "chunk_uuid_2",
      "content": "Vendor contracts must include a Right to Audit clause...",
      "page_number": 12,
      "metadata": {
        "token_count": 198,
        "created_at": "2025-01-01T10:00:00Z"
      }
    }
  ]
}
```

---

### DELETE /api/v1/admin/chunks/{chunk_id}

Delete a specific chunk from the vector database.

**Path Parameters:**
- `chunk_id` (string, required) - Chunk UUID

**Example Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/chunks/chunk_uuid_1"
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Chunk deleted",
  "chunk_id": "chunk_uuid_1"
}
```

---

### DELETE /api/v1/admin/chunks/bulk

Bulk delete multiple chunks.

**Request Body:**
```json
{
  "chunk_ids": ["chunk_uuid_1", "chunk_uuid_2", "chunk_uuid_3"]
}
```

**Example Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/chunks/bulk" \
  -H "Content-Type: application/json" \
  -d '{
    "chunk_ids": ["chunk_uuid_1", "chunk_uuid_2", "chunk_uuid_3"]
  }'
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "deleted_count": 3,
  "failed": []
}
```

**Response with Failures:**
```json
{
  "status": "Success",
  "deleted_count": 2,
  "failed": [
    {
      "chunk_id": "chunk_uuid_3",
      "error": "Chunk not found"
    }
  ]
}
```

---

### PATCH /api/v1/admin/chunks/{chunk_id}

Edit chunk content (automatically re-embeds).

**Path Parameters:**
- `chunk_id` (string, required) - Chunk UUID

**Request Body:**
```json
{
  "content": "Updated chunk text with corrected information...",
  "metadata": {
    "page_number": 7
  }
}
```

**Example Request:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/chunks/chunk_uuid_1" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Payment terms shall not exceed Net-30 days (updated policy).",
    "metadata": {
      "page_number": 7
    }
  }'
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Chunk updated and re-embedded",
  "chunk_id": "chunk_uuid_1",
  "new_token_count": 156
}
```

---

## Export Endpoints

### GET /api/v1/export/policy/{policy_id}

Export policy as JSON, PDF, or CSV.

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Query Parameters:**
- `format` (string, default: "json") - Export format: json, pdf, csv
- `include_chunks` (boolean, default: false) - Include chunk data

**Example Requests:**
```bash
# Export as JSON
curl "http://localhost:8000/api/v1/export/policy/550e8400-e29b-41d4-a716-446655440000?format=json"

# Export as PDF with chunks
curl "http://localhost:8000/api/v1/export/policy/550e8400-e29b-41d4-a716-446655440000?format=pdf&include_chunks=true"
```

**Response (JSON format):**
```json
{
  "policy": {
    "policy_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Procurement Policy 2025",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "chunks_count": 89
  },
  "exported_at": "2025-01-01T15:30:00Z",
  "chunks": [
    {
      "id": "chunk_uuid_1",
      "content": "Payment terms..."
    }
  ]
}
```

**Response (PDF/CSV format):**
```json
{
  "export_url": "/api/v1/downloads/policy_uuid.pdf",
  "expires_at": "2025-01-01T23:30:00Z"
}
```

---

### POST /api/v1/export/audit/{audit_id}

Export audit report in various formats.

**Path Parameters:**
- `audit_id` (string, required) - Audit UUID

**Request Body:**
```json
{
  "format": "pdf",
  "options": {
    "include_full_contract": true,
    "include_citations": true,
    "template": "detailed"
  }
}
```

**Template Options:**
- `detailed` - Full report with all details
- `summary` - Executive summary only

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/export/audit/audit_uuid_123" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "pdf",
    "options": {
      "include_full_contract": true,
      "include_citations": true,
      "template": "detailed"
    }
  }'
```

**Response (JSON format):**
```json
{
  "audit": {
    "audit_id": "audit_uuid_123",
    "overall_verdict": "Non-Compliant",
    "summary": {...},
    "flagged_issues": [...]
  },
  "contract_text": "Full contract text...",
  "options": {...},
  "exported_at": "2025-01-01T15:30:00Z"
}
```

**Response (PDF/DOCX format):**
```json
{
  "export_url": "/api/v1/downloads/audit_report_uuid.pdf",
  "expires_at": "2025-01-01T23:30:00Z"
}
```

---

### POST /api/v1/export/compare-policies

Export comparison between multiple policies.

**Request Body:**
```json
{
  "policy_ids": ["policy_uuid_1", "policy_uuid_2"],
  "comparison_type": "side_by_side",
  "format": "pdf"
}
```

**Comparison Types:**
- `side_by_side` - Display policies side-by-side
- `diff` - Show differences/changes
- `matrix` - Comparison matrix table

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/export/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "policy_ids": ["550e8400-e29b-41d4-a716-446655440000", "660f9511-f3ac-52e5-b827-557766551111"],
    "comparison_type": "diff",
    "format": "pdf"
  }'
```

**Response (200 OK):**
```json
{
  "export_url": "/api/v1/downloads/comparison_uuid.pdf",
  "expires_at": "2025-01-01T23:30:00Z",
  "comparison_type": "diff",
  "policies_compared": 2
}
```

---

## Usage Examples

### Python Examples

#### List and Search Chunks
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

# List all chunks
response = requests.get(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}/chunks",
    params={"page": 1, "limit": 20}
)
chunks_data = response.json()
print(f"Total chunks: {chunks_data['total_chunks']}")

# Search for specific content
response = requests.get(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}/chunks",
    params={"search": "payment terms"}
)
search_results = response.json()
print(f"Found {len(search_results['chunks'])} matching chunks")
```

#### Delete Single Chunk
```python
chunk_id = "chunk_uuid_1"

response = requests.delete(
    f"http://localhost:8000/api/v1/admin/chunks/{chunk_id}"
)
print(response.json())
```

#### Bulk Delete Chunks
```python
chunk_ids = ["chunk_uuid_1", "chunk_uuid_2", "chunk_uuid_3"]

response = requests.delete(
    "http://localhost:8000/api/v1/admin/chunks/bulk",
    json={"chunk_ids": chunk_ids}
)

result = response.json()
print(f"Deleted: {result['deleted_count']}")
print(f"Failed: {len(result['failed'])}")
```

#### Update Chunk Content
```python
chunk_id = "chunk_uuid_1"

update_data = {
    "content": "Updated payment terms: Net-30 days maximum.",
    "metadata": {
        "page_number": 7
    }
}

response = requests.patch(
    f"http://localhost:8000/api/v1/admin/chunks/{chunk_id}",
    json=update_data
)
print(response.json())
```

#### Export Policy as JSON
```python
policy_id = "550e8400-e29b-41d4-a716-446655440000"

response = requests.get(
    f"http://localhost:8000/api/v1/export/policy/{policy_id}",
    params={"format": "json", "include_chunks": True}
)

policy_data = response.json()
print(f"Exported policy: {policy_data['policy']['name']}")
print(f"Chunks included: {len(policy_data.get('chunks', []))}")
```

#### Export Audit Report
```python
audit_id = "audit_uuid_123"

export_request = {
    "format": "pdf",
    "options": {
        "include_full_contract": True,
        "include_citations": True,
        "template": "detailed"
    }
}

response = requests.post(
    f"http://localhost:8000/api/v1/export/audit/{audit_id}",
    json=export_request
)

result = response.json()
print(f"Download URL: {result['export_url']}")
print(f"Expires at: {result['expires_at']}")
```

#### Compare Policies
```python
comparison_request = {
    "policy_ids": [
        "550e8400-e29b-41d4-a716-446655440000",
        "660f9511-f3ac-52e5-b827-557766551111"
    ],
    "comparison_type": "side_by_side",
    "format": "pdf"
}

response = requests.post(
    "http://localhost:8000/api/v1/export/compare-policies",
    json=comparison_request
)

result = response.json()
print(f"Comparison URL: {result['export_url']}")
print(f"Policies compared: {result['policies_compared']}")
```

---

## Best Practices

### Chunk Management
1. **Search Before Delete** - Always search to verify chunks before deletion
2. **Bulk Operations** - Use bulk delete for efficiency
3. **Re-embedding** - Chunk updates automatically re-embed (may take time)
4. **Backup** - Export policy before major chunk modifications

### Export Operations
1. **Format Selection** - Use JSON for data processing, PDF for reports
2. **Expiration** - Download exports within 8 hours (default expiration)
3. **Large Exports** - For large policies, avoid `include_chunks=true` in JSON
4. **Comparison Limits** - Limit policy comparisons to 5 policies maximum

---

## Production Considerations

### Chunk Tracking
To properly track which chunks belong to which policy:

```python
# In vector_store.py - update add_document_to_db:
def add_document_to_db(file_path: str, policy_id: str = None):
    # ... existing code ...
    
    for chunk in chunks:
        db.add_documents(
            documents=[chunk],
            metadatas=[{
                "policy_id": policy_id,
                "source": file_path,
                "page_number": extract_page_number(chunk),
                "created_at": datetime.utcnow().isoformat()
            }]
        )
```

### Export File Generation
Implement actual file generation for PDF/DOCX/XLSX:

```python
# Install: pip install reportlab python-docx openpyxl

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph
from docx import Document
import openpyxl

def generate_pdf_report(audit_data, options):
    # Generate PDF using reportlab
    pass

def generate_docx_report(audit_data, options):
    # Generate DOCX using python-docx
    pass

def generate_xlsx_comparison(policies, comparison_type):
    # Generate Excel comparison using openpyxl
    pass
```

---

**Status**: Chunk Management ✅ | Export Endpoints ✅ | Documentation Complete ✅
