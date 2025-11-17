"""
Database models for contracts and analysis
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class ContractStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Contract(Base):
    """Contract document model"""
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer)
    file_hash = Column(String(64), unique=True, index=True)

    # Document metadata
    document_type = Column(String(100))  # NDA, Employment, SaaS, etc.
    party_a = Column(String(255))
    party_b = Column(String(255))
    effective_date = Column(DateTime)
    expiration_date = Column(DateTime)
    jurisdiction = Column(String(100))
    industry = Column(String(100))

    # Processing status
    status = Column(Enum(ContractStatus), default=ContractStatus.UPLOADED)
    ocr_performed = Column(Boolean, default=False)

    # Analysis results
    risk_score = Column(Float)  # 0-100
    risk_level = Column(Enum(RiskLevel))
    compliance_score = Column(Float)  # 0-100

    # Extracted text
    raw_text = Column(Text)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    analyzed_at = Column(DateTime)

    # Relationships
    sections = relationship("ContractSection", back_populates="contract", cascade="all, delete-orphan")
    clauses = relationship("Clause", back_populates="contract", cascade="all, delete-orphan")
    risks = relationship("RiskItem", back_populates="contract", cascade="all, delete-orphan")
    compliance_checks = relationship("ComplianceCheck", back_populates="contract", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="contract", cascade="all, delete-orphan")


class ContractSection(Base):
    """Document sections (Recitals, Terms, etc.)"""
    __tablename__ = "contract_sections"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)

    section_type = Column(String(100))  # Recitals, Terms, Definitions, etc.
    title = Column(String(255))
    content = Column(Text, nullable=False)
    order_index = Column(Integer)

    page_start = Column(Integer)
    page_end = Column(Integer)

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    contract = relationship("Contract", back_populates="sections")


class ClauseCategory(str, enum.Enum):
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


class Clause(Base):
    """Extracted clauses from contracts"""
    __tablename__ = "clauses"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)

    category = Column(Enum(ClauseCategory), nullable=False)
    title = Column(String(255))
    content = Column(Text, nullable=False)

    # NLP metrics
    confidence_score = Column(Float)  # 0-1
    sentiment_score = Column(Float)  # -1 to 1

    # Position in document
    page_number = Column(Integer)
    position_start = Column(Integer)
    position_end = Column(Integer)

    # Risk assessment
    is_risky = Column(Boolean, default=False)
    risk_score = Column(Float)
    risk_explanation = Column(Text)

    # Metadata
    obligations = Column(JSON)  # List of obligations
    deadlines = Column(JSON)  # List of deadlines
    entities = Column(JSON)  # Named entities

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    contract = relationship("Contract", back_populates="clauses")


class RiskItem(Base):
    """Identified risks in contract"""
    __tablename__ = "risk_items"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)
    clause_id = Column(Integer, ForeignKey("clauses.id"), nullable=True)

    risk_type = Column(String(100))  # excessive_liability, auto_renewal, etc.
    risk_level = Column(Enum(RiskLevel), nullable=False)
    risk_score = Column(Float)

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    recommendation = Column(Text)

    # Evidence
    evidence_text = Column(Text)

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    contract = relationship("Contract", back_populates="risks")


class ComplianceCheck(Base):
    """Compliance check results"""
    __tablename__ = "compliance_checks"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)

    rule_id = Column(String(100), nullable=False)
    rule_name = Column(String(255), nullable=False)
    framework = Column(String(100))  # GDPR, HIPAA, etc.
    industry = Column(String(100))

    passed = Column(Boolean, nullable=False)
    severity = Column(String(50))  # critical, high, medium, low

    finding = Column(Text)
    recommendation = Column(Text)

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    contract = relationship("Contract", back_populates="compliance_checks")


class AuditLog(Base):
    """Audit trail for contract operations"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=True)

    user_id = Column(Integer)  # Foreign key to users table
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100))
    entity_id = Column(Integer)

    details = Column(JSON)
    ip_address = Column(String(50))
    user_agent = Column(String(512))

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    contract = relationship("Contract", back_populates="audit_logs")


class User(Base):
    """User model"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255))

    full_name = Column(String(255))
    organization = Column(String(255))
    role = Column(String(50), default="user")  # admin, user

    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    created_at = Column(DateTime, server_default=func.now())
    last_login = Column(DateTime)
