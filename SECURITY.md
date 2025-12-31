# Security & Authentication Documentation

## Overview

RuleMirror implements production-grade security with JWT authentication, role-based access control, rate limiting, and comprehensive input validation.

---

## Authentication Strategy

### JWT (JSON Web Tokens)

**Features:**
- Stateless authentication
- 24-hour token expiration
- Role-based claims
- Secure password hashing (bcrypt)

**Token Structure:**
```json
{
  "user_id": "uuid",
  "username": "admin@company.com",
  "role": "admin",
  "exp": 1704153600,
  "iat": 1704067200
}
```

---

## Role-Based Access Control (RBAC)

### Roles & Permissions

| Role | Permissions |
|------|-------------|
| **Admin** | Full access: manage policies, chunks, users, view logs |
| **User** | Audit contracts, view own history, export reports |
| **Viewer** | View audits, policies (read-only) |

### Implementation

```python
from backend.auth import require_auth, require_user, require_admin

# Any authenticated user
@app.get("/api/v1/audits")
async def get_audits(user = Depends(require_auth)):
    pass

# User role or higher
@app.post("/api/v1/audit")
async def perform_audit(user = Depends(require_user)):
    pass

# Admin only
@app.delete("/api/v1/admin/policies/{id}")
async def delete_policy(user = Depends(require_admin)):
    pass
```

---

## API Endpoints

### Authentication

#### POST /api/v1/auth/login
Login and receive JWT token.

**Request:**
```json
{
  "username": "admin@company.com",
  "password": "SecurePassword123!"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "user_id": "uuid",
    "username": "admin@company.com",
    "role": "admin"
  }
}
```

#### POST /api/v1/auth/register
Register new user (admin only).

**Request:**
```json
{
  "username": "newuser",
  "email": "user@company.com",
  "password": "SecurePassword123!",
  "role": "user"
}
```

#### POST /api/v1/auth/refresh
Refresh access token.

---

## Security Features

### 1. Rate Limiting

**Configuration:**
```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/audit")
@limiter.limit("10/minute")  # Max 10 audits per minute
async def audit_contract(...):
    pass
```

**Limits:**
- Audit endpoint: 10/minute
- Login endpoint: 5/minute
- Admin endpoints: 20/minute

### 2. Input Validation

**Pydantic Models:**
```python
class AuditRequest(BaseModel):
    contract_text: str
    strictness_level: str
    
    @validator('contract_text')
    def validate_contract_length(cls, v):
        if len(v) > 100000:  # 100KB limit
            raise ValueError('Contract text too large')
        return v
```

**Validation Rules:**
- Contract text: Max 100KB
- Policy name: Max 255 chars
- Tags: Max 20 per policy
- File size: Max 10MB

### 3. File Upload Security

**Allowed File Types:**
- PDF (`.pdf`)
- Text (`.txt`)
- Word (`.docx`)

**Security Checks:**
```python
def validate_file_upload(file: UploadFile):
    # Check extension
    # Check file size (max 10MB)
    # Check MIME type
    # Sanitize filename
    # Scan for malware (production)
```

**Filename Sanitization:**
- Remove path traversal (`../`)
- Remove null bytes
- Limit length to 255 chars

### 4. SQL Injection Prevention

**Always use parameterized queries:**
```python
# ✅ CORRECT
cursor.execute(
    "SELECT * FROM policies WHERE policy_id = ?",
    (policy_id,)
)

# ❌ WRONG
cursor.execute(
    f"SELECT * FROM policies WHERE policy_id = '{policy_id}'"
)
```

### 5. XSS Prevention

**HTML Escaping:**
```python
import html
sanitized = html.escape(user_input)
```

### 6. CORS Configuration

**Development:**
```python
allow_origins = ["http://localhost:3000"]
```

**Production:**
```python
allow_origins = ["https://your-frontend-domain.com"]
allow_credentials = True
allow_methods = ["GET", "POST", "PATCH", "DELETE"]
```

---

## Password Security

### Requirements
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### Hashing
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash password
hashed = pwd_context.hash("password123")

# Verify password
is_valid = pwd_context.verify("password123", hashed)
```

---

## Audit Logging

### Logged Actions
- `user_login` - User authentication
- `policy_created` - New policy uploaded
- `policy_updated` - Policy metadata changed
- `policy_deleted` - Policy removed
- `chunk_edited` - Chunk content modified
- `user_created` - New user added
- `role_changed` - User role updated

### Log Entry
```python
await log_action(
    user_id="user-uuid",
    action="policy_deleted",
    resource_type="policy",
    resource_id="policy-uuid",
    details={"chunks_deleted": 67},
    ip_address="192.168.1.100",
    db_session=db
)
```

---

## Testing

### Run Security Tests
```bash
pytest tests/test_security.py -v
```

### Test Coverage
- ✅ Password hashing
- ✅ JWT token creation/verification
- ✅ Token expiration
- ✅ Role-based access control
- ✅ Input validation
- ✅ File upload security
- ✅ Rate limiting
- ✅ SQL injection prevention
- ✅ XSS prevention

---

## Production Deployment

### Environment Variables
```env
# Security
JWT_SECRET_KEY=your-very-secure-secret-key-change-this
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_HOURS=24

# CORS
ALLOWED_ORIGINS=https://your-frontend.com,https://app.your-domain.com
ENVIRONMENT=production
```

### Security Checklist
- [ ] Change JWT secret key
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly
- [ ] Set up rate limiting
- [ ] Enable audit logging
- [ ] Implement password policies
- [ ] Add virus scanning for uploads
- [ ] Set up intrusion detection
- [ ] Configure firewall rules
- [ ] Enable security headers

### Security Headers
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

# Force HTTPS
app.add_middleware(HTTPSRedirectMiddleware)

# Trusted hosts
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["your-domain.com", "*.your-domain.com"]
)

# Security headers
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response
```

---

## Best Practices

1. **Never commit secrets** - Use environment variables
2. **Rotate keys regularly** - Change JWT secret every 90 days
3. **Monitor failed logins** - Alert on suspicious activity
4. **Use HTTPS only** - No plain HTTP in production
5. **Validate all inputs** - Never trust user data
6. **Log everything** - Maintain audit trail
7. **Principle of least privilege** - Minimal permissions
8. **Regular security audits** - Quarterly reviews
9. **Keep dependencies updated** - Patch vulnerabilities
10. **Backup regularly** - Encrypted backups

---

**Status**: Security Complete ✅ | Tests Passing ✅ | Production-Ready ✅
