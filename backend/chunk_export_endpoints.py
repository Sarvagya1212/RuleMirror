"""
Extended API endpoints for chunk management and export functionality
Add these to api_server.py
"""

from fastapi import Query
from typing import List
import io
from datetime import timedelta

# ============================================================================
# CHUNK MANAGEMENT ENDPOINTS (ADMIN)
# ============================================================================

@app.get("/api/v1/admin/policies/{policy_id}/chunks")
async def list_policy_chunks(
    policy_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search within chunk content")
):
    """
    Admin endpoint: List all chunks for a specific policy.
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    try:
        from backend.vector_store import get_db
        db = get_db()
        
        # Get all chunks (in production, filter by policy_id metadata)
        all_docs = db.get()
        
        # Filter chunks (simplified - in production, use metadata filtering)
        chunks = []
        for idx, (doc_id, content, metadata) in enumerate(zip(
            all_docs['ids'],
            all_docs['documents'],
            all_docs.get('metadatas', [{}] * len(all_docs['ids']))
        )):
            # Apply search filter if provided
            if search and search.lower() not in content.lower():
                continue
            
            chunks.append({
                "chunk_id": doc_id,
                "content": content,
                "page_number": metadata.get("page_number"),
                "metadata": {
                    "token_count": len(content) // 4,  # Rough estimate
                    "created_at": metadata.get("created_at", "2025-01-01T10:00:00Z")
                }
            })
        
        # Paginate
        total_chunks = len(chunks)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_chunks = chunks[start_idx:end_idx]
        
        return {
            "policy_id": policy_id,
            "total_chunks": total_chunks,
            "page": page,
            "limit": limit,
            "chunks": paginated_chunks
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve chunks: {str(e)}")


@app.delete("/api/v1/admin/chunks/{chunk_id}")
async def delete_chunk(chunk_id: str):
    """
    Admin endpoint: Delete a specific chunk from vector database.
    """
    try:
        from backend.vector_store import get_db
        db = get_db()
        
        # Delete chunk by ID
        db.delete(ids=[chunk_id])
        
        return {
            "status": "Success",
            "message": "Chunk deleted",
            "chunk_id": chunk_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")


@app.delete("/api/v1/admin/chunks/bulk")
async def bulk_delete_chunks(request: dict):
    """
    Admin endpoint: Bulk delete multiple chunks.
    
    Request body:
    {
        "chunk_ids": ["uuid1", "uuid2", "uuid3"]
    }
    """
    if "chunk_ids" not in request or not isinstance(request["chunk_ids"], list):
        raise HTTPException(status_code=400, detail="chunk_ids array required")
    
    chunk_ids = request["chunk_ids"]
    
    try:
        from backend.vector_store import get_db
        db = get_db()
        
        # Attempt to delete all chunks
        failed = []
        deleted_count = 0
        
        for chunk_id in chunk_ids:
            try:
                db.delete(ids=[chunk_id])
                deleted_count += 1
            except Exception as e:
                failed.append({"chunk_id": chunk_id, "error": str(e)})
        
        return {
            "status": "Success",
            "deleted_count": deleted_count,
            "failed": failed
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk deletion failed: {str(e)}")


@app.patch("/api/v1/admin/chunks/{chunk_id}")
async def update_chunk(chunk_id: str, update_request: dict):
    """
    Admin endpoint: Edit chunk content (re-embeds automatically).
    
    Request body:
    {
        "content": "Updated chunk text...",
        "metadata": {
            "page_number": 7
        }
    }
    """
    if "content" not in update_request:
        raise HTTPException(status_code=400, detail="content field required")
    
    try:
        from backend.vector_store import get_db
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        import os
        
        db = get_db()
        new_content = update_request["content"]
        new_metadata = update_request.get("metadata", {})
        
        # Delete old chunk
        db.delete(ids=[chunk_id])
        
        # Create new embedding
        embeddings = GoogleGenerativeAIEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "models/text-embedding-004"),
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
        # Add updated chunk with new embedding
        db.add_texts(
            texts=[new_content],
            metadatas=[new_metadata],
            ids=[chunk_id]
        )
        
        return {
            "status": "Success",
            "message": "Chunk updated and re-embedded",
            "chunk_id": chunk_id,
            "new_token_count": len(new_content) // 4
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Update failed: {str(e)}")


# ============================================================================
# EXPORT ENDPOINTS
# ============================================================================

@app.get("/api/v1/export/policy/{policy_id}")
async def export_policy(
    policy_id: str,
    format: str = Query("json", description="Export format: json, pdf, csv"),
    include_chunks: bool = Query(False, description="Include chunk data")
):
    """
    Export policy as JSON/PDF/CSV.
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    metadata = policy_metadata[policy_id]
    
    try:
        if format == "json":
            export_data = {
                "policy": metadata,
                "exported_at": datetime.utcnow().isoformat() + "Z"
            }
            
            if include_chunks:
                from backend.vector_store import get_db
                db = get_db()
                all_docs = db.get()
                export_data["chunks"] = [
                    {"id": doc_id, "content": content}
                    for doc_id, content in zip(all_docs['ids'], all_docs['documents'])
                ]
            
            return export_data
            
        elif format in ["pdf", "csv"]:
            # Generate download URL (placeholder - implement actual file generation)
            export_id = str(uuid.uuid4())
            expires_at = (datetime.utcnow() + timedelta(hours=8)).isoformat() + "Z"
            
            return {
                "export_url": f"/api/v1/downloads/policy_{export_id}.{format}",
                "expires_at": expires_at
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid format. Use: json, pdf, or csv")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.post("/api/v1/export/audit/{audit_id}")
async def export_audit_report(audit_id: str, export_request: dict):
    """
    Export audit report in various formats.
    
    Request body:
    {
        "format": "pdf" | "docx" | "json",
        "options": {
            "include_full_contract": true,
            "include_citations": true,
            "template": "detailed" | "summary"
        }
    }
    """
    if audit_id not in audit_history:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    audit_data = audit_history[audit_id]
    format_type = export_request.get("format", "pdf")
    options = export_request.get("options", {})
    
    try:
        if format_type == "json":
            # Return JSON directly
            export_data = {
                "audit": audit_data["response"],
                "options": options,
                "exported_at": datetime.utcnow().isoformat() + "Z"
            }
            
            if options.get("include_full_contract"):
                export_data["contract_text"] = audit_data["contract_text"]
            
            return export_data
            
        else:
            # Generate download URL for PDF/DOCX
            export_id = str(uuid.uuid4())
            expires_at = (datetime.utcnow() + timedelta(hours=8)).isoformat() + "Z"
            
            return {
                "export_url": f"/api/v1/downloads/audit_report_{export_id}.{format_type}",
                "expires_at": expires_at
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.post("/api/v1/export/compare-policies")
async def export_policy_comparison(comparison_request: dict):
    """
    Export comparison between multiple policies.
    
    Request body:
    {
        "policy_ids": ["uuid1", "uuid2"],
        "comparison_type": "side_by_side" | "diff" | "matrix",
        "format": "pdf" | "xlsx"
    }
    """
    policy_ids = comparison_request.get("policy_ids", [])
    comparison_type = comparison_request.get("comparison_type", "side_by_side")
    format_type = comparison_request.get("format", "pdf")
    
    if len(policy_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 policies required for comparison")
    
    # Validate all policies exist
    for policy_id in policy_ids:
        if policy_id not in policy_metadata:
            raise HTTPException(status_code=404, detail=f"Policy {policy_id} not found")
    
    try:
        # Generate comparison (placeholder - implement actual comparison logic)
        export_id = str(uuid.uuid4())
        expires_at = (datetime.utcnow() + timedelta(hours=8)).isoformat() + "Z"
        
        return {
            "export_url": f"/api/v1/downloads/comparison_{export_id}.{format_type}",
            "expires_at": expires_at,
            "comparison_type": comparison_type,
            "policies_compared": len(policy_ids)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison export failed: {str(e)}")
