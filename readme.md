# RuleMirror

**AI-Powered Legal Compliance Auditor**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

RuleMirror is a production-ready legal compliance auditor that uses AI to analyze contracts against policy documents, identify violations, and provide detailed compliance reports.

---

## ✨ Features

### AI-Powered Auditing
- 🤖 **Mistral Small 3** (128k context) for legal reasoning
- 🔍 **RAG** with semantic search via ChromaDB
- 📊 **Severity Classification** (High/Medium/Low)
- 📝 **Citation Tracking** with source references
- ⚙️ **Configurable Strictness** levels

### Admin Capabilities
- 📤 **Policy Upload** with metadata
- ✏️ **Chunk-Level Editing** with auto re-embedding
- 🗑️ **Bulk Operations** for efficient management
- 👥 **User Management** with role-based access
- 📋 **Immutable Audit Trail** for compliance

### Analytics & Monitoring
- 📈 **Dashboard Statistics** with compliance rates
- 📊 **Usage Tracking** per policy
- 🏥 **Health Checks** for all components
- 💻 **System Metrics** (CPU, memory, disk)

### Security
- 🔐 **JWT Authentication** with 24h expiration
- 🔒 **Password Hashing** (bcrypt)
- 🛡️ **Rate Limiting** (10/min for audits)
- ✅ **Input Validation** (Pydantic)
- 🚫 **SQL Injection & XSS Prevention**

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend)
- Mistral API key
- Google API key (for embeddings)

### Backend Setup

```bash
# Clone repository
git clone https://github.com/yourusername/RuleMirror.git
cd RuleMirror

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys:
# MISTRAL_API_KEY=your_mistral_key
# GOOGLE_API_KEY=your_google_key

# Initialize database
python -c "from backend.database_models import init_database; init_database()"

# Start server
python api_server.py
```

Server runs at: **http://localhost:8000**  
API Docs: **http://localhost:8000/docs**

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at: **http://localhost:3000**

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [API Guide](API_GUIDE.md) | Core API endpoints reference |
| [Admin API](ADMIN_API_GUIDE.md) | Admin endpoints guide |
| [Security](SECURITY.md) | Authentication & security |
| [Database Schema](DATABASE_SCHEMA.md) | Database structure |
| [Components](frontend/COMPONENTS.md) | Frontend components |
| [Project Summary](PROJECT_SUMMARY.md) | Complete overview |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│              Modern UI with Glassmorphism                │
└────────────────────┬────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────┐
│                 Backend (FastAPI)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │   Auth   │  │   RAG    │  │  Admin Endpoints     │  │
│  │   JWT    │  │ Mistral  │  │  Policy Management   │  │
│  └──────────┘  └──────────┘  └──────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼────────┐      ┌─────────▼────────┐
│   PostgreSQL   │      │    ChromaDB      │
│   Metadata     │      │   Embeddings     │
└────────────────┘      └──────────────────┘
```

---

## 📡 API Endpoints

### Core Audit (3 endpoints)
- `POST /api/v1/audit` - Perform compliance audit
- `GET /api/v1/audits` - List audit history
- `GET /api/v1/audits/{id}` - Get specific audit

### Admin Policy (5 endpoints)
- `POST /admin/policies` - Upload with metadata
- `GET /admin/policies` - List all policies
- `GET /admin/policies/{id}` - Policy details
- `PATCH /admin/policies/{id}` - Update metadata
- `DELETE /admin/policies/{id}` - Delete policy

### Chunk Management (4 endpoints)
- `GET /admin/policies/{id}/chunks` - List chunks
- `DELETE /admin/chunks/{id}` - Delete chunk
- `DELETE /admin/chunks/bulk` - Bulk delete
- `PATCH /admin/chunks/{id}` - Edit chunk

### Export (3 endpoints)
- `GET /export/policy/{id}` - Export policy
- `POST /export/audit/{id}` - Export audit report
- `POST /export/compare-policies` - Compare policies

### Analytics (2 endpoints)
- `GET /analytics/dashboard` - Dashboard stats
- `GET /analytics/policies/{id}/usage` - Policy usage

### System (2 endpoints)
- `GET /health` - Health check
- `GET /status` - Detailed status

**Total: 25+ Endpoints**

---

## 🗄️ Database Schema

### Tables
1. **policies** - Policy metadata
2. **chunks** - Chunk metadata (embeddings in ChromaDB)
3. **audits** - Audit execution records
4. **audit_issues** - Individual issues found
5. **users** - User accounts
6. **audit_logs** - Admin action trail

See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) for details.

---

## 🔒 Security

### Authentication
- JWT tokens with 24-hour expiration
- Bcrypt password hashing
- Role-based access control (Admin/User/Viewer)

### Protection
- Rate limiting (10 audits/minute)
- Input validation (Pydantic)
- File upload security (10MB max, PDF/TXT/DOCX only)
- SQL injection prevention
- XSS protection
- CORS configuration

See [SECURITY.md](SECURITY.md) for details.

---

## 🧪 Testing

### Run Backend Tests
```bash
# All tests
pytest

# Security tests
pytest tests/test_security.py -v

# Backend tests
python test_backend.py

# Adversarial tests
python tests/run_adversarial_tests.py
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

---

## 📦 Deployment

### Docker
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
```env
# AI Models
MISTRAL_API_KEY=your_mistral_key
GOOGLE_API_KEY=your_google_key

# Database
DATABASE_URL=postgresql://user:pass@localhost/rulemirror
CHROMA_DB_DIR=./chroma_db_data

# Security
JWT_SECRET_KEY=your-secret-key
ENVIRONMENT=production
```

### Production Checklist
- [ ] Set up PostgreSQL database
- [ ] Configure environment variables
- [ ] Enable HTTPS/TLS
- [ ] Set up authentication
- [ ] Configure CORS
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Run security audit

---

## 📊 Project Statistics

- **Backend Endpoints**: 25+
- **Database Tables**: 6
- **Frontend Pages**: 7
- **Components**: 30+
- **Documentation Files**: 15+
- **Lines of Code**: ~10,000+

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Mistral AI** - Legal reasoning LLM
- **Google** - Text embeddings
- **ChromaDB** - Vector database
- **FastAPI** - Backend framework
- **React** - Frontend framework

---

## 📞 Support

- **Documentation**: See `docs/` folder
- **API Docs**: http://localhost:8000/docs
- **Issues**: GitHub Issues
- **Email**: support@rulemirror.com

---

## 🎯 Roadmap

- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Mobile app
- [ ] Integration with DocuSign
- [ ] Automated policy updates
- [ ] Machine learning model fine-tuning

---

**Built with ❤️ using FastAPI, React, Mistral AI, and ChromaDB**

**Status**: 🚀 Production-Ready | 📚 Fully Documented | ✅ All Features Complete