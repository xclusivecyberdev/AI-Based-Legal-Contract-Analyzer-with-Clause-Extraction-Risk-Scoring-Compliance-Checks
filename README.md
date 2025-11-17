# AI-Powered Legal Contract Analyzer

A comprehensive AI-powered platform for analyzing legal contracts with clause extraction, risk scoring, compliance checking, and intelligent recommendations.

## Features

### Core Capabilities
- **PDF Ingestion & OCR**: Process both digital and scanned legal documents
- **Intelligent Segmentation**: Automatically identify sections (Recitals, Terms, Definitions, etc.)
- **Clause Extraction**: Extract key clauses using LegalBERT and advanced NLP
- **Clause Classification**: Categorize clauses (Payment Terms, IP, Confidentiality, etc.)
- **Risk Scoring**: Identify high-risk clauses and missing mandatory provisions
- **Compliance Checking**: Industry and jurisdiction-specific compliance rules
- **Contract Comparison**: Side-by-side analysis with redlining
- **AI Recommendations**: Suggest improved wording using generative AI
- **Analytics Dashboard**: Track trends, patterns, and historical risks

### Advanced Features
- Semantic similarity clustering
- Contract search with natural language queries
- Bulk contract analysis APIs
- Audit logs and enterprise SSO
- Export annotated contracts
- GDPR, HIPAA, and industry-specific compliance

## Architecture

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── core/           # Configuration and security
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   │   ├── pdf_processor.py
│   │   │   ├── clause_extractor.py
│   │   │   ├── risk_scorer.py
│   │   │   ├── compliance_checker.py
│   │   │   └── recommendation_engine.py
│   │   └── schemas/        # Pydantic schemas
│   ├── ml_models/          # Trained models
│   └── tests/
├── frontend/               # React dashboard
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
├── docker/                 # Docker configuration
└── docs/                   # Documentation
```

## Technology Stack

### Backend
- **Framework**: FastAPI
- **NLP**: Transformers (LegalBERT), spaCy
- **PDF Processing**: PyMuPDF, pdfplumber
- **OCR**: Tesseract
- **Database**: PostgreSQL, Redis
- **ML**: PyTorch, scikit-learn
- **Vector Store**: FAISS, Pinecone

### Frontend
- **Framework**: React + TypeScript
- **UI**: Material-UI
- **State**: Redux Toolkit
- **Charts**: Recharts
- **PDF Viewer**: react-pdf

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Docker (optional)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AI-Based-Legal-Contract-Analyzer-with-Clause-Extraction-Risk-Scoring-Compliance-Checks
```

2. Backend setup:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Frontend setup:
```bash
cd frontend
npm install
```

4. Configure environment:
```bash
cp backend/.env.example backend/.env
# Edit .env with your configuration
```

5. Run migrations:
```bash
cd backend
alembic upgrade head
```

6. Start services:
```bash
# Backend (from backend/)
uvicorn app.main:app --reload

# Frontend (from frontend/)
npm start
```

### Docker Deployment

```bash
docker-compose up -d
```

## API Documentation

Once running, visit:
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Dashboard: http://localhost:3000

## Usage Examples

### Upload and Analyze a Contract

```python
import requests

# Upload contract
with open('contract.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/contracts/upload',
        files={'file': f}
    )
contract_id = response.json()['id']

# Get analysis
analysis = requests.get(
    f'http://localhost:8000/api/v1/contracts/{contract_id}/analysis'
).json()

print(f"Risk Score: {analysis['risk_score']}")
print(f"High-Risk Clauses: {len(analysis['high_risk_clauses'])}")
```

### Bulk Analysis

```python
# Analyze multiple contracts
contracts = ['contract1.pdf', 'contract2.pdf', 'contract3.pdf']
results = requests.post(
    'http://localhost:8000/api/v1/contracts/bulk-analyze',
    json={'contract_ids': contract_ids}
).json()
```

## Compliance Rules

Supported compliance frameworks:
- GDPR (EU)
- CCPA (California)
- HIPAA (Healthcare)
- SOX (Finance)
- Custom industry rules

## Risk Detection

The system detects:
- Excessive liability clauses
- Auto-renewal traps
- Unfavorable arbitration requirements
- Exclusivity terms
- Privacy compliance issues
- Missing mandatory clauses
- Unclear termination conditions
- Unbalanced indemnification

## License

MIT License

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md)

## Support

For issues and questions, please open a GitHub issue.
