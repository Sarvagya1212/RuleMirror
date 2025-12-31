"""
Security Tests
Test authentication, authorization, and security features
"""

import pytest
from fastapi.testclient import TestClient
from backend.auth import create_access_token, hash_password, verify_password
from backend.security import validate_file_upload, sanitize_filename
import jwt
import io

# ============================================================================
# AUTHENTICATION TESTS
# ============================================================================

def test_password_hashing():
    """Test password hashing and verification"""
    password = "SecurePassword123!"
    
    # Hash password
    hashed = hash_password(password)
    
    # Verify correct password
    assert verify_password(password, hashed) == True
    
    # Verify incorrect password
    assert verify_password("WrongPassword", hashed) == False


def test_create_access_token():
    """Test JWT token creation"""
    token = create_access_token(
        user_id="user-123",
        username="testuser",
        role="admin"
    )
    
    assert token is not None
    assert isinstance(token, str)
    
    # Decode and verify
    from backend.auth import SECRET_KEY, ALGORITHM
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    
    assert payload["user_id"] == "user-123"
    assert payload["username"] == "testuser"
    assert payload["role"] == "admin"
    assert "exp" in payload
    assert "iat" in payload


def test_token_expiration():
    """Test expired token handling"""
    from datetime import timedelta
    from backend.auth import create_access_token, verify_token, SECRET_KEY, ALGORITHM
    from fastapi.security import HTTPAuthorizationCredentials
    
    # Create expired token
    token = create_access_token(
        user_id="user-123",
        username="testuser",
        role="user",
        expires_delta=timedelta(seconds=-1)  # Already expired
    )
    
    # Try to verify expired token
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    
    with pytest.raises(Exception) as exc_info:
        verify_token(credentials)
    
    assert "expired" in str(exc_info.value).lower()


# ============================================================================
# AUTHORIZATION TESTS
# ============================================================================

def test_require_admin():
    """Test admin-only access"""
    from backend.auth import require_admin
    
    # Admin token
    admin_payload = {"user_id": "1", "username": "admin", "role": "admin"}
    
    # Should succeed
    result = require_admin(admin_payload)
    assert result == admin_payload
    
    # User token (not admin)
    user_payload = {"user_id": "2", "username": "user", "role": "user"}
    
    # Should fail
    with pytest.raises(Exception) as exc_info:
        require_admin(user_payload)
    
    assert exc_info.value.status_code == 403


def test_require_user():
    """Test user-level access"""
    from backend.auth import require_user
    
    # User token
    user_payload = {"user_id": "1", "username": "user", "role": "user"}
    result = require_user(user_payload)
    assert result == user_payload
    
    # Admin token (should also work)
    admin_payload = {"user_id": "2", "username": "admin", "role": "admin"}
    result = require_user(admin_payload)
    assert result == admin_payload
    
    # Viewer token (should fail)
    viewer_payload = {"user_id": "3", "username": "viewer", "role": "viewer"}
    with pytest.raises(Exception) as exc_info:
        require_user(viewer_payload)
    
    assert exc_info.value.status_code == 403


# ============================================================================
# INPUT VALIDATION TESTS
# ============================================================================

def test_audit_request_validation():
    """Test audit request validation"""
    from backend.security import AuditRequest
    from pydantic import ValidationError
    
    # Valid request
    valid_request = AuditRequest(
        contract_text="This is a valid contract",
        strictness_level="Medium",
        policy_ids=["policy-1", "policy-2"]
    )
    assert valid_request.contract_text == "This is a valid contract"
    
    # Empty contract text
    with pytest.raises(ValidationError):
        AuditRequest(
            contract_text="",
            strictness_level="Medium"
        )
    
    # Invalid strictness level
    with pytest.raises(ValidationError):
        AuditRequest(
            contract_text="Valid text",
            strictness_level="Invalid"
        )
    
    # Too many policies
    with pytest.raises(ValidationError):
        AuditRequest(
            contract_text="Valid text",
            strictness_level="Medium",
            policy_ids=[f"policy-{i}" for i in range(15)]  # More than 10
        )


