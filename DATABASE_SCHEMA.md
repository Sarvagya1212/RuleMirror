# Database Schema Documentation

## Overview

RuleMirror uses a relational database (SQLite for development, PostgreSQL for production) to store metadata about policies, chunks, audits, and users. The vector embeddings are stored separately in ChromaDB.

---

## Database Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Metadata Database                         │
│              (SQLite / PostgreSQL)                           │
│                                                              │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐                │
│  │ Policies │   │  Chunks  │   │  Audits  │                │
│  └────┬─────┘   └────┬─────┘   └────┬─────┘                │
│       │              │              │                        │
│       └──────────────┴──────────────┘                        │
│                      │                                       │
│  ┌──────────┐   ┌───┴────────┐   ┌──────────┐              │
│  │  Users   │   │AuditIssues │   │AuditLogs │              │
│  └──────────┘   └────────────┘   └──────────┘              │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    Vector Database                           │
│                     (ChromaDB)                               │
│                                                              │
│              Embeddings + Semantic Search                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Tables

### 1. policies

Stores policy document metadata.

**Columns:**
- `policy_id` (VARCHAR(36), PK) - Unique policy identifier
- `name` (VARCHAR(255), NOT NULL) - Policy name
- `filename` (VARCHAR(255), NOT NULL) - Original filename
- `category` (VARCHAR(100)) - Policy category (e.g., "Procurement")
- `version` (VARCHAR(50)) - Policy version
- `effective_date` (DATE) - When policy becomes effective
- `status` (VARCHAR(20)) - Active | Inactive | Archived
- `description` (TEXT) - Policy description
- `tags` (JSON) - Array of tags for categorization
- `file_path` (VARCHAR(512)) - Path to PDF file
- `file_size_bytes` (INTEGER) - File size in bytes
- `pages_count` (INTEGER) - Number of pages
- `chunks_count` (INTEGER) - Number of chunks created
- `created_at` (TIMESTAMP) - Creation timestamp
- `updated_at` (TIMESTAMP) - Last update timestamp
- `created_by` (VARCHAR(36)) - User ID who created
- `last_used_at` (TIMESTAMP) - Last usage timestamp
- `usage_count` (INTEGER) - Number of times used

**Indexes:**
- `idx_policies_status` on `status`
- `idx_policies_category` on `category`
- `idx_policies_created_at` on `created_at`

**Relationships:**
- One-to-Many with `chunks`

---

### 2. chunks

Stores chunk metadata (actual embeddings in ChromaDB).

**Columns:**
- `chunk_id` (VARCHAR(36), PK) - Unique chunk identifier
- `policy_id` (VARCHAR(36), FK, NOT NULL) - References `policies.policy_id`
- `content` (TEXT, NOT NULL) - Chunk text content
- `page_number` (INTEGER) - Page number in source document
- `chunk_index` (INTEGER) - Sequential index within policy
- `token_count` (INTEGER) - Estimated token count
- `chroma_id` (VARCHAR(255), UNIQUE) - Reference to ChromaDB entry
- `metadata` (JSON) - Additional metadata
- `created_at` (TIMESTAMP) - Creation timestamp
- `updated_at` (TIMESTAMP) - Last update timestamp

**Indexes:**
- `idx_chunks_policy_id` on `policy_id`
- `idx_chunks_page_number` on `page_number`

**Relationships:**
- Many-to-One with `policies`

**Foreign Keys:**
- `policy_id` → `policies.policy_id` (CASCADE DELETE)

---

### 3. audits

Stores audit execution records.

**Columns:**
- `audit_id` (VARCHAR(36), PK) - Unique audit identifier
- `contract_name` (VARCHAR(255)) - Contract name
- `contract_text` (TEXT) - Full contract text
- `strictness_level` (VARCHAR(20)) - Low | Medium | High
- `overall_verdict` (VARCHAR(50)) - Compliant | Non-Compliant | Review Needed
- `issues_count` (INTEGER) - Total issues found
- `high_severity_count` (INTEGER) - High severity issues
- `medium_severity_count` (INTEGER) - Medium severity issues
- `low_severity_count` (INTEGER) - Low severity issues
- `processing_time_seconds` (FLOAT) - Processing time
- `created_at` (TIMESTAMP) - Audit timestamp
- `created_by` (VARCHAR(36)) - User ID who ran audit
- `policy_ids` (JSON) - Array of policy UUIDs used

**Indexes:**
- `idx_audits_verdict` on `overall_verdict`
- `idx_audits_created_at` on `created_at`
- `idx_audits_created_by` on `created_by`

**Relationships:**
- One-to-Many with `audit_issues`

---

### 4. audit_issues

Stores individual issues found in audits.

**Columns:**
- `issue_id` (VARCHAR(36), PK) - Unique issue identifier
- `audit_id` (VARCHAR(36), FK, NOT NULL) - References `audits.audit_id`
- `clause_id` (VARCHAR(100)) - Clause identifier
- `severity` (VARCHAR(20)) - High | Medium | Low
- `issue_description` (TEXT) - Description of the issue
- `citation_text` (TEXT) - Relevant policy text
- `citation_source` (VARCHAR(255)) - Source reference
- `policy_id` (VARCHAR(36)) - Policy that flagged this
- `chunk_id` (VARCHAR(36)) - Chunk that matched
- `confidence_score` (FLOAT) - AI confidence (0-1)

**Indexes:**
- `idx_audit_issues_audit_id` on `audit_id`
- `idx_audit_issues_severity` on `severity`

**Relationships:**
- Many-to-One with `audits`

**Foreign Keys:**
- `audit_id` → `audits.audit_id` (CASCADE DELETE)

