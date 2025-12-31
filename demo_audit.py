"""
Demo: Test RuleMirror with a sample contract audit
"""

import requests
import json

# Test contract text
contract = """
This agreement is between Company A and Vendor B.
Payment terms: Net-90 days from invoice date.
Vendor shall provide general liability insurance of $500,000.
Contract term: 2 years with automatic renewal.
Either party may terminate with 30 days notice.
"""

# Perform audit
response = requests.post(
    "http://localhost:8000/api/v1/audit",
    json={
        "contract_text": contract,
        "strictness_level": "Medium"
    }
)

print("=" * 60)
print("RuleMirror Contract Audit Demo")
print("=" * 60)
print(f"\nStatus Code: {response.status_code}")
print(f"\nAudit Results:")
print(json.dumps(response.json(), indent=2))
print("=" * 60)
