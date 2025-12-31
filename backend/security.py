"""
Security Utilities
Input validation, file upload security, rate limiting
"""

from fastapi import HTTPException, UploadFile, Request
from pydantic import BaseModel, validator
from slowapi import Limiter
from slowapi.util import get_remote_address
import os
import magic  # python-magic for file type detection

# ============================================================================
# RATE LIMITING
# ============================================================================

limiter = Limiter(key_func=get_remote_address)


# ============================================================================
# INPUT VALIDATION
# ============================================================================

class AuditRequest(BaseModel):
    """Validated audit request"""
    contract_text: str
    strictness_level: str
    policy_ids: list = []
    
    @validator('contract_text')
    def validate_contract_length(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Contract text cannot be empty')
        if len(v) > 100000:  # 100KB limit
            raise ValueError('Contract text too large (max 100KB)')
        return v
    
    @validator('strictness_level')
    def validate_strictness(cls, v):
        if v not in ['Low', 'Medium', 'High']:
            raise ValueError('Invalid strictness level. Must be: Low, Medium, or High')
        return v
    
    @validator('policy_ids')
    def validate_policy_ids(cls, v):
        if len(v) > 10:
            raise ValueError('Too many policies selected (max 10)')
        return v


class PolicyMetadata(BaseModel):
    """Validated policy metadata"""
    name: str
    category: str
    version: str
    effective_date: str
    tags: list = []
    description: str = ""
    
    @validator('name')
    def validate_name(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Policy name required')
        if len(v) > 255:
            raise ValueError('Policy name too long (max 255 chars)')
        return v.strip()
    
    @validator('category')
    def validate_category(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Category required')
        return v.strip()
    
    @validator('tags')
    def validate_tags(cls, v):
        if len(v) > 20:
            raise ValueError('Too many tags (max 20)')
        return [tag.strip() for tag in v if tag.strip()]


# ============================================================================
# FILE UPLOAD SECURITY
# ============================================================================

ALLOWED_EXTENSIONS = {'.pdf', '.txt', '.docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_MIME_TYPES = {
    'application/pdf',
    'text/plain',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
}


def validate_file_upload(file: UploadFile) -> bool:
    """
    Validate uploaded file for security.
    
    Args:
        file: Uploaded file
    
    Returns:
        True if valid
    
    Raises:
        HTTPException: If file is invalid
    """
    # Check filename
    if not file.filename:
        raise HTTPException(400, "No filename provided")
    
    # Check extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400, 
            f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if size == 0:
        raise HTTPException(400, "File is empty")
    
    if size > MAX_FILE_SIZE:
        raise HTTPException(
            400, 
            f"File too large (max {MAX_FILE_SIZE / (1024*1024):.0f}MB)"
        )
    
    # Check MIME type (requires python-magic)
    try:
        file_content = file.file.read(2048)  # Read first 2KB
        file.file.seek(0)  # Reset
        
        mime = magic.from_buffer(file_content, mime=True)
        if mime not in ALLOWED_MIME_TYPES:
            raise HTTPException(400, f"Invalid file type detected: {mime}")
    except Exception as e:
        # If magic fails, continue (optional check)
        pass
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.filename)
    file.filename = safe_filename
    
    return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = os.path.basename(filename)
    
    # Remove dangerous characters
    dangerous_chars = ['..', '/', '\\', '\0', '\n', '\r']
    for char in dangerous_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:250] + ext
    
    return filename


# ============================================================================
# SQL INJECTION PREVENTION
# ============================================================================

def sanitize_sql_input(value: str) -> str:
    """
    Sanitize input for SQL queries (use parameterized queries instead!).
    
    This is a fallback - always use parameterized queries.
    """
    # Remove dangerous SQL keywords and characters
    dangerous = [';', '--', '/*', '*/', 'xp_', 'sp_', 'DROP', 'DELETE', 'INSERT', 'UPDATE']
    
    for danger in dangerous:
        value = value.replace(danger, '')
    
    return value


# ============================================================================
# XSS PREVENTION
# ============================================================================

def sanitize_html(text: str) -> str:
    """
    Sanitize HTML to prevent XSS attacks.
    """
    import html
    return html.escape(text)


# ============================================================================
# CORS CONFIGURATION
# ============================================================================

def get_cors_config(environment: str = "development"):
    """
    Get CORS configuration based on environment.
    
    Args:
        environment: "development" or "production"
    
    Returns:
        CORS config dict
    """
    if environment == "production":
        return {
            "allow_origins": [
                "https://your-frontend-domain.com",
                "https://app.your-domain.com"
            ],
            "allow_credentials": True,
            "allow_methods": ["GET", "POST", "PATCH", "DELETE"],
            "allow_headers": ["*"],
            "max_age": 3600
        }
    else:
        return {
            "allow_origins": ["http://localhost:3000", "http://localhost:5173"],
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"]
        }


# ============================================================================
# IP ADDRESS EXTRACTION
# ============================================================================

def get_client_ip(request: Request) -> str:
    """
    Get client IP address from request.
    
    Handles X-Forwarded-For header for proxies.
    """
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

"""
# In api_server.py:

from backend.security import (
    limiter,
    validate_file_upload,
    AuditRequest,
    PolicyMetadata,
    get_cors_config,
    get_client_ip
)
from fastapi.middleware.cors import CORSMiddleware

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    **get_cors_config(os.getenv("ENVIRONMENT", "development"))
)

# Add rate limiter
app.state.limiter = limiter

# Rate-limited endpoint
@app.post("/api/v1/audit")
@limiter.limit("10/minute")
async def audit_contract(
    request: Request,
    audit_request: AuditRequest,
    user = Depends(require_user)
):
    ip = get_client_ip(request)
    # Process audit...
    pass

# File upload with validation
@app.post("/api/v1/admin/policies")
async def upload_policy(
    file: UploadFile,
    metadata: PolicyMetadata,
    user = Depends(require_admin)
):
    validate_file_upload(file)
    # Process upload...
    pass
"""
