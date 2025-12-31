"""
Database Migration Script
Creates all tables and indexes for RuleMirror
"""

-- ============================================================================
-- POLICIES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS policies (
    policy_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    version VARCHAR(50),
    effective_date DATE,
    status VARCHAR(20) DEFAULT 'Active',
    description TEXT,
    tags JSON,
    file_path VARCHAR(512),
    file_size_bytes INTEGER,
    pages_count INTEGER,
    chunks_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(36),
    last_used_at TIMESTAMP,
    usage_count INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_policies_status ON policies(status);
CREATE INDEX IF NOT EXISTS idx_policies_category ON policies(category);
CREATE INDEX IF NOT EXISTS idx_policies_created_at ON policies(created_at);

-- ============================================================================
-- CHUNKS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS chunks (
    chunk_id VARCHAR(36) PRIMARY KEY,
    policy_id VARCHAR(36) NOT NULL,
    content TEXT NOT NULL,
    page_number INTEGER,
    chunk_index INTEGER,
    token_count INTEGER,
    chroma_id VARCHAR(255) UNIQUE,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_chunks_policy_id ON chunks(policy_id);
CREATE INDEX IF NOT EXISTS idx_chunks_page_number ON chunks(page_number);

-- ============================================================================
-- AUDITS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS audits (
    audit_id VARCHAR(36) PRIMARY KEY,
    contract_name VARCHAR(255),
    contract_text TEXT,
    strictness_level VARCHAR(20),
    overall_verdict VARCHAR(50),
    issues_count INTEGER,
    high_severity_count INTEGER,
    medium_severity_count INTEGER,
    low_severity_count INTEGER,
    processing_time_seconds REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(36),
    policy_ids JSON
);

CREATE INDEX IF NOT EXISTS idx_audits_verdict ON audits(overall_verdict);
CREATE INDEX IF NOT EXISTS idx_audits_created_at ON audits(created_at);
CREATE INDEX IF NOT EXISTS idx_audits_created_by ON audits(created_by);

-- ============================================================================
-- AUDIT_ISSUES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_issues (
    issue_id VARCHAR(36) PRIMARY KEY,
    audit_id VARCHAR(36) NOT NULL,
    clause_id VARCHAR(100),
    severity VARCHAR(20),
    issue_description TEXT,
    citation_text TEXT,
    citation_source VARCHAR(255),
    policy_id VARCHAR(36),
    chunk_id VARCHAR(36),
    confidence_score REAL,
    FOREIGN KEY (audit_id) REFERENCES audits(audit_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_audit_issues_audit_id ON audit_issues(audit_id);
CREATE INDEX IF NOT EXISTS idx_audit_issues_severity ON audit_issues(severity);

-- ============================================================================
-- USERS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(36) PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(20) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- ============================================================================
-- AUDIT_LOGS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),
    action VARCHAR(100),
    resource_type VARCHAR(50),
    resource_id VARCHAR(36),
    details JSON,
    ip_address VARCHAR(45),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
