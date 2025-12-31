# Admin Policy Management API Guide

## Overview

The Admin Policy Management endpoints provide comprehensive control over policy documents, including file upload, metadata management, and detailed analytics.

---

## Endpoints

### POST /api/v1/admin/policies

Upload and ingest a new policy document with metadata.

**Content-Type:** `multipart/form-data`

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | File | ✅ Yes | PDF policy document |
| `metadata` | JSON string | ✅ Yes | Policy metadata (see below) |

**Metadata Structure:**
```json
{
  "name": "Procurement Policy 2025",
  "category": "Procurement",
  "version": "2.0",
  "effective_date": "2025-01-01",
  "tags": ["procurement", "vendor", "payment"],
  "description": "Updated procurement guidelines"
}
```

**Required Metadata Fields:**
- `name` (string) - Policy name
- `category` (string) - Policy category
- `version` (string) - Policy version
- `effective_date` (string) - ISO date format

**Optional Metadata Fields:**
- `tags` (array of strings) - Searchable tags
- `description` (string) - Policy description

**Example Request (cURL):**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/policies" \
  -F "file=@procurement_policy_2025.pdf" \
  -F 'metadata={
    "name": "Procurement Policy 2025",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "tags": ["procurement", "vendor", "payment"],
    "description": "Updated procurement guidelines"
  }'
```

**Example Request (Python):**
```python
import requests
import json

url = "http://localhost:8000/api/v1/admin/policies"

metadata = {
    "name": "Procurement Policy 2025",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "tags": ["procurement", "vendor", "payment"],
    "description": "Updated procurement guidelines"
}

files = {
    'file': open('procurement_policy_2025.pdf', 'rb')
}

data = {
    'metadata': json.dumps(metadata)
}

response = requests.post(url, files=files, data=data)
print(response.json())
```

**Response (200 OK):**
```json
{
  "policy_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "Success",
  "message": "Policy ingested successfully",
  "details": {
    "filename": "procurement_policy_2025.pdf",
    "pages_processed": 45,
    "chunks_created": 89,
    "embedding_time_seconds": 23.4
  }
}
```

**Error Responses:**
- `400 Bad Request` - Invalid metadata or missing required fields
- `500 Internal Server Error` - File processing or ingestion failed

---

### GET /api/v1/admin/policies

List all policies with metadata and usage statistics.

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/admin/policies"
```

**Response (200 OK):**
```json
{
  "total": 3,
  "policies": [
    {
      "policy_id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Procurement Policy 2025",
      "category": "Procurement",
      "version": "2.0",
      "effective_date": "2025-01-01",
      "status": "Active",
      "chunks_count": 89,
      "created_at": "2025-01-01T10:00:00Z",
      "last_used": "2025-01-03T15:30:00Z",
      "usage_count": 47
    },
    {
      "policy_id": "660f9511-f3ac-52e5-b827-557766551111",
      "name": "HR Policy 2024",
      "category": "Human Resources",
      "version": "1.5",
      "effective_date": "2024-06-01",
      "status": "Active",
      "chunks_count": 62,
      "created_at": "2024-06-01T08:00:00Z",
      "last_used": "2025-01-02T11:20:00Z",
      "usage_count": 123
    }
  ]
}
```

**Policy Status Values:**
- `Active` - Currently in use
- `Inactive` - Temporarily disabled
- `Archived` - Soft-deleted

---

### GET /api/v1/admin/policies/{policy_id}

Get detailed policy information including statistics and chunk previews.

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000"
```

**Response (200 OK):**
```json
{
  "policy_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Procurement Policy 2025",
  "metadata": {
    "name": "Procurement Policy 2025",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "tags": ["procurement", "vendor", "payment"],
    "description": "Updated procurement guidelines"
  },
  "statistics": {
    "total_chunks": 89,
    "average_chunk_size": 850,
    "total_tokens": 75650
  },
  "sample_chunks": [
    {
      "chunk_id": "chunk_uuid_1",
      "content": "Payment terms shall not exceed Net-45 days. All vendor payments must be completed within thirty (30) business days of invoice receipt...",
      "page_number": 7,
      "token_count": 234
    },
    {
      "chunk_id": "chunk_uuid_2",
      "content": "Vendor contracts must include a Right to Audit clause allowing the company to review vendor's books and records...",
      "page_number": 12,
      "token_count": 198
    }
  ]
}
```

**Error Responses:**
- `404 Not Found` - Policy ID doesn't exist

---

### PATCH /api/v1/admin/policies/{policy_id}

Update policy metadata.

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Request Body:**
```json
{
  "name": "Updated Policy Name",
  "description": "New description",
  "status": "Inactive",
  "tags": ["new", "tags"]
}
```

**Updatable Fields:**
- `name` - Policy name
- `category` - Policy category
- `version` - Policy version
- `description` - Policy description
- `tags` - Policy tags
- `status` - Policy status (Active/Inactive/Archived)

**Example Request:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Updated procurement guidelines for 2025",
    "tags": ["procurement", "vendor", "payment", "2025"]
  }'
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Policy metadata updated",
  "policy": {
    "policy_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Procurement Policy 2025",
    "category": "Procurement",
    "version": "2.0",
    "effective_date": "2025-01-01",
    "tags": ["procurement", "vendor", "payment", "2025"],
    "description": "Updated procurement guidelines for 2025",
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
- `404 Not Found` - Policy ID doesn't exist

---

### DELETE /api/v1/admin/policies/{policy_id}

Delete a policy (soft delete - marks as Archived).

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Example Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/policies/550e8400-e29b-41d4-a716-446655440000"
```

