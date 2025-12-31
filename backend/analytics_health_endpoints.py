"""
Analytics and System Health Endpoints
Add these to api_server.py
"""

from datetime import datetime, timedelta
from collections import defaultdict
import psutil  # pip install psutil
import os

# ============================================================================
# ANALYTICS ENDPOINTS
# ============================================================================

@app.get("/api/v1/analytics/dashboard")
async def get_dashboard_analytics():
    """
    Get comprehensive dashboard statistics.
    """
    try:
        # Calculate overview statistics
        total_audits = len(audit_history)
        policies_active = sum(1 for p in policy_metadata.values() if p["status"] == "Active")
        
        # Calculate average processing time
        processing_times = [
            audit["response"]["summary"]["processing_time_seconds"]
            for audit in audit_history.values()
        ]
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        # Calculate compliance rate
        compliant_audits = sum(
            1 for audit in audit_history.values()
            if audit["response"]["overall_verdict"] == "Compliant"
        )
        compliance_rate = compliant_audits / total_audits if total_audits > 0 else 0
        
        # Recent activity (last 7 days)
        recent_activity = []
        activity_by_date = defaultdict(lambda: {"audits_count": 0, "issues_found": 0})
        
        for audit in audit_history.values():
            audit_date = audit["response"]["timestamp"][:10]  # Extract date
            activity_by_date[audit_date]["audits_count"] += 1
            activity_by_date[audit_date]["issues_found"] += audit["response"]["summary"]["issues_found"]
        
        # Sort by date and take last 7 days
        for date in sorted(activity_by_date.keys(), reverse=True)[:7]:
            recent_activity.append({
                "date": date,
                "audits_count": activity_by_date[date]["audits_count"],
                "issues_found": activity_by_date[date]["issues_found"]
            })
        
        # Top violations
        violation_counts = defaultdict(lambda: {"count": 0, "severity": "Medium"})
        
        for audit in audit_history.values():
            for issue in audit["response"]["flagged_issues"]:
                issue_desc = issue["issue_description"]
                violation_counts[issue_desc]["count"] += 1
                violation_counts[issue_desc]["severity"] = issue["severity"]
        
        # Sort by count and take top 10
        top_violations = [
            {
                "issue_type": issue_type,
                "count": data["count"],
                "severity": data["severity"]
            }
            for issue_type, data in sorted(
                violation_counts.items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )[:10]
        ]
        
        return {
            "overview": {
                "total_audits": total_audits,
                "policies_active": policies_active,
                "average_processing_time": round(avg_processing_time, 2),
                "compliance_rate": round(compliance_rate, 2)
            },
            "recent_activity": recent_activity,
            "top_violations": top_violations
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics retrieval failed: {str(e)}")


@app.get("/api/v1/analytics/policies/{policy_id}/usage")
async def get_policy_usage_analytics(policy_id: str):
    """
    Get usage statistics for a specific policy.
    """
    if policy_id not in policy_metadata:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    metadata = policy_metadata[policy_id]
    stats = policy_usage_stats.get(policy_id, {})
    
    # Calculate usage metrics
    total_usage = stats.get("usage_count", 0)
    last_used = stats.get("last_used")
    
    # Find audits that referenced this policy
    policy_audits = []
    for audit_id, audit_data in audit_history.items():
        # In production, track which policies were used in each audit
        policy_audits.append({
            "audit_id": audit_id,
            "timestamp": audit_data["response"]["timestamp"],
            "verdict": audit_data["response"]["overall_verdict"]
        })
    
    return {
        "policy_id": policy_id,
        "policy_name": metadata["name"],
        "usage_statistics": {
            "total_usage_count": total_usage,
            "last_used": last_used,
            "average_usage_per_day": total_usage / 30,  # Last 30 days
            "created_at": metadata["created_at"]
        },
        "recent_audits": policy_audits[:10],  # Last 10 audits
        "effectiveness": {
            "violations_detected": sum(
                1 for audit in policy_audits
                if audit["verdict"] == "Non-Compliant"
            ),
            "compliant_rate": sum(
                1 for audit in policy_audits
                if audit["verdict"] == "Compliant"
            ) / len(policy_audits) if policy_audits else 0
        }
    }


# ============================================================================
# SYSTEM & HEALTH ENDPOINTS
# ============================================================================

@app.get("/api/v1/health")
async def health_check():
    """
    System health check with component status.
    """
    try:
        # Check vector database
        vector_db_status = "operational"
        try:
            from backend.vector_store import get_db
            db = get_db()
            vector_db_status = "operational"
        except Exception:
            vector_db_status = "degraded"
        
        # Check LLM API
        llm_api_status = "operational"
        try:
            mistral_key = os.getenv("MISTRAL_API_KEY")
            if not mistral_key or mistral_key == "your_mistral_api_key_here":
                llm_api_status = "not_configured"
        except Exception:
            llm_api_status = "degraded"
        
        # Get database statistics
        policies_count = len(policy_metadata)
        
        # Get chunks count from vector DB
        chunks_count = 0
        try:
            db = get_db()
            all_docs = db.get()
            chunks_count = len(all_docs['ids'])
        except Exception:
            chunks_count = 0
        
        # Calculate disk usage
        disk_usage_mb = 0
        try:
            chroma_dir = os.getenv("CHROMA_DB_DIR", "./chroma_db_data")
            if os.path.exists(chroma_dir):
                total_size = 0
                for dirpath, dirnames, filenames in os.walk(chroma_dir):
                    for filename in filenames:
                        filepath = os.path.join(dirpath, filename)
                        total_size += os.path.getsize(filepath)
                disk_usage_mb = total_size / (1024 * 1024)  # Convert to MB
        except Exception:
            disk_usage_mb = 0
        
        # Determine overall status
        overall_status = "healthy"
        if vector_db_status == "degraded" or llm_api_status == "degraded":
            overall_status = "degraded"
        elif llm_api_status == "not_configured":
            overall_status = "not_configured"
        
        return {
            "status": overall_status,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "components": {
                "vector_db": vector_db_status,
                "metadata_db": "operational",  # In-memory for now
                "llm_api": llm_api_status
            },
            "database": {
                "policies_count": policies_count,
                "chunks_count": chunks_count,
                "disk_usage_mb": round(disk_usage_mb, 2)
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "error": str(e)
        }


@app.get("/api/v1/status")
async def detailed_system_status():
    """
    Detailed system status (Admin only).
    
    In production, add authentication/authorization check here.
    """
    try:
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Process metrics
        process = psutil.Process()
        process_memory = process.memory_info().rss / (1024 * 1024)  # MB
        
        # Application metrics
        total_audits = len(audit_history)
        total_policies = len(policy_metadata)
        active_policies = sum(1 for p in policy_metadata.values() if p["status"] == "Active")
        
        # Database metrics
        chunks_count = 0
        try:
            from backend.vector_store import get_db
            db = get_db()
            all_docs = db.get()
            chunks_count = len(all_docs['ids'])
        except Exception:
            chunks_count = 0
        
        # API metrics (would track in production)
        api_metrics = {
            "total_requests": 0,  # Track with middleware
            "average_response_time": 0,
            "error_rate": 0
        }
        
        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_mb": memory.available / (1024 * 1024),
                "disk_percent": disk.percent,
                "disk_free_gb": disk.free / (1024 * 1024 * 1024)
            },
            "process": {
                "memory_mb": round(process_memory, 2),
                "threads": process.num_threads(),
                "uptime_seconds": int((datetime.now() - datetime.fromtimestamp(process.create_time())).total_seconds())
            },
            "application": {
                "total_audits": total_audits,
                "total_policies": total_policies,
                "active_policies": active_policies,
                "chunks_count": chunks_count,
                "audit_history_size_mb": len(str(audit_history)) / (1024 * 1024)
            },
            "api": api_metrics,
            "environment": {
                "mistral_api_configured": bool(os.getenv("MISTRAL_API_KEY")),
                "google_api_configured": bool(os.getenv("GOOGLE_API_KEY")),
                "chroma_db_dir": os.getenv("CHROMA_DB_DIR", "./chroma_db_data")
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")
