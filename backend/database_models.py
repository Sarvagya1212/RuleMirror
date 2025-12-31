"""
SQLAlchemy Database Models for RuleMirror
Supports both SQLite (development) and PostgreSQL (production)
"""

from sqlalchemy import (
    create_engine, Column, String, Integer, Float, Boolean, 
    Text, DateTime, ForeignKey, JSON, Date, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

Base = declarative_base()


# ============================================================================
# MODELS
# ============================================================================

class Policy(Base):
    """Policy document metadata"""
    __tablename__ = 'policies'
    
    policy_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    category = Column(String(100))
    version = Column(String(50))
    effective_date = Column(Date)
    status = Column(String(20), default='Active')  # Active, Inactive, Archived
    description = Column(Text)
    tags = Column(JSON)
    file_path = Column(String(512))
    file_size_bytes = Column(Integer)
    pages_count = Column(Integer)
    chunks_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(36))  # User ID
    last_used_at = Column(DateTime)
    usage_count = Column(Integer, default=0)
    
    # Relationships
    chunks = relationship("Chunk", back_populates="policy", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_policies_status', 'status'),
        Index('idx_policies_category', 'category'),
        Index('idx_policies_created_at', 'created_at'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'policy_id': self.policy_id,
            'name': self.name,
            'filename': self.filename,
            'category': self.category,
            'version': self.version,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'status': self.status,
            'description': self.description,
            'tags': self.tags,
            'file_path': self.file_path,
            'file_size_bytes': self.file_size_bytes,
            'pages_count': self.pages_count,
            'chunks_count': self.chunks_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_by': self.created_by,
            'last_used_at': self.last_used_at.isoformat() if self.last_used_at else None,
            'usage_count': self.usage_count
        }


class Chunk(Base):
    """Document chunks stored in vector database"""
    __tablename__ = 'chunks'
    
    chunk_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    policy_id = Column(String(36), ForeignKey('policies.policy_id', ondelete='CASCADE'), nullable=False)
    content = Column(Text, nullable=False)
    page_number = Column(Integer)
    chunk_index = Column(Integer)
    token_count = Column(Integer)
    chroma_id = Column(String(255), unique=True)  # Reference to ChromaDB
    chunk_metadata = Column(JSON)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    policy = relationship("Policy", back_populates="chunks")
    
    # Indexes
    __table_args__ = (
        Index('idx_chunks_policy_id', 'policy_id'),
        Index('idx_chunks_page_number', 'page_number'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'chunk_id': self.chunk_id,
            'policy_id': self.policy_id,
            'content': self.content,
            'page_number': self.page_number,
            'chunk_index': self.chunk_index,
            'token_count': self.token_count,
            'chroma_id': self.chroma_id,
            'metadata': self.chunk_metadata,  # Return as 'metadata' for API compatibility
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Audit(Base):
    """Audit records"""
    __tablename__ = 'audits'
    
    audit_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    contract_name = Column(String(255))
    contract_text = Column(Text)
    strictness_level = Column(String(20))
    overall_verdict = Column(String(50))
    issues_count = Column(Integer)
    high_severity_count = Column(Integer)
    medium_severity_count = Column(Integer)
    low_severity_count = Column(Integer)
    processing_time_seconds = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(36))
    policy_ids = Column(JSON)  # Array of policy UUIDs used
    
    # Relationships
    issues = relationship("AuditIssue", back_populates="audit", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_audits_verdict', 'overall_verdict'),
        Index('idx_audits_created_at', 'created_at'),
        Index('idx_audits_created_by', 'created_by'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'audit_id': self.audit_id,
            'contract_name': self.contract_name,
            'strictness_level': self.strictness_level,
            'overall_verdict': self.overall_verdict,
            'issues_count': self.issues_count,
            'high_severity_count': self.high_severity_count,
            'medium_severity_count': self.medium_severity_count,
            'low_severity_count': self.low_severity_count,
            'processing_time_seconds': self.processing_time_seconds,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_by': self.created_by,
            'policy_ids': self.policy_ids
        }


class AuditIssue(Base):
    """Individual issues found in audits"""
    __tablename__ = 'audit_issues'
    
    issue_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    audit_id = Column(String(36), ForeignKey('audits.audit_id', ondelete='CASCADE'), nullable=False)
    clause_id = Column(String(100))
    severity = Column(String(20))
    issue_description = Column(Text)
    citation_text = Column(Text)
    citation_source = Column(String(255))
    policy_id = Column(String(36))
    chunk_id = Column(String(36))
    confidence_score = Column(Float)
    
    # Relationships
    audit = relationship("Audit", back_populates="issues")
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_issues_audit_id', 'audit_id'),
        Index('idx_audit_issues_severity', 'severity'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'issue_id': self.issue_id,
            'audit_id': self.audit_id,
            'clause_id': self.clause_id,
            'severity': self.severity,
            'issue_description': self.issue_description,
            'citation_text': self.citation_text,
            'citation_source': self.citation_source,
            'policy_id': self.policy_id,
            'chunk_id': self.chunk_id,
            'confidence_score': self.confidence_score
        }


class User(Base):
    """User accounts (for authentication)"""
    __tablename__ = 'users'
    
    user_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255))
    role = Column(String(20), default='user')  # admin, user, viewer
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        """Convert to dictionary (exclude password)"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active
        }


class AuditLog(Base):
    """Audit trail for admin actions"""
    __tablename__ = 'audit_logs'
    
    log_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36))
    action = Column(String(100))  # e.g., "policy_deleted", "chunk_edited"
    resource_type = Column(String(50))  # "policy", "chunk", "audit"
    resource_id = Column(String(36))
    details = Column(JSON)
    ip_address = Column(String(45))
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_logs_user_id', 'user_id'),
        Index('idx_audit_logs_timestamp', 'timestamp'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'log_id': self.log_id,
            'user_id': self.user_id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


# ============================================================================
# DATABASE UTILITIES
# ============================================================================

class Database:
    """Database connection and session management"""
    
    def __init__(self, database_url: str = None):
        """
        Initialize database connection.
        
        Args:
            database_url: SQLAlchemy database URL
                - SQLite: "sqlite:///./rulemirror.db"
                - PostgreSQL: "postgresql://user:pass@localhost/rulemirror"
        """
        if database_url is None:
            database_url = "sqlite:///./rulemirror.db"
        
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all tables"""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def init_database(database_url: str = None):
    """Initialize database and create tables"""
    db = Database(database_url)
    db.create_tables()
    print("✅ Database initialized successfully")
    return db


def get_db_session(database_url: str = None):
    """Get database session (for dependency injection)"""
    db = Database(database_url)
    session = db.get_session()
    try:
        yield session
    finally:
        session.close()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Initialize database
    db = init_database("sqlite:///./rulemirror.db")
    
    # Create session
    session = db.get_session()
    
    # Example: Create a policy
    policy = Policy(
        name="Test Policy",
        filename="test_policy.pdf",
        category="Procurement",
        version="1.0",
        status="Active",
        chunks_count=10
    )
    session.add(policy)
    session.commit()
    
    print(f"Created policy: {policy.policy_id}")
    
    # Example: Query policies
    policies = session.query(Policy).filter_by(status="Active").all()
    print(f"Found {len(policies)} active policies")
    
    session.close()