**Response (200 OK):**
```json
{
  "status": "Success",
  "message": "Policy 550e8400-e29b-41d4-a716-446655440000 archived successfully"
}
```

**Note:** This is a soft delete. The policy is marked as "Archived" but not physically removed from the database. This allows for recovery if needed.

**Error Responses:**
- `404 Not Found` - Policy ID doesn't exist

---

## Complete Workflow Example

### 1. Upload a New Policy

```python
import requests
import json

# Prepare metadata
metadata = {
    "name": "Data Protection Policy 2025",
    "category": "Compliance",
    "version": "3.0",
    "effective_date": "2025-01-01",
    "tags": ["gdpr", "privacy", "data-protection"],
    "description": "GDPR compliance guidelines"
}

# Upload policy
with open('data_protection_policy.pdf', 'rb') as f:
    response = requests.post(
        "http://localhost:8000/api/v1/admin/policies",
        files={'file': f},
        data={'metadata': json.dumps(metadata)}
    )

policy_data = response.json()
policy_id = policy_data['policy_id']
print(f"Policy uploaded: {policy_id}")
print(f"Chunks created: {policy_data['details']['chunks_created']}")
```

### 2. List All Policies

```python
# Get all policies
response = requests.get("http://localhost:8000/api/v1/admin/policies")
policies = response.json()

print(f"Total policies: {policies['total']}")
for policy in policies['policies']:
    print(f"- {policy['name']} (v{policy['version']}): {policy['chunks_count']} chunks")
```

### 3. Get Policy Details

```python
# Get detailed information
response = requests.get(f"http://localhost:8000/api/v1/admin/policies/{policy_id}")
details = response.json()

print(f"Policy: {details['name']}")
print(f"Statistics:")
print(f"  - Total chunks: {details['statistics']['total_chunks']}")
print(f"  - Avg chunk size: {details['statistics']['average_chunk_size']}")
print(f"  - Total tokens: {details['statistics']['total_tokens']}")

print(f"\nSample chunks:")
for chunk in details['sample_chunks'][:3]:
    print(f"  - {chunk['content'][:100]}...")
```

### 4. Update Policy Metadata

```python
# Update description and tags
update_data = {
    "description": "Updated GDPR compliance guidelines for 2025",
    "tags": ["gdpr", "privacy", "data-protection", "2025", "updated"]
}

response = requests.patch(
    f"http://localhost:8000/api/v1/admin/policies/{policy_id}",
    json=update_data
)

print(f"Update status: {response.json()['status']}")
```

### 5. Archive Policy

```python
# Soft delete (archive)
response = requests.delete(f"http://localhost:8000/api/v1/admin/policies/{policy_id}")
print(f"Archive status: {response.json()['message']}")
```

---

## Frontend Integration Example

### React Component

```jsx
import React, { useState } from 'react';
import axios from 'axios';

const PolicyUpload = () => {
  const [file, setFile] = useState(null);
  const [metadata, setMetadata] = useState({
    name: '',
    category: '',
    version: '',
    effective_date: '',
    tags: [],
    description: ''
  });

  const handleUpload = async () => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('metadata', JSON.stringify(metadata));

    try {
      const response = await axios.post(
        'http://localhost:8000/api/v1/admin/policies',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' }
        }
      );
      
      console.log('Policy uploaded:', response.data);
      alert(`Policy uploaded successfully! ID: ${response.data.policy_id}`);
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Upload failed: ' + error.response?.data?.detail);
    }
  };

  return (
    <div>
      <h2>Upload Policy</h2>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <input 
        placeholder="Policy Name"
        value={metadata.name}
        onChange={(e) => setMetadata({...metadata, name: e.target.value})}
      />
      {/* Add more input fields for other metadata */}
      <button onClick={handleUpload}>Upload</button>
    </div>
  );
};

export default PolicyUpload;
```

---

## Best Practices

### 1. Metadata Management
- Use consistent naming conventions
- Include version numbers for tracking
- Add descriptive tags for searchability
- Keep descriptions concise but informative

### 2. File Organization
- Policies are stored in `data/policies/`
- Filenames include policy_id prefix
- Original filenames are preserved in metadata

### 3. Status Management
- Use `Active` for current policies
- Use `Inactive` for temporarily disabled policies
- Use `Archived` for soft-deleted policies
- Never hard-delete policies (maintain audit trail)

### 4. Error Handling
- Always validate metadata before upload
- Check file size limits (implement if needed)
- Handle network errors gracefully
- Provide user-friendly error messages

---

## Production Considerations

### Database Migration
Current implementation uses in-memory storage. For production:

```python
# Replace in-memory dicts with database
# Example with SQLAlchemy:

from sqlalchemy import create_engine, Column, String, Integer, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Policy(Base):
    __tablename__ = 'policies'
    
    policy_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String)
    version = Column(String)
    effective_date = Column(DateTime)
    tags = Column(JSON)
    description = Column(String)
    filename = Column(String)
    file_path = Column(String)
    status = Column(String, default='Active')
    chunks_count = Column(Integer)
    created_at = Column(DateTime)
    usage_count = Column(Integer, default=0)
```

### File Storage
- Use cloud storage (S3, GCS) for scalability
- Implement file size limits
- Add virus scanning
- Enable versioning

### Security
- Add authentication (JWT, API keys)
- Implement role-based access control (RBAC)
- Validate file types (PDF only)
- Sanitize metadata inputs

---

**Status**: Admin Endpoints Ready ✅ | File Upload Supported ✅ | Metadata Tracking ✅