def test_policy_metadata_validation():
    """Test policy metadata validation"""
    from backend.security import PolicyMetadata
    from pydantic import ValidationError
    
    # Valid metadata
    valid_metadata = PolicyMetadata(
        name="Test Policy",
        category="Procurement",
        version="1.0",
        effective_date="2025-01-01",
        tags=["test", "procurement"]
    )
    assert valid_metadata.name == "Test Policy"
    
    # Empty name
    with pytest.raises(ValidationError):
        PolicyMetadata(
            name="",
            category="Procurement",
            version="1.0",
            effective_date="2025-01-01"
        )
    
    # Too many tags
    with pytest.raises(ValidationError):
        PolicyMetadata(
            name="Test",
            category="Procurement",
            version="1.0",
            effective_date="2025-01-01",
            tags=[f"tag{i}" for i in range(25)]  # More than 20
        )


# ============================================================================
# FILE UPLOAD SECURITY TESTS
# ============================================================================

def test_filename_sanitization():
    """Test filename sanitization"""
    # Path traversal attempt
    assert sanitize_filename("../../etc/passwd") == "______etc_passwd"
    
    # Null byte
    assert sanitize_filename("file\0.pdf") == "file_.pdf"
    
    # Normal filename
    assert sanitize_filename("policy_document.pdf") == "policy_document.pdf"
    
    # Long filename
    long_name = "a" * 300 + ".pdf"
    result = sanitize_filename(long_name)
    assert len(result) <= 255


def test_file_upload_validation():
    """Test file upload validation"""
    from fastapi import UploadFile
    
    # Valid PDF file
    pdf_content = b"%PDF-1.4\n%\xE2\xE3\xCF\xD3\n"  # PDF header
    pdf_file = UploadFile(
        filename="test.pdf",
        file=io.BytesIO(pdf_content)
    )
    
    # Should pass validation
    assert validate_file_upload(pdf_file) == True
    
    # Invalid extension
    exe_file = UploadFile(
        filename="malware.exe",
        file=io.BytesIO(b"MZ\x90\x00")
    )
    
    with pytest.raises(Exception) as exc_info:
        validate_file_upload(exe_file)
    
    assert exc_info.value.status_code == 400
    
    # Empty file
    empty_file = UploadFile(
        filename="empty.pdf",
        file=io.BytesIO(b"")
    )
    
    with pytest.raises(Exception) as exc_info:
        validate_file_upload(empty_file)
    
    assert "empty" in str(exc_info.value.detail).lower()


# ============================================================================
# RATE LIMITING TESTS
# ============================================================================

def test_rate_limiting(client: TestClient):
    """Test API rate limiting"""
    # Create token
    token = create_access_token("user-1", "testuser", "user")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Make multiple requests
    for i in range(15):
        response = client.post(
            "/api/v1/audit",
            json={
                "contract_text": "Test contract",
                "strictness_level": "Medium"
            },
            headers=headers
        )
        
        if i < 10:
            # First 10 should succeed
            assert response.status_code in [200, 401]  # 401 if auth not set up
        else:
            # After 10, should be rate limited
            assert response.status_code == 429


# ============================================================================
# SQL INJECTION TESTS
# ============================================================================

def test_sql_injection_prevention():
    """Test SQL injection prevention"""
    from backend.security import sanitize_sql_input
    
    # SQL injection attempts
    malicious_inputs = [
        "'; DROP TABLE policies; --",
        "1' OR '1'='1",
        "admin'--",
        "1; DELETE FROM users"
    ]
    
    for malicious in malicious_inputs:
        sanitized = sanitize_sql_input(malicious)
        
        # Should not contain dangerous keywords
        assert "DROP" not in sanitized
        assert "DELETE" not in sanitized
        assert "--" not in sanitized


# ============================================================================
# XSS PREVENTION TESTS
# ============================================================================

def test_xss_prevention():
    """Test XSS prevention"""
    from backend.security import sanitize_html
    
    # XSS attempts
    xss_inputs = [
        "<script>alert('XSS')</script>",
        "<img src=x onerror=alert('XSS')>",
        "<iframe src='javascript:alert(1)'></iframe>"
    ]
    
    for xss in xss_inputs:
        sanitized = sanitize_html(xss)
        
        # Should escape HTML
        assert "<script>" not in sanitized
        assert "&lt;script&gt;" in sanitized or "&lt;" in sanitized


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
