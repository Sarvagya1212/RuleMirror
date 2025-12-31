"""
Test RuleMirror API Endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoint(name, url):
    """Test a single endpoint"""
    try:
        response = requests.get(url)
        print(f"\n✅ {name}")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)[:200]}...")
        return True
    except Exception as e:
        print(f"\n❌ {name}")
        print(f"   Error: {str(e)}")
        return False

print("=" * 60)
print("RuleMirror API Endpoint Tests")
print("=" * 60)

# Test endpoints
endpoints = [
    ("Root", f"{BASE_URL}/"),
    ("Health Check", f"{BASE_URL}/api/v1/health"),
    ("Analytics Dashboard", f"{BASE_URL}/api/v1/analytics/dashboard"),
    ("Policy List", f"{BASE_URL}/api/v1/admin/policies"),
]

passed = 0
for name, url in endpoints:
    if test_endpoint(name, url):
        passed += 1

print("\n" + "=" * 60)
print(f"Results: {passed}/{len(endpoints)} endpoints working")
print("=" * 60)
