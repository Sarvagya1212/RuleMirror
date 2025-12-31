# Admin API Endpoint Updates

## Enhanced DELETE Endpoint

### DELETE /api/v1/admin/policies/{policy_id}

**Purpose:** Delete policy and all its chunks from the vector database.

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000"
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Policy and 89 chunks deleted",
  "policy_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Implementation Notes:**
- Removes policy metadata from storage
- Deletes all associated chunks from vector database
- Returns count of deleted chunks
- Hard delete (not reversible)

**Production Implementation:**
To fully delete chunks from ChromaDB, you need to:
1. Track `policy_id` in chunk metadata during ingestion
2. Query ChromaDB for chunks with matching `policy_id`
3. Delete those specific chunks

```python
# In vector_store.py - update add_document_to_db:
for chunk in chunks:
    db.add_documents(
        documents=[chunk],
        metadatas=[{"policy_id": policy_id, "source": file_path}]
    )

# In api_server.py - delete endpoint:
from backend.vector_store import get_db
db = get_db()
db.delete(where={"policy_id": policy_id})
```

---

## Enhanced PATCH Endpoint

### PATCH /api/v1/admin/policies/{policy_id}

**Purpose:** Update policy metadata and/or status.

**Request Structure:**
```json
{
  "status": "Inactive",
  "metadata": {
    "name": "Updated Policy Name",
    "tags": ["new", "tags"],
    "description": "Updated description"
  }
}
```

**Fields:**
- `status` (optional): "Active" | "Inactive" | "Archived"
- `metadata` (optional): Object with updatable fields
  - `name`: Policy name
  - `category`: Policy category
  - `version`: Policy version
  - `tags`: Array of tags
  - `description`: Policy description

**Example 1: Update Status Only**
```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Inactive"
  }'
```

**Example 2: Update Metadata Only**
```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {
      "name": "Procurement Policy 2025 (Revised)",
      "tags": ["procurement", "vendor", "payment", "2025", "revised"]
    }
  }'
```

**Example 3: Update Both**
```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Active",
    "metadata": {
      "name": "Procurement Policy 2025 (Final)",
      "description": "Final version approved by legal team",
      "tags": ["procurement", "vendor", "payment", "2025", "final", "approved"]
    }
  }'
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Policy updated successfully",
  "policy": {
    "policy_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Procurement Policy 2025 (Final)",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "tags": ["procurement", "vendor", "payment", "2025", "final", "approved"],
    "description": "Final version approved by legal team",
    "filename": "procurement_policy_2025.pdf",
    "file_path": "data/policies/550e8400_procurement_policy_2025.pdf",
    "status": "Active",
    "chunks_count": 89,
    "created_at": "2025-01-01T10:00:00Z",
    "last_used": null,
    "usage_count": 0
  }
}
```

**Error Responses:**
- `400 Bad Request` - Invalid status value
- `404 Not Found` - Policy ID doesn't exist
- `500 Internal Server Error` - Update failed

---

## Python Examples

### Delete Policy
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

response = requests.delete(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}"
)

result = response.json()
print(f"Status: {result['status']}")
print(f"Message: {result['message']}")
print(f"Policy ID: {result['policy_id']}")
```

### Update Policy Status
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

# Deactivate policy
response = requests.patch(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}",
    json={"status": "Inactive"}
)

print(response.json())
```

### Update Policy Metadata
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

update_data = {
    "metadata": {
        "name": "Updated Policy Name",
        "tags": ["updated", "2025"],
        "description": "This policy has been updated"
    }
}

response = requests.patch(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}",
    json=update_data
)

print(response.json())
```

### Update Both Status and Metadata
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

update_data = {
    "status": "Active",
    "metadata": {
        "name": "Procurement Policy 2025 (Final)",
        "description": "Approved and activated",
        "tags": ["procurement", "active", "2025"]
    }
}

response = requests.patch(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}",
    json=update_data
)

result = response.json()
print(f"Updated: {result['policy']['name']}")
print(f"Status: {result['policy']['status']}")
```

---

## Status Workflow

### Typical Policy Lifecycle

1. **Upload** → Status: `Active`
2. **Review/Testing** → Status: `Inactive` (temporarily disabled)
3. **Approval** → Status: `Active` (re-enabled)
4. **Superseded** → Status: `Archived` (old version)
5. **Delete** → Removed from system

### Status Meanings

| Status | Meaning | Use Case |
|--------|---------|----------|
| `Active` | Currently in use | Production policies |
| `Inactive` | Temporarily disabled | Under review, testing |
| `Archived` | Soft-deleted | Old versions, deprecated |

---

## Validation Rules

### Status Field
- Must be one of: "Active", "Inactive", "Archived"
- Case-sensitive
- Returns 400 error if invalid

### Metadata Fields
- Only specified fields can be updated
- Allowed: name, category, version, tags, description
- Other fields are ignored
- No validation on field values (add as needed)

---

**Updated:** December 31, 2025
