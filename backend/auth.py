"""
Authentication & Authorization Module
JWT-based authentication with role-based access control
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta
from typing import Optional
import jwt
import os
from passlib.context import CryptContext

# Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer security scheme
security = HTTPBearer()


# ============================================================================
# PASSWORD UTILITIES
# ============================================================================

def hash_password(password: str) -> str:
    """Hash a password for storing."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a stored password against one provided by user."""
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================================
# TOKEN UTILITIES
# ============================================================================

def create_access_token(user_id: str, username: str, role: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token.
    
    Args:
        user_id: User UUID
        username: Username
        role: User role (admin, user, viewer)
        expires_delta: Optional custom expiration time
    
    Returns:
        JWT token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    
    payload = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Verify JWT token and return payload.
    
    Args:
        credentials: HTTP Bearer credentials
    
    Returns:
        Token payload dict
    
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )


# ============================================================================
# ROLE-BASED ACCESS CONTROL
# ============================================================================

def require_auth(token_data: dict = Depends(verify_token)) -> dict:
    """
    Require any authenticated user.
    
    Returns:
        Token payload
    """
    return token_data


def require_user(token_data: dict = Depends(verify_token)) -> dict:
    """
    Require user role or higher (user, admin).
    
    Returns:
        Token payload
    
    Raises:
        HTTPException: If user doesn't have sufficient permissions
    """
    if token_data["role"] not in ["user", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User access required"
        )
    return token_data


def require_admin(token_data: dict = Depends(verify_token)) -> dict:
    """
    Require admin role.
    
    Returns:
        Token payload
    
    Raises:
        HTTPException: If user is not an admin
    """
    if token_data["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return token_data


# ============================================================================
# USER AUTHENTICATION
# ============================================================================

async def authenticate_user(username: str, password: str, db_session) -> Optional[dict]:
    """
    Authenticate user with username and password.
    
    Args:
        username: Username
        password: Plain text password
        db_session: Database session
    
    Returns:
        User dict if authenticated, None otherwise
    """
    from backend.database_models import User
    
    # Get user from database
    user = db_session.query(User).filter(User.username == username).first()
    
    if not user:
        return None
    
    if not user.is_active:
        return None
    
    if not verify_password(password, user.password_hash):
        return None
    
    return {
        "user_id": user.user_id,
        "username": user.username,
        "email": user.email,
        "role": user.role
    }


# ============================================================================
# AUDIT LOGGING
# ============================================================================

async def log_action(
    user_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    details: dict,
    ip_address: str,
    db_session
):
    """
    Log admin action to audit trail.
    
    Args:
        user_id: User performing action
        action: Action type (e.g., "policy_deleted")
        resource_type: Type of resource (e.g., "policy")
        resource_id: Resource UUID
        details: Additional details dict
        ip_address: User's IP address
        db_session: Database session
    """
    from backend.database_models import AuditLog
    
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address
    )
    
    db_session.add(log)
    db_session.commit()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

"""
# In api_server.py:

from backend.auth import (
    create_access_token, 
    require_auth, 
    require_user, 
    require_admin,
    authenticate_user,
    hash_password
)

# Login endpoint
@app.post("/api/v1/auth/login")
async def login(credentials: LoginRequest, db = Depends(get_db_session)):
    user = await authenticate_user(
        credentials.username,
        credentials.password,
        db
    )
    
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    token = create_access_token(
        user_id=user["user_id"],
        username=user["username"],
        role=user["role"]
    )
    
    return {"access_token": token, "token_type": "bearer"}


# Protected endpoint - any authenticated user
@app.get("/api/v1/audits")
async def get_audits(user = Depends(require_auth)):
    # user contains: user_id, username, role
    pass


# Protected endpoint - user role or higher
@app.post("/api/v1/audit")
async def perform_audit(
    request: AuditRequest,
    user = Depends(require_user)
):
    # Only users and admins can audit
    pass


# Protected endpoint - admin only
@app.delete("/api/v1/admin/policies/{policy_id}")
async def delete_policy(
    policy_id: str,
    user = Depends(require_admin)
):
    # Only admins can delete policies
    pass
"""
