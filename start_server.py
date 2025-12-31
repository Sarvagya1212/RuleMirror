"""
RuleMirror API Server Startup Script
Run with: python start_server.py
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check required environment variables
required_vars = ["MISTRAL_API_KEY", "GOOGLE_API_KEY"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    print("❌ Missing required environment variables:")
    for var in missing_vars:
        print(f"   - {var}")
    print("\n💡 Please set these in your .env file")
    exit(1)

print("✅ Environment variables loaded")
print(f"✅ MISTRAL_API_KEY: {'*' * 20}{os.getenv('MISTRAL_API_KEY', '')[-4:]}")
print(f"✅ GOOGLE_API_KEY: {'*' * 20}{os.getenv('GOOGLE_API_KEY', '')[-4:]}")
print(f"✅ CHROMA_DB_DIR: {os.getenv('CHROMA_DB_DIR', './chroma_db_data')}")

print("\n🚀 Starting RuleMirror API Server...")
print("📡 API Docs: http://localhost:8000/docs")
print("📊 Health Check: http://localhost:8000/api/v1/health")
print("\n⏸️  Press CTRL+C to stop\n")

if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
