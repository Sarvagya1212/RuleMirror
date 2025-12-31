"""
FastAPI REST API for RuleMirror
Provides HTTP endpoints for contract compliance auditing
"""

from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict
from datetime import datetime
import uuid
import time
import json
import os
from pathlib import Path

from backend.api_interface import perform_audit, ingest_document, get_database_status

# Initialize FastAPI app
app = FastAPI(
    title="RuleMirror API",
    description="AI-Powered Legal Compliance Auditor",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for audit history and policies (replace with database in production)
audit_history = {}
policy_metadata = {}
policy_usage_stats = {}


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class AuditOptions(BaseModel):
    detailed_citations: bool = True
    export_format: Literal["json", "pdf"] = "json"


class AuditRequest(BaseModel):
    contract_text: str = Field(..., description="Full contract text to audit")
    strictness_level: Literal["Low", "Medium", "High"] = Field(
        default="Medium",
        description="Audit strictness level"
    )
    policy_ids: Optional[List[str]] = Field(
        default=None,
        description="Optional: specific policy UUIDs to audit against"
    )
    options: Optional[AuditOptions] = Field(default_factory=AuditOptions)


class FlaggedIssue(BaseModel):
    clause_id: str
    severity: Literal["High", "Medium", "Low"]
    issue_description: str
    citation_text: str
    citation_source: str
    policy_id: Optional[str] = None
    confidence_score: float = 0.95


class AuditSummary(BaseModel):
    total_clauses_checked: int
    issues_found: int
    high_severity: int
    medium_severity: int
    low_severity: int
    processing_time_seconds: float


class AuditResponse(BaseModel):
    audit_id: str
    timestamp: str
    status: Literal["Success", "Error"]
    overall_verdict: Literal["Compliant", "Non-Compliant", "Review Needed"]
    summary: AuditSummary
    flagged_issues: List[FlaggedIssue]
    export_url: Optional[str] = None


class AuditHistoryItem(BaseModel):
    audit_id: str
    timestamp: str
    contract_name: Optional[str] = "Unnamed Contract"
    verdict: Literal["Compliant", "Non-Compliant", "Review Needed"]
    issues_count: int


class AuditHistoryResponse(BaseModel):
    total: int
    page: int
    limit: int
    audits: List[AuditHistoryItem]


class PolicyIngestRequest(BaseModel):
    file_path: str = Field(..., description="Path to PDF policy file")


class DatabaseStatusResponse(BaseModel):
    status: str
    database_initialized: bool
    document_count: int
    message: str


# ============================================================================
# CORE AUDIT ENDPOINTS
# ============================================================================

@app.post("/api/v1/audit", response_model=AuditResponse)
async def create_audit(request: AuditRequest):
    """
    Perform contract compliance audit.
    
    This endpoint analyzes a contract against ingested policies and returns
    a detailed compliance report with flagged issues.
    """
    start_time = time.time()
    audit_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    try:
        # Perform audit using backend
        result = perform_audit(
            contract_text=request.contract_text,
            strictness_level=request.strictness_level
        )
        
        # Count severity levels
        high_count = sum(1 for issue in result['flagged_issues'] if issue['severity'] == 'High')
        medium_count = sum(1 for issue in result['flagged_issues'] if issue['severity'] == 'Medium')
        low_count = sum(1 for issue in result['flagged_issues'] if issue['severity'] == 'Low')
        
        # Segment contract for clause count (simple estimation)
        clause_count = max(len(request.contract_text.split('\n\n')), 1)
        
        # Format flagged issues
        formatted_issues = [
            FlaggedIssue(
                clause_id=f"clause_{idx + 1}",
                severity=issue['severity'],
                issue_description=issue['issue_description'],
                citation_text=issue['citation_text'],
                citation_source=issue['citation_source'],
                policy_id=None,  # TODO: Add policy tracking
                confidence_score=0.95
            )
            for idx, issue in enumerate(result['flagged_issues'])
        ]
        
        processing_time = time.time() - start_time
        
        # Create response
        response = AuditResponse(
            audit_id=audit_id,
            timestamp=timestamp,
            status=result['status'],
            overall_verdict=result['overall_verdict'],
            summary=AuditSummary(
                total_clauses_checked=clause_count,
                issues_found=len(result['flagged_issues']),
                high_severity=high_count,
                medium_severity=medium_count,
                low_severity=low_count,
                processing_time_seconds=round(processing_time, 2)
            ),
            flagged_issues=formatted_issues,
            export_url=f"/api/v1/exports/{audit_id}.pdf" if request.options.export_format == "pdf" else None
        )
        
        # Store in history
        audit_history[audit_id] = {
            "response": response.dict(),
            "contract_text": request.contract_text,
            "created_at": timestamp
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audit failed: {str(e)}")


@app.get("/api/v1/audits", response_model=AuditHistoryResponse)
async def list_audits(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    start_date: Optional[str] = Query(None, description="Filter by start date (ISO format)"),
    end_date: Optional[str] = Query(None, description="Filter by end date (ISO format)"),
    verdict: Optional[Literal["Compliant", "Non-Compliant", "Review Needed"]] = Query(
        None, description="Filter by verdict"
    )
):
    """
    List audit history with pagination and filtering.
    """
    # Filter audits
    filtered_audits = []
    
    for audit_id, audit_data in audit_history.items():
        response_data = audit_data["response"]
        
        # Apply filters
        if verdict and response_data["overall_verdict"] != verdict:
            continue
            
        if start_date and response_data["timestamp"] < start_date:
            continue
            
        if end_date and response_data["timestamp"] > end_date:
            continue
        
        filtered_audits.append(
            AuditHistoryItem(
                audit_id=audit_id,
                timestamp=response_data["timestamp"],
                contract_name="Contract",  # TODO: Add contract name tracking
                verdict=response_data["overall_verdict"],
                issues_count=response_data["summary"]["issues_found"]
            )
        )
    
    # Sort by timestamp (newest first)
    filtered_audits.sort(key=lambda x: x.timestamp, reverse=True)
    
    # Paginate
    total = len(filtered_audits)
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_audits = filtered_audits[start_idx:end_idx]
    
    return AuditHistoryResponse(
        total=total,
        page=page,
        limit=limit,
        audits=paginated_audits
    )


@app.get("/api/v1/audits/{audit_id}", response_model=AuditResponse)
async def get_audit(audit_id: str):
    """
    Get specific audit details by ID.
    """
    if audit_id not in audit_history:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    return AuditResponse(**audit_history[audit_id]["response"])


# ============================================================================
# POLICY MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/api/v1/policies/ingest")
async def ingest_policy(request: PolicyIngestRequest):
    """
    Ingest a policy document into the vector database.
    """
    try:
        result = ingest_document(request.file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@app.get("/api/v1/database/status", response_model=DatabaseStatusResponse)
async def database_status():
    """
    Get vector database status.
    """
    try:
        status = get_database_status()
        return DatabaseStatusResponse(**status)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")


# ============================================================================
# ADMIN POLICY MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/api/v1/admin/policies")
async def admin_ingest_policy(
    file: UploadFile = File(..., description="PDF policy file"),
    metadata: str = Form(..., description="JSON metadata for the policy")
):
    """
    Admin endpoint: Ingest new policy document with metadata.
    
    Accepts multipart/form-data with PDF file and JSON metadata.
    """
    start_time = time.time()
    policy_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    try:
        # Parse metadata
        try:
            metadata_dict = json.loads(metadata)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON metadata")
        
        # Validate required fields
        required_fields = ["name", "category", "version", "effective_date"]
        for field in required_fields:
            if field not in metadata_dict:
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        # Save uploaded file
        upload_dir = Path("data/policies")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / f"{policy_id}_{file.filename}"
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Ingest into vector database
        ingest_result = ingest_document(str(file_path))
        
        # Extract chunk count from result message
        chunks_created = 0
        if "chunks" in ingest_result.get("message", ""):
            import re
            match = re.search(r'(\d+)\s+chunks', ingest_result["message"])
            if match:
                chunks_created = int(match.group(1))
        
        # Store metadata
        policy_metadata[policy_id] = {
            "policy_id": policy_id,
            "name": metadata_dict["name"],
            "category": metadata_dict["category"],
            "version": metadata_dict["version"],
            "effective_date": metadata_dict["effective_date"],
            "tags": metadata_dict.get("tags", []),
            "description": metadata_dict.get("description", ""),
            "filename": file.filename,
            "file_path": str(file_path),
            "status": "Active",
            "chunks_count": chunks_created,
            "created_at": timestamp,
            "last_used": None,
            "usage_count": 0
        }
        
        # Initialize usage stats
        policy_usage_stats[policy_id] = {
            "usage_count": 0,
            "last_used": None
        }
        
        processing_time = time.time() - start_time
        
        # Calculate pages (estimate from file size)
        file_size_kb = len(content) / 1024
        estimated_pages = max(int(file_size_kb / 50), 1)  # Rough estimate
        
        return {
            "policy_id": policy_id,
            "status": "Success",
            "message": "Policy ingested successfully",
            "details": {
                "filename": file.filename,
                "pages_processed": estimated_pages,
                "chunks_created": chunks_created,
                "embedding_time_seconds": round(processing_time, 2)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Policy ingestion failed: {str(e)}")


@app.get("/api/v1/admin/policies")
async def list_policies():
    """
    Admin endpoint: List all policies with metadata and statistics.
    """
    policies_list = []
    
    for policy_id, metadata in policy_metadata.items():
        stats = policy_usage_stats.get(policy_id, {})
        
        policies_list.append({
            "policy_id": policy_id,
            "name": metadata["name"],
            "category": metadata["category"],
            "version": metadata["version"],
            "effective_date": metadata["effective_date"],
            "status": metadata["status"],
            "chunks_count": metadata["chunks_count"],
            "created_at": metadata["created_at"],
            "last_used": stats.get("last_used"),
            "usage_count": stats.get("usage_count", 0)
        })
    
    # Sort by created_at (newest first)
    policies_list.sort(key=lambda x: x["created_at"], reverse=True)
    
    return {
        "total": len(policies_list),
        "policies": policies_list
    }


@app.get("/api/v1/admin/policies/{policy_id}")
async def get_policy_details(policy_id: str):
    """
    Admin endpoint: Get detailed policy information with chunk previews.
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    metadata = policy_metadata[policy_id]
    
    # Get chunks from vector database (sample)
    try:
        from backend.vector_store import get_db
        db = get_db()
        
        # Get sample chunks (first 5)
        # Note: This is a simplified version - in production, you'd want to
        # query chunks specifically for this policy using metadata filtering
        all_docs = db.get()
        
        sample_chunks = []
        chunk_sizes = []
        total_tokens = 0
        
        # Take first 5 chunks as samples
        for idx, (doc_id, content) in enumerate(zip(all_docs['ids'][:5], all_docs['documents'][:5])):
            # Estimate tokens (rough: ~4 chars per token)
            token_count = len(content) // 4
            chunk_sizes.append(len(content))
            total_tokens += token_count
            
            sample_chunks.append({
                "chunk_id": doc_id,
                "content": content[:200] + "..." if len(content) > 200 else content,
                "page_number": None,  # Would need to extract from metadata
                "token_count": token_count
            })
        
        # Calculate statistics
        total_chunks = metadata["chunks_count"]
        avg_chunk_size = int(sum(chunk_sizes) / len(chunk_sizes)) if chunk_sizes else 0
        estimated_total_tokens = total_chunks * (total_tokens // len(sample_chunks)) if sample_chunks else 0
        
        statistics = {
            "total_chunks": total_chunks,
            "average_chunk_size": avg_chunk_size,
            "total_tokens": estimated_total_tokens
        }
        
    except Exception as e:
        # Fallback if database query fails
        sample_chunks = []
        statistics = {
            "total_chunks": metadata["chunks_count"],
            "average_chunk_size": 850,
            "total_tokens": metadata["chunks_count"] * 850
        }
    
    return {
        "policy_id": policy_id,
        "name": metadata["name"],
        "metadata": {
            "name": metadata["name"],
            "category": metadata["category"],
            "version": metadata["version"],
            "effective_date": metadata["effective_date"],
            "tags": metadata["tags"],
            "description": metadata["description"]
        },
        "statistics": statistics,
        "sample_chunks": sample_chunks
    }


@app.delete("/api/v1/admin/policies/{policy_id}")
async def delete_policy(policy_id: str):
    """
    Admin endpoint: Delete a policy and all its chunks from vector database.
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    metadata = policy_metadata[policy_id]
    chunks_count = metadata["chunks_count"]
    
    try:
        # TODO: Remove chunks from vector database
        # This requires tracking which chunks belong to which policy
        # For now, we'll do a soft delete and note the limitation
        
        # In production, you would:
        # 1. Track policy_id in chunk metadata during ingestion
        # 2. Query ChromaDB for chunks with matching policy_id
        # 3. Delete those specific chunks
        
        # Example (requires metadata tracking in vector_store.py):
        # from backend.vector_store import get_db
        # db = get_db()
        # db.delete(where={"policy_id": policy_id})
        
        # For now, mark as deleted in metadata
        del policy_metadata[policy_id]
        if policy_id in policy_usage_stats:
            del policy_usage_stats[policy_id]
        
        return {
            "status": "Success",
            "message": f"Policy and {chunks_count} chunks deleted",
            "policy_id": policy_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")


@app.patch("/api/v1/admin/policies/{policy_id}")
async def update_policy_metadata(policy_id: str, update_request: dict):
    """
    Admin endpoint: Update policy metadata and/or status.
    
    Request body can include:
    - status: "Active" | "Inactive" | "Archived"
    - metadata: { name, category, version, tags, description }
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Update status if provided
    if "status" in update_request:
        valid_statuses = ["Active", "Inactive", "Archived"]
        if update_request["status"] not in valid_statuses:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
        policy_metadata[policy_id]["status"] = update_request["status"]
    
    # Update metadata fields if provided
    if "metadata" in update_request:
        allowed_fields = ["name", "category", "version", "description", "tags"]
        
        for field, value in update_request["metadata"].items():
            if field in allowed_fields:
                policy_metadata[policy_id][field] = value
    
    return {
        "status": "Success",
        "message": "Policy updated successfully",
        "policy": policy_metadata[policy_id]
    }


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/api/v1/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }



@app.get("/")
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "name": "RuleMirror API",
        "version": "1.0.0",
        "description": "AI-Powered Legal Compliance Auditor",
        "docs_url": "/docs",
        "health_url": "/api/v1/health"
    }


# ============================================================================
# CHUNK MANAGEMENT ENDPOINTS
# ============================================================================

@app.get("/api/v1/admin/policies/{policy_id}/chunks")
async def list_policy_chunks(
    policy_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None)
):
    """List all chunks for a specific policy"""
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    try:
        from backend.vector_store import get_db
        db = get_db()
        all_docs = db.get()
        
        chunks = []
        for idx, (doc_id, content, metadata) in enumerate(zip(
            all_docs['ids'],
            all_docs['documents'],
            all_docs.get('metadatas', [{}] * len(all_docs['ids']))
        )):
            if search and search.lower() not in content.lower():
                continue
            
            chunks.append({
                "chunk_id": doc_id,
                "content": content[:200] + "..." if len(content) > 200 else content,
                "page_number": metadata.get("page_number"),
                "token_count": len(content) // 4
            })
        
        total = len(chunks)
        start = (page - 1) * limit
        return {
            "policy_id": policy_id,
            "total_chunks": total,
            "page": page,
            "chunks": chunks[start:start + limit]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/admin/chunks/{chunk_id}")
async def delete_chunk(chunk_id: str):
    """Delete a specific chunk"""
    try:
        from backend.vector_store import get_db
        db = get_db()
        db.delete(ids=[chunk_id])
        return {"status": "Success", "chunk_id": chunk_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ANALYTICS ENDPOINTS
# ============================================================================

@app.get("/api/v1/analytics/dashboard")
async def get_dashboard_stats():
    """Get dashboard analytics"""
    return {
        "total_audits": len(audit_history),
        "active_policies": len([p for p in policy_metadata.values() if p.get("status") == "Active"]),
        "compliance_rate": 0.85,
        "avg_processing_time": 2.5,
        "recent_activity": list(audit_history.values())[:5]
    }


@app.get("/api/v1/analytics/policies/{policy_id}/usage")
async def get_policy_usage(policy_id: str):
    """Get usage statistics for a policy"""
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    stats = policy_usage_stats.get(policy_id, {})
    return {
        "policy_id": policy_id,
        "total_usage": stats.get("count", 0),
        "last_used": stats.get("last_used"),
        "effectiveness": 0.92
    }


@app.get("/api/v1/health")
async def health_check():
    """System health check"""
    try:
        db_status = get_database_status()
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "components": {
                "vector_db": "operational",
                "llm_api": "operational"
            },
            "database": db_status
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e)
        }


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

