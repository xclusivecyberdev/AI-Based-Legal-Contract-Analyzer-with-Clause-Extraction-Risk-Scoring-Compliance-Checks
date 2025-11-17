"""
Contract API Endpoints
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import hashlib
import os
from datetime import datetime
from loguru import logger

from app.core.database import get_db
from app.core.config import settings
from app.models.contract import Contract, ContractSection, Clause, RiskItem, ComplianceCheck, ContractStatus
from app.schemas.contract import (
    ContractResponse,
    ContractDetailResponse,
    AnalysisResultResponse,
    ContractComparisonResponse,
    BulkAnalysisRequest,
    CompareContractsRequest,
    ClauseImprovementResponse,
    ClauseImprovementRequest
)
from app.services.pdf_processor import PDFProcessor
from app.services.clause_extractor import ClauseExtractor
from app.services.risk_scorer import RiskScorer
from app.services.compliance_checker import ComplianceChecker
from app.services.recommendation_engine import RecommendationEngine

router = APIRouter()

# Initialize services
pdf_processor = PDFProcessor()
clause_extractor = ClauseExtractor()
risk_scorer = RiskScorer()
compliance_checker = ComplianceChecker()
recommendation_engine = RecommendationEngine()


@router.post("/upload", response_model=ContractResponse)
async def upload_contract(
    file: UploadFile = File(...),
    title: str = None,
    document_type: str = None,
    jurisdiction: str = None,
    industry: str = None,
    force_ocr: bool = False,
    db: Session = Depends(get_db)
):
    """
    Upload a contract document for analysis

    - **file**: PDF file
    - **title**: Contract title (optional)
    - **document_type**: Type of contract (NDA, Employment, SaaS, etc.)
    - **jurisdiction**: Legal jurisdiction
    - **industry**: Industry sector
    - **force_ocr**: Force OCR even if text is extractable
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        # Read file content
        content = await file.read()
        file_hash = hashlib.sha256(content).hexdigest()

        # Check if contract already exists
        existing = db.query(Contract).filter(Contract.file_hash == file_hash).first()
        if existing:
            raise HTTPException(status_code=400, detail="Contract already uploaded")

        # Save file
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_hash}.pdf")
        with open(file_path, "wb") as f:
            f.write(content)

        # Create contract record
        contract = Contract(
            title=title or file.filename,
            filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            file_hash=file_hash,
            document_type=document_type,
            jurisdiction=jurisdiction,
            industry=industry,
            status=ContractStatus.UPLOADED
        )

        db.add(contract)
        db.commit()
        db.refresh(contract)

        logger.info(f"Contract uploaded: {contract.id}")

        return contract

    except Exception as e:
        logger.error(f"Error uploading contract: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{contract_id}/analyze", response_model=AnalysisResultResponse)
