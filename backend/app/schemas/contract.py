"""
Pydantic schemas for contract API requests/responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ContractStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ClauseCategory(str, Enum):
    PAYMENT_TERMS = "payment_terms"
    GOVERNING_LAW = "governing_law"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    CONFIDENTIALITY = "confidentiality"
    WARRANTY = "warranty"
    NON_COMPETE = "non_compete"
    TERMINATION = "termination"
    INDEMNITY = "indemnity"
    LIABILITY = "liability"
    FORCE_MAJEURE = "force_majeure"
    ARBITRATION = "arbitration"
    DATA_PRIVACY = "data_privacy"
    SERVICE_LEVEL = "service_level"
    AUTO_RENEWAL = "auto_renewal"
    EXCLUSIVITY = "exclusivity"
    OTHER = "other"


# Request Schemas
class ContractUploadRequest(BaseModel):
    title: Optional[str] = None
    document_type: Optional[str] = None
    jurisdiction: Optional[str] = None
    industry: Optional[str] = None
    force_ocr: bool = False


class ContractAnalysisRequest(BaseModel):
    contract_id: int
    include_recommendations: bool = True
    check_compliance: bool = True


class BulkAnalysisRequest(BaseModel):
    contract_ids: List[int]


class CompareContractsRequest(BaseModel):
    contract_id_1: int
    contract_id_2: int


class ClauseImprovementRequest(BaseModel):
    clause_id: int
    improvement_type: str = "general"  # general, risk_mitigation, alternative


# Response Schemas
class ClauseResponse(BaseModel):
    id: int
    category: ClauseCategory
    title: Optional[str]
    content: str
    confidence_score: Optional[float]
    sentiment_score: Optional[float]
    is_risky: bool
    risk_score: Optional[float]
    risk_explanation: Optional[str]
    obligations: Optional[List[str]]
    deadlines: Optional[List[Dict]]
    entities: Optional[List[Dict]]

    class Config:
        from_attributes = True


class RiskItemResponse(BaseModel):
    id: int
    risk_type: str
    risk_level: RiskLevel
    risk_score: float
    title: str
    description: str
    recommendation: Optional[str]
    evidence_text: Optional[str]

    class Config:
        from_attributes = True


class ComplianceCheckResponse(BaseModel):
    id: int
    rule_id: str
    rule_name: str
    framework: str
    passed: bool
    severity: str
    finding: str
    recommendation: Optional[str]

    class Config:
        from_attributes = True


class ContractSectionResponse(BaseModel):
    id: int
    section_type: str
    title: Optional[str]
    content: str
    order_index: Optional[int]
    page_start: Optional[int]
    page_end: Optional[int]

    class Config:
        from_attributes = True


class ContractResponse(BaseModel):
    id: int
    title: str
    filename: str
    document_type: Optional[str]
    party_a: Optional[str]
    party_b: Optional[str]
    effective_date: Optional[datetime]
    expiration_date: Optional[datetime]
    jurisdiction: Optional[str]
    industry: Optional[str]
    status: ContractStatus
    ocr_performed: bool
    risk_score: Optional[float]
    risk_level: Optional[RiskLevel]
    compliance_score: Optional[float]
    created_at: datetime
    analyzed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ContractDetailResponse(ContractResponse):
    sections: List[ContractSectionResponse]
    clauses: List[ClauseResponse]
    risks: List[RiskItemResponse]
    compliance_checks: List[ComplianceCheckResponse]

    class Config:
        from_attributes = True


class AnalysisResultResponse(BaseModel):
    contract_id: int
    status: str
    risk_analysis: Dict[str, Any]
    compliance_analysis: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    summary: Dict[str, Any]


class ContractComparisonResponse(BaseModel):
    contract_1: ContractResponse
    contract_2: ContractResponse
    risk_comparison: Dict[str, Any]
    clause_comparison: Dict[str, Any]
    similarity_score: float
    differences: List[Dict[str, Any]]


class AnalyticsSummaryResponse(BaseModel):
    total_contracts: int
    average_risk_score: float
    risk_distribution: Dict[str, int]
    common_risks: List[Dict[str, Any]]
    compliance_summary: Dict[str, Any]
    recent_activity: List[Dict[str, Any]]


class ClauseImprovementResponse(BaseModel):
    clause_id: int
    original_clause: str
    improvement: Dict[str, Any]
    alternative: Optional[Dict[str, Any]] = None


class SearchRequest(BaseModel):
    query: str
    filters: Optional[Dict[str, Any]] = None
    limit: int = 10


class SearchResultResponse(BaseModel):
    total_results: int
    contracts: List[ContractResponse]
    clauses: List[ClauseResponse]
    relevance_scores: List[float]
