# API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
Currently, the API is open. In production, implement JWT-based authentication.

## Endpoints

### Contracts

#### Upload Contract
```http
POST /contracts/upload
Content-Type: multipart/form-data

Parameters:
- file: PDF file (required)
- title: Contract title (optional)
- document_type: Type of contract (optional)
- jurisdiction: Legal jurisdiction (optional)
- industry: Industry sector (optional)
- force_ocr: Force OCR (boolean, optional)

Response: 200 OK
{
  "id": 1,
  "title": "Service Agreement",
  "filename": "contract.pdf",
  "status": "uploaded",
  "created_at": "2024-01-01T00:00:00"
}
```

#### Analyze Contract
```http
POST /contracts/{contract_id}/analyze

Parameters:
- include_recommendations: boolean (default: true)
- check_compliance: boolean (default: true)

Response: 200 OK
{
  "contract_id": 1,
  "status": "completed",
  "risk_analysis": {
    "overall_risk_score": 65.5,
    "risk_level": "medium",
    "total_risks_found": 5,
    "risks": [...]
  },
  "compliance_analysis": {
    "compliance_score": 85.0,
    "passed": 8,
    "failed": 2
  },
  "summary": {
    "risk_score": 65.5,
    "compliance_score": 85.0,
    "total_clauses": 15
  }
}
```

#### Get Contract Details
```http
GET /contracts/{contract_id}

Response: 200 OK
{
  "id": 1,
  "title": "Service Agreement",
  "risk_score": 65.5,
  "risk_level": "medium",
  "compliance_score": 85.0,
  "sections": [...],
  "clauses": [...],
  "risks": [...],
  "compliance_checks": [...]
}
```

#### List Contracts
```http
GET /contracts?skip=0&limit=100&status=completed

Response: 200 OK
[
  {
    "id": 1,
    "title": "Service Agreement",
    "risk_score": 65.5,
    "status": "completed"
  },
  ...
]
```

#### Delete Contract
```http
DELETE /contracts/{contract_id}

Response: 200 OK
{
  "message": "Contract deleted successfully"
}
```

#### Compare Contracts
```http
POST /contracts/compare
Content-Type: application/json

{
  "contract_id_1": 1,
  "contract_id_2": 2
}

Response: 200 OK
{
  "contract_1": {...},
  "contract_2": {...},
  "risk_comparison": {...},
  "similarity_score": 0.75
}
```

#### Bulk Analyze
```http
POST /contracts/bulk-analyze
Content-Type: application/json

{
  "contract_ids": [1, 2, 3]
}

Response: 200 OK
[
  {
    "contract_id": 1,
    "status": "completed",
    "risk_analysis": {...}
  },
  ...
]
```

#### Improve Clause
```http
POST /contracts/clauses/{clause_id}/improve
Content-Type: application/json

{
  "improvement_type": "general"
}

Response: 200 OK
{
  "clause_id": 1,
  "original_clause": "...",
  "improvement": {
    "analysis": "...",
    "improved_clause": "...",
    "explanation": "..."
  }
}
```

### Analytics

#### Get Analytics Summary
```http
GET /analytics/summary

Response: 200 OK
{
  "total_contracts": 50,
  "average_risk_score": 58.3,
  "risk_distribution": {
    "low": 15,
    "medium": 20,
    "high": 10,
    "critical": 5
  },
  "common_risks": [...],
  "compliance_summary": {
    "pass_rate": 82.5
  }
}
```

#### Get Risk Trends
```http
GET /analytics/trends?days=30

Response: 200 OK
{
  "period_days": 30,
  "trends": [
    {
      "date": "2024-01-01",
      "contract_count": 5,
      "average_risk_score": 60.2
    },
    ...
  ]
}
```

#### Get Clause Distribution
```http
GET /analytics/clause-distribution

Response: 200 OK
{
  "distribution": [
    {
      "category": "payment_terms",
      "count": 45
    },
    ...
  ]
}
```

#### Get Compliance Breakdown
```http
GET /analytics/compliance-breakdown

Response: 200 OK
{
  "by_framework": [
    {
      "framework": "gdpr",
      "total": 10,
      "passed": 8,
      "pass_rate": 80.0
    }
  ],
  "by_severity": [...]
}
```

#### Search Contracts
```http
POST /analytics/search
Content-Type: application/json

{
  "query": "confidentiality",
  "filters": {
    "risk_level": "high",
    "industry": "technology"
  },
  "limit": 10
}

Response: 200 OK
{
  "total_results": 15,
  "contracts": [...],
  "clauses": [...]
}
```

#### Get Risk Heatmap
```http
GET /analytics/risk-heatmap

Response: 200 OK
{
  "heatmap": [
    {
      "category": "indemnity",
      "total_clauses": 30,
      "average_risk_score": 72.5,
      "risky_clause_count": 18
    },
    ...
  ]
}
```

#### Get Contract Timeline
```http
GET /analytics/contract/{contract_id}/timeline

Response: 200 OK
{
  "contract_id": 1,
  "timeline": [
    {
      "type": "deadline",
      "description": "Payment due within 30 days",
      "clause_id": 5
    },
    ...
  ]
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "detail": "Contract not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

- Default: 60 requests per minute per IP
- Configurable in backend/.env

## Data Models

### Contract
```typescript
{
  id: number
  title: string
  filename: string
  document_type?: string
  party_a?: string
  party_b?: string
  jurisdiction?: string
  industry?: string
  status: "uploaded" | "processing" | "completed" | "failed"
  risk_score?: number
  risk_level?: "low" | "medium" | "high" | "critical"
  compliance_score?: number
  created_at: datetime
  analyzed_at?: datetime
}
```

### Clause
```typescript
{
  id: number
  category: string
  content: string
  confidence_score?: number
  sentiment_score?: number
  is_risky: boolean
  risk_score?: number
  obligations?: string[]
  deadlines?: object[]
}
```

### Risk
```typescript
{
  id: number
  risk_type: string
  risk_level: "low" | "medium" | "high" | "critical"
  risk_score: number
  title: string
  description: string
  recommendation?: string
  evidence_text?: string
}
```

### Compliance Check
```typescript
{
  id: number
  rule_id: string
  rule_name: string
  framework: string
  passed: boolean
  severity: string
  finding: string
  recommendation?: string
}
```

## Webhooks (Coming Soon)

Subscribe to events:
- contract.uploaded
- contract.analyzed
- contract.failed
- risk.detected

## SDK Examples

### Python
```python
import requests

# Upload contract
with open('contract.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/contracts/upload',
        files={'file': f},
        data={'title': 'My Contract'}
    )
contract_id = response.json()['id']

# Analyze
analysis = requests.post(
    f'http://localhost:8000/api/v1/contracts/{contract_id}/analyze'
).json()

print(f"Risk Score: {analysis['summary']['risk_score']}")
```

### JavaScript
```javascript
// Upload contract
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('title', 'My Contract');

const uploadResponse = await fetch('http://localhost:8000/api/v1/contracts/upload', {
  method: 'POST',
  body: formData
});

const contract = await uploadResponse.json();

// Analyze
const analysisResponse = await fetch(
  `http://localhost:8000/api/v1/contracts/${contract.id}/analyze`,
  { method: 'POST' }
);

const analysis = await analysisResponse.json();
console.log('Risk Score:', analysis.summary.risk_score);
```

## Support

For API support, open an issue on GitHub or contact support.