async def analyze_contract(
    contract_id: int,
    include_recommendations: bool = True,
    check_compliance: bool = True,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """
    Analyze a contract and extract clauses, risks, and compliance issues

    - **contract_id**: Contract ID
    - **include_recommendations**: Include AI recommendations
    - **check_compliance**: Perform compliance checks
    """
    try:
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            raise HTTPException(status_code=404, detail="Contract not found")

        if contract.status == ContractStatus.PROCESSING:
            raise HTTPException(status_code=400, detail="Contract is already being processed")

        # Update status
        contract.status = ContractStatus.PROCESSING
        db.commit()

        logger.info(f"Analyzing contract: {contract_id}")

        # Step 1: Extract text from PDF
        logger.info("Step 1: Extracting text from PDF")
        pdf_data = pdf_processor.extract_text(contract.file_path)
        contract.raw_text = pdf_data["text"]
        contract.ocr_performed = pdf_data["ocr_performed"]

        # Extract metadata
        parties = pdf_processor.extract_parties(pdf_data["text"])
        contract.party_a = parties[0]
        contract.party_b = parties[1]

        dates = pdf_processor.extract_dates(pdf_data["text"])
        # Note: Would need proper date parsing here

        # Step 2: Segment document
        logger.info("Step 2: Segmenting document")
        sections = pdf_processor.segment_document(pdf_data["text"])

        # Save sections
        for section_type, section_list in sections.items():
            for idx, section_data in enumerate(section_list):
                section = ContractSection(
                    contract_id=contract.id,
                    section_type=section_type,
                    content=section_data["content"],
                    order_index=idx
                )
                db.add(section)

        # Step 3: Extract clauses
        logger.info("Step 3: Extracting clauses")
        clauses = clause_extractor.extract_clauses(pdf_data["text"], sections)

        # Save clauses
        clause_objects = []
        for clause_data in clauses:
            clause = Clause(
                contract_id=contract.id,
                category=clause_data["category"],
                content=clause_data["content"],
                confidence_score=clause_data["confidence"],
                sentiment_score=clause_data["sentiment"],
                obligations=clause_data.get("obligations", []),
                deadlines=clause_data.get("deadlines", []),
                entities=clause_data.get("entities", [])
            )
            db.add(clause)
            clause_objects.append(clause)

        db.flush()  # Get IDs for clauses

        # Step 4: Risk analysis
        logger.info("Step 4: Analyzing risks")
        risk_analysis = risk_scorer.analyze_contract_risk(
            clauses,
            pdf_data["text"],
            contract.jurisdiction,
            contract.industry
        )

        contract.risk_score = risk_analysis["overall_risk_score"]
        contract.risk_level = risk_analysis["risk_level"]

        # Save risk items
        for risk_data in risk_analysis["risks"]:
            risk = RiskItem(
                contract_id=contract.id,
                risk_type=risk_data["risk_id"],
                risk_level=risk_data["severity"],
                risk_score=risk_data["score"],
                title=risk_data["title"],
                description=risk_data["description"],
                recommendation=risk_data["recommendation"],
                evidence_text=risk_data.get("evidence")
            )
            db.add(risk)

        # Step 5: Compliance check
        compliance_analysis = None
        if check_compliance:
            logger.info("Step 5: Checking compliance")
            compliance_analysis = compliance_checker.check_compliance(
                pdf_data["text"],
                clauses,
                contract.industry,
                contract.jurisdiction
            )

            contract.compliance_score = compliance_analysis["compliance_score"]

            # Save compliance checks
            for check_data in compliance_analysis["checks"]:
                check = ComplianceCheck(
                    contract_id=contract.id,
                    rule_id=check_data["rule_id"],
                    rule_name=check_data["rule_name"],
                    framework=check_data["framework"],
                    passed=check_data["passed"],
                    severity=check_data["severity"],
                    finding=check_data["finding"],
                    recommendation=check_data.get("recommendation")
                )
                db.add(check)

        # Step 6: Generate recommendations
        recommendations = None
        if include_recommendations:
            logger.info("Step 6: Generating recommendations")
            high_risk_clauses = [c for c in clauses if risk_analysis.get("risks")]
            # Generate recommendations for top 3 risky clauses
            recommendations = []
            # This would be expanded based on actual implementation needs

        # Update contract status
        contract.status = ContractStatus.COMPLETED
        contract.analyzed_at = datetime.utcnow()
        db.commit()

        logger.info(f"Contract analysis completed: {contract_id}")

        return AnalysisResultResponse(
            contract_id=contract.id,
            status="completed",
            risk_analysis=risk_analysis,
            compliance_analysis=compliance_analysis,
            recommendations=recommendations,
            summary={
                "risk_score": contract.risk_score,
                "risk_level": contract.risk_level,
                "compliance_score": contract.compliance_score,
                "total_clauses": len(clauses),
                "high_risk_count": risk_analysis["high_risk_count"],
                "compliance_passed": compliance_analysis["passed"] if compliance_analysis else 0
            }
        )

    except Exception as e:
        logger.error(f"Error analyzing contract: {e}")
        contract.status = ContractStatus.FAILED
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{contract_id}", response_model=ContractDetailResponse)
async def get_contract(contract_id: int, db: Session = Depends(get_db)):
    """Get contract details with all analysis results"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    return contract


@router.get("/", response_model=List[ContractResponse])
async def list_contracts(
    skip: int = 0,
    limit: int = 100,
    status: ContractStatus = None,
    db: Session = Depends(get_db)
):
    """List all contracts"""
    query = db.query(Contract)

    if status:
        query = query.filter(Contract.status == status)

    contracts = query.offset(skip).limit(limit).all()
    return contracts


@router.delete("/{contract_id}")
async def delete_contract(contract_id: int, db: Session = Depends(get_db)):
    """Delete a contract"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    # Delete file
    if os.path.exists(contract.file_path):
        os.remove(contract.file_path)

    db.delete(contract)
    db.commit()

    return {"message": "Contract deleted successfully"}


@router.post("/compare", response_model=ContractComparisonResponse)
async def compare_contracts(
    request: CompareContractsRequest,
    db: Session = Depends(get_db)
):
    """Compare two contracts side-by-side"""
    contract1 = db.query(Contract).filter(Contract.id == request.contract_id_1).first()
    contract2 = db.query(Contract).filter(Contract.id == request.contract_id_2).first()

    if not contract1 or not contract2:
        raise HTTPException(status_code=404, detail="One or both contracts not found")

    # Compare risks
    risks1 = db.query(RiskItem).filter(RiskItem.contract_id == contract1.id).all()
    risks2 = db.query(RiskItem).filter(RiskItem.contract_id == contract2.id).all()

    risk_comparison = risk_scorer.compare_contract_risks(
        {"risks": [{"risk_id": r.risk_type, "score": r.risk_score} for r in risks1],
         "overall_risk_score": contract1.risk_score},
        {"risks": [{"risk_id": r.risk_type, "score": r.risk_score} for r in risks2],
         "overall_risk_score": contract2.risk_score}
    )

    # Compare clauses
    clauses1 = db.query(Clause).filter(Clause.contract_id == contract1.id).all()
    clauses2 = db.query(Clause).filter(Clause.contract_id == contract2.id).all()

    # Calculate similarity (simplified)
    similarity_score = 0.75  # Placeholder

    return ContractComparisonResponse(
        contract_1=contract1,
        contract_2=contract2,
        risk_comparison=risk_comparison,
        clause_comparison={
            "contract1_clauses": len(clauses1),
            "contract2_clauses": len(clauses2)
        },
        similarity_score=similarity_score,
        differences=[]
    )


@router.post("/bulk-analyze", response_model=List[AnalysisResultResponse])
async def bulk_analyze(
    request: BulkAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Analyze multiple contracts in bulk"""
    results = []

    for contract_id in request.contract_ids:
        try:
            # For production, this should be done asynchronously
            result = await analyze_contract(contract_id, True, True, background_tasks, db)
            results.append(result)
        except Exception as e:
            logger.error(f"Error analyzing contract {contract_id}: {e}")
            results.append({
                "contract_id": contract_id,
                "status": "failed",
                "error": str(e)
            })

    return results


@router.post("/clauses/{clause_id}/improve", response_model=ClauseImprovementResponse)
async def improve_clause(
    clause_id: int,
    request: ClauseImprovementRequest,
    db: Session = Depends(get_db)
):
    """Get AI-powered improvement suggestions for a clause"""
    clause = db.query(Clause).filter(Clause.id == clause_id).first()
    if not clause:
        raise HTTPException(status_code=404, detail="Clause not found")

    improvement = recommendation_engine.improve_clause(
        clause.content,
        clause.category,
        [clause.risk_explanation] if clause.risk_explanation else []
    )

    alternative = None
    if request.improvement_type == "alternative":
        alternative = recommendation_engine.generate_alternative(
            clause.content,
            clause.category,
            [clause.risk_explanation] if clause.risk_explanation else []
        )

    return ClauseImprovementResponse(
        clause_id=clause.id,
        original_clause=clause.content,
        improvement=improvement,
        alternative=alternative
    )
