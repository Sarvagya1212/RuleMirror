# Analytics & System Health API Documentation

## Table of Contents
1. [Analytics Endpoints](#analytics-endpoints)
2. [System & Health Endpoints](#system--health-endpoints)
3. [Usage Examples](#usage-examples)

---

## Analytics Endpoints

### GET /api/v1/analytics/dashboard

Get comprehensive dashboard statistics including overview metrics, recent activity, and top violations.

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/analytics/dashboard"
```

**Response (200 OK):**
```json
{
  "overview": {
    "total_audits": 127,
    "policies_active": 3,
    "average_processing_time": 8.3,
    "compliance_rate": 0.74
  },
  "recent_activity": [
    {
      "date": "2025-01-03",
      "audits_count": 12,
      "issues_found": 4
    },
    {
      "date": "2025-01-02",
      "audits_count": 15,
      "issues_found": 6
    }
  ],
  "top_violations": [
    {
      "issue_type": "Payment terms exceeded",
      "count": 23,
      "severity": "High"
    },
    {
      "issue_type": "Missing Right to Audit clause",
      "count": 18,
      "severity": "Medium"
    },
    {
      "issue_type": "GDPR requirements not specified",
      "count": 12,
      "severity": "High"
    }
  ]
}
```

**Metrics Explained:**
- `total_audits` - Total number of audits performed
- `policies_active` - Number of active policies
- `average_processing_time` - Average audit processing time (seconds)
- `compliance_rate` - Percentage of compliant audits (0-1)
- `recent_activity` - Last 7 days of audit activity
- `top_violations` - Top 10 most common violations

---

### GET /api/v1/analytics/policies/{policy_id}/usage

Get detailed usage statistics for a specific policy.

**Path Parameters:**
- `policy_id` (string, required) - Policy UUID

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/analytics/policies/550e8400-e29b-41d4-a716-446655440000/usage"
```

**Response (200 OK):**
```json
{
  "policy_id": "550e8400-e29b-41d4-a716-446655440000",
  "policy_name": "Procurement Policy 2025",
  "usage_statistics": {
    "total_usage_count": 47,
    "last_used": "2025-01-03T15:30:00Z",
    "average_usage_per_day": 1.57,
    "created_at": "2025-01-01T10:00:00Z"
  },
  "recent_audits": [
    {
      "audit_id": "audit_uuid_1",
      "timestamp": "2025-01-03T15:30:00Z",
      "verdict": "Non-Compliant"
    },
    {
      "audit_id": "audit_uuid_2",
      "timestamp": "2025-01-03T14:20:00Z",
      "verdict": "Compliant"
    }
  ],
  "effectiveness": {
    "violations_detected": 12,
    "compliant_rate": 0.68
  }
}
```

---

## System & Health Endpoints

### GET /api/v1/health

System health check with component status and database metrics.

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/health"
```

**Response (200 OK - Healthy):**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T12:00:00Z",
  "components": {
    "vector_db": "operational",
    "metadata_db": "operational",
    "llm_api": "operational"
  },
  "database": {
    "policies_count": 3,
    "chunks_count": 267,
    "disk_usage_mb": 45.2
  }
}
```

**Response (200 OK - Degraded):**
```json
{
  "status": "degraded",
  "timestamp": "2025-01-01T12:00:00Z",
  "components": {
    "vector_db": "degraded",
    "metadata_db": "operational",
    "llm_api": "operational"
  },
  "database": {
    "policies_count": 3,
    "chunks_count": 0,
    "disk_usage_mb": 0
  }
}
```

**Status Values:**
- `healthy` - All systems operational
- `degraded` - Some components degraded but functional
- `not_configured` - Missing required configuration
- `error` - Critical error

**Component Status:**
- `operational` - Component working normally
- `degraded` - Component has issues but functional
- `not_configured` - Component not configured

---

### GET /api/v1/status

Detailed system status including system metrics, process info, and application statistics.

**Note:** This endpoint should be admin-only in production.

**Example Request:**
```bash
curl "http://localhost:8000/api/v1/status"
```

**Response (200 OK):**
```json
{
  "timestamp": "2025-01-01T12:00:00Z",
  "system": {
    "cpu_percent": 23.5,
    "memory_percent": 45.2,
    "memory_available_mb": 8192.5,
    "disk_percent": 62.3,
    "disk_free_gb": 125.7
  },
  "process": {
    "memory_mb": 256.8,
    "threads": 12,
    "uptime_seconds": 86400
  },
  "application": {
    "total_audits": 127,
    "total_policies": 3,
    "active_policies": 3,
    "chunks_count": 267,
    "audit_history_size_mb": 2.4
  },
  "api": {
    "total_requests": 0,
    "average_response_time": 0,
    "error_rate": 0
  },
  "environment": {
    "mistral_api_configured": true,
    "google_api_configured": true,
    "chroma_db_dir": "./chroma_db_data"
  }
}
```

---

## Usage Examples

### Python Examples

#### Dashboard Analytics
```python
import requests

# Get dashboard statistics
response = requests.get("http://localhost:8000/api/v1/analytics/dashboard")
dashboard = response.json()

print(f"Total Audits: {dashboard['overview']['total_audits']}")
print(f"Compliance Rate: {dashboard['overview']['compliance_rate'] * 100}%")
print(f"Active Policies: {dashboard['overview']['policies_active']}")

print("\nTop Violations:")
for violation in dashboard['top_violations'][:5]:
    print(f"  - {violation['issue_type']}: {violation['count']} ({violation['severity']})")

print("\nRecent Activity:")
for activity in dashboard['recent_activity']:
    print(f"  {activity['date']}: {activity['audits_count']} audits, {activity['issues_found']} issues")
```

#### Policy Usage Analytics
```python
import requests

policy_id = "550e8400-e29b-41d4-a716-446655440000"

response = requests.get(
    f"http://localhost:8000/api/v1/analytics/policies/{policy_id}/usage"
)
usage = response.json()

print(f"Policy: {usage['policy_name']}")
print(f"Total Usage: {usage['usage_statistics']['total_usage_count']}")
print(f"Last Used: {usage['usage_statistics']['last_used']}")
print(f"Avg Usage/Day: {usage['usage_statistics']['average_usage_per_day']:.2f}")
print(f"\nEffectiveness:")
print(f"  Violations Detected: {usage['effectiveness']['violations_detected']}")
print(f"  Compliant Rate: {usage['effectiveness']['compliant_rate'] * 100:.1f}%")
```

#### Health Check
```python
import requests

response = requests.get("http://localhost:8000/api/v1/health")
health = response.json()

print(f"System Status: {health['status'].upper()}")
print(f"\nComponents:")
for component, status in health['components'].items():
    icon = "✅" if status == "operational" else "⚠️"
    print(f"  {icon} {component}: {status}")

print(f"\nDatabase:")
print(f"  Policies: {health['database']['policies_count']}")
print(f"  Chunks: {health['database']['chunks_count']}")
print(f"  Disk Usage: {health['database']['disk_usage_mb']:.2f} MB")
```

#### Detailed System Status
```python
import requests

response = requests.get("http://localhost:8000/api/v1/status")
status = response.json()

print("System Resources:")
print(f"  CPU: {status['system']['cpu_percent']}%")
print(f"  Memory: {status['system']['memory_percent']}%")
print(f"  Disk: {status['system']['disk_percent']}%")

print(f"\nProcess Info:")
print(f"  Memory: {status['process']['memory_mb']:.2f} MB")
print(f"  Threads: {status['process']['threads']}")
print(f"  Uptime: {status['process']['uptime_seconds'] / 3600:.1f} hours")

print(f"\nApplication:")
print(f"  Total Audits: {status['application']['total_audits']}")
print(f"  Active Policies: {status['application']['active_policies']}")
print(f"  Chunks: {status['application']['chunks_count']}")
```

---

## Monitoring & Alerting

### Health Check Integration

#### Kubernetes Liveness Probe
```yaml
livenessProbe:
  httpGet:
    path: /api/v1/health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
```

#### Docker Health Check
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1
```

#### Monitoring Script
```python
import requests
import time

def monitor_health():
    while True:
        try:
            response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
            health = response.json()
            
            if health['status'] != 'healthy':
                # Send alert
                print(f"⚠️  ALERT: System status is {health['status']}")
                
                # Check components
                for component, status in health['components'].items():
                    if status != 'operational':
                        print(f"  Issue with {component}: {status}")
            
        except Exception as e:
            print(f"❌ Health check failed: {e}")
        
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    monitor_health()
```

---

## Dashboard Visualization

### Example Dashboard Layout

```
┌─────────────────────────────────────────────────────────────┐
│                    RULEMIRROR DASHBOARD                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Total Audits: 127        Compliance Rate: 74%              │
│  Active Policies: 3       Avg Processing: 8.3s              │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  Recent Activity (Last 7 Days)                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 2025-01-03: 12 audits, 4 issues                      │   │
│  │ 2025-01-02: 15 audits, 6 issues                      │   │
│  │ 2025-01-01: 10 audits, 2 issues                      │   │
│  └──────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│  Top Violations                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 1. Payment terms exceeded (23) - High                │   │
│  │ 2. Missing Right to Audit (18) - Medium              │   │
│  │ 3. GDPR requirements (12) - High                     │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Best Practices

### Analytics
1. **Caching** - Cache dashboard data for 5-10 minutes
2. **Pagination** - Limit recent activity to last 7-30 days
3. **Aggregation** - Pre-aggregate statistics for performance
4. **Time Zones** - Use UTC consistently

### Health Checks
1. **Timeouts** - Set reasonable timeouts (3-5 seconds)
2. **Retries** - Implement retry logic for transient failures
3. **Alerts** - Set up alerts for degraded status
4. **Logging** - Log all health check failures

### System Status
1. **Authentication** - Require admin authentication
2. **Rate Limiting** - Limit status endpoint calls
3. **Sensitive Data** - Don't expose API keys or secrets
4. **Metrics** - Track metrics over time for trends

---

## Production Enhancements

### Add Dependencies
```bash
pip install psutil  # For system metrics
```

### Implement Caching
```python
from functools import lru_cache
from datetime import datetime, timedelta

# Cache dashboard for 5 minutes
dashboard_cache = {"data": None, "expires": None}

@app.get("/api/v1/analytics/dashboard")
async def get_dashboard_analytics():
    now = datetime.utcnow()
    
    if dashboard_cache["expires"] and now < dashboard_cache["expires"]:
        return dashboard_cache["data"]
    
    # Generate dashboard data
    data = {...}
    
    # Cache for 5 minutes
    dashboard_cache["data"] = data
    dashboard_cache["expires"] = now + timedelta(minutes=5)
    
    return data
```

### Add Request Tracking
```python
from fastapi import Request
import time

request_metrics = {
    "total_requests": 0,
    "total_time": 0,
    "errors": 0
}

@app.middleware("http")
async def track_requests(request: Request, call_next):
    start_time = time.time()
    
    try:
        response = await call_next(request)
        request_metrics["total_requests"] += 1
        request_metrics["total_time"] += time.time() - start_time
        return response
    except Exception as e:
        request_metrics["errors"] += 1
        raise
```

---

**Status**: Analytics ✅ | Health Checks ✅ | System Monitoring ✅