---

### 5. users

Stores user accounts for authentication.

**Columns:**
- `user_id` (VARCHAR(36), PK) - Unique user identifier
- `username` (VARCHAR(100), UNIQUE, NOT NULL) - Username
- `email` (VARCHAR(255), UNIQUE, NOT NULL) - Email address
- `password_hash` (VARCHAR(255)) - Hashed password
- `role` (VARCHAR(20)) - admin | user | viewer
- `created_at` (TIMESTAMP) - Account creation timestamp
- `last_login` (TIMESTAMP) - Last login timestamp
- `is_active` (BOOLEAN) - Account active status

**Roles:**
- `admin` - Full access to all features
- `user` - Can run audits and view policies
- `viewer` - Read-only access

---

### 6. audit_logs

Stores audit trail for admin actions.

**Columns:**
- `log_id` (VARCHAR(36), PK) - Unique log identifier
- `user_id` (VARCHAR(36)) - User who performed action
- `action` (VARCHAR(100)) - Action performed (e.g., "policy_deleted")
- `resource_type` (VARCHAR(50)) - Type of resource (policy, chunk, audit)
- `resource_id` (VARCHAR(36)) - ID of affected resource
- `details` (JSON) - Additional details
- `ip_address` (VARCHAR(45)) - User's IP address
- `timestamp` (TIMESTAMP) - Action timestamp

**Indexes:**
- `idx_audit_logs_user_id` on `user_id`
- `idx_audit_logs_timestamp` on `timestamp`

**Common Actions:**
- `policy_created`, `policy_updated`, `policy_deleted`
- `chunk_edited`, `chunk_deleted`
- `audit_run`, `audit_exported`
- `user_login`, `user_logout`

---

## Setup Instructions

### 1. Install Dependencies

```bash
pip install sqlalchemy alembic psycopg2-binary  # PostgreSQL
# OR
pip install sqlalchemy alembic  # SQLite only
```

### 2. Initialize Database (Python)

```python
from backend.database_models import init_database

# SQLite (development)
db = init_database("sqlite:///./rulemirror.db")

# PostgreSQL (production)
db = init_database("postgresql://user:password@localhost/rulemirror")
```

### 3. Run SQL Migration (Alternative)

```bash
# SQLite
sqlite3 rulemirror.db < migrations/001_initial_schema.sql

# PostgreSQL
psql -U username -d rulemirror -f migrations/001_initial_schema.sql
```

---

## Usage Examples

### Create Policy

```python
from backend.database_models import Database, Policy
from datetime import date

db = Database("sqlite:///./rulemirror.db")
session = db.get_session()

policy = Policy(
    name="Procurement Policy 2025",
    filename="procurement_policy.pdf",
    category="Procurement",
    version="2.0",
    effective_date=date(2025, 1, 1),
    status="Active",
    description="Updated procurement guidelines",
    tags=["procurement", "vendor", "payment"],
    file_path="data/policies/procurement_policy.pdf",
    file_size_bytes=1024000,
    pages_count=45,
    chunks_count=89
)

session.add(policy)
session.commit()
print(f"Created policy: {policy.policy_id}")
session.close()
```

### Query Policies

```python
# Get all active policies
policies = session.query(Policy).filter_by(status="Active").all()

# Get policies by category
procurement_policies = session.query(Policy)\
    .filter_by(category="Procurement")\
    .order_by(Policy.created_at.desc())\
    .all()

# Search by name
policy = session.query(Policy)\
    .filter(Policy.name.like("%Procurement%"))\
    .first()
```

### Create Audit with Issues

```python
from backend.database_models import Audit, AuditIssue

audit = Audit(
    contract_name="Vendor Agreement 2025",
    contract_text="Full contract text...",
    strictness_level="Medium",
    overall_verdict="Non-Compliant",
    issues_count=3,
    high_severity_count=1,
    medium_severity_count=2,
    low_severity_count=0,
    processing_time_seconds=8.3,
    policy_ids=["policy_uuid_1", "policy_uuid_2"]
)

session.add(audit)
session.flush()  # Get audit_id

# Add issues
issue = AuditIssue(
    audit_id=audit.audit_id,
    clause_id="clause_1",
    severity="High",
    issue_description="Payment terms exceed policy maximum",
    citation_text="Payment shall not exceed Net-45 days",
    citation_source="procurement_policy.pdf, Page 7",
    confidence_score=0.95
)

session.add(issue)
session.commit()
```

### Log Admin Action

```python
from backend.database_models import AuditLog

log = AuditLog(
    user_id="user_uuid_123",
    action="policy_deleted",
    resource_type="policy",
    resource_id="policy_uuid_456",
    details={"reason": "Superseded by v2.0"},
    ip_address="192.168.1.100"
)

session.add(log)
session.commit()
```

---

## Migration Strategy

### Development → Production

1. **Export SQLite data**:
```bash
sqlite3 rulemirror.db .dump > backup.sql
```

2. **Convert to PostgreSQL**:
```bash
# Install pgloader
pgloader rulemirror.db postgresql://user:pass@localhost/rulemirror
```

3. **Or use Alembic for migrations**:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

---

## Best Practices

1. **Use Transactions**: Wrap related operations in transactions
2. **Close Sessions**: Always close sessions after use
3. **Index Optimization**: Add indexes for frequently queried columns
4. **Soft Deletes**: Consider soft deletes for policies (status='Archived')
5. **Audit Everything**: Log all admin actions to `audit_logs`
6. **Backup Regularly**: Implement automated backups
7. **Connection Pooling**: Use connection pooling in production

---

**Status**: Schema Complete ✅ | Models Ready ✅ | Migrations Available ✅
