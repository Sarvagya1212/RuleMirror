# RuleMirror - Quick Start Guide

## 🚀 System is Running!

**Backend**: http://localhost:8000  
**Frontend**: http://localhost:3000  
**API Docs**: http://localhost:8000/docs

---

## 📝 Next Steps

### 1. Upload a Policy Document

```bash
curl -X POST "http://localhost:8000/api/v1/admin/policies" \
  -F "file=@path/to/policy.pdf" \
  -F "name=Company Policy 2025" \
  -F "category=Procurement" \
  -F "version=1.0"
```

### 2. Run Your First Audit

```bash
curl -X POST "http://localhost:8000/api/v1/audit" \
  -H "Content-Type: application/json" \
  -d '{
    "contract_text": "Payment terms are Net-90 days. Vendor must provide insurance.",
    "strictness_level": "Medium"
  }'
```

### 3. View Analytics

Visit: http://localhost:8000/api/v1/analytics/dashboard

### 4. Explore the Frontend

Open: http://localhost:3000

---

## 🎯 What You Can Do Now

✅ Upload policy documents  
✅ Audit contracts against policies  
✅ View compliance analytics  
✅ Manage policy chunks  
✅ Export reports  
✅ Monitor system health  

---

## 📚 Documentation

- [API Guide](API_GUIDE.md)
- [Admin Guide](ADMIN_API_GUIDE.md)
- [Security Guide](SECURITY.md)
- [Database Schema](DATABASE_SCHEMA.md)

---

**Ready to use!** 🎉
