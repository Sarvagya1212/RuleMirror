# Integration Guide for Analytics and Chunk Endpoints

The analytics and chunk management endpoints are currently in separate files but need to be integrated into `api_server.py`.

## Quick Fix:

Add these imports and include the endpoint files at the end of `api_server.py`:

```python
# At the end of api_server.py, before if __name__ == "__main__":

# Import and register additional endpoints
import sys
sys.path.append(str(Path(__file__).parent))

# Execute chunk management endpoints
exec(open("backend/chunk_export_endpoints.py").read())

# Execute analytics and health endpoints  
exec(open("backend/analytics_health_endpoints.py").read())
```

## Better Solution (Recommended):

Convert the endpoint files to use FastAPI's `APIRouter` and include them properly.

I'll implement the better solution now...
