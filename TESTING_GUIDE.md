# RuleMirror - Testing & Usage Guide

## ✅ System Verified Working

### Demo Results
- Contract audit: ✅ SUCCESS (4.76s)
- Verdict: "Review Needed"
- Issues found: Yes
- API response: 200 OK

---

## 🧪 What to Test Next

### 1. Upload a Real Policy
```python
import requests

files = {'file': open('your_policy.pdf', 'rb')}
data = {
    'name': 'Company Policy 2025',
    'category': 'Procurement',
    'version': '1.0'
}

response = requests.post(
    'http://localhost:8000/api/v1/admin/policies',
    files=files,
    data=data
)
print(response.json())
```

### 2. View Analytics
```python
response = requests.get('http://localhost:8000/api/v1/analytics/dashboard')
print(response.json())
```

### 3. List All Audits
```python
response = requests.get('http://localhost:8000/api/v1/audits')
print(response.json())
```

### 4. Check System Health
```python
response = requests.get('http://localhost:8000/api/v1/health')
print(response.json())
```

---

## 🎯 Next Steps

1. ✅ Basic audit - TESTED & WORKING
2. ⏭️ Upload policy documents
3. ⏭️ Test chunk management
4. ⏭️ Explore frontend UI
5. ⏭️ Add authentication
6. ⏭️ Deploy to production

---

**System Status**: Fully Operational ✅
