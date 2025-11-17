"""
Analytics API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Dict
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.contract import Contract, RiskItem, Clause, ComplianceCheck, RiskLevel
from app.schemas.contract import AnalyticsSummaryResponse, SearchRequest, SearchResultResponse

router = APIRouter()


@router.get("/summary", response_model=AnalyticsSummaryResponse)
async def get_analytics_summary(db: Session = Depends(get_db)):
    """
    Get overall analytics summary

    Provides:
    - Total contracts analyzed
    - Average risk score
    - Risk distribution
    - Common risks
    - Compliance summary
    """
    # Total contracts
    total_contracts = db.query(Contract).count()

    # Average risk score
    avg_risk = db.query(func.avg(Contract.risk_score)).filter(
        Contract.risk_score.isnot(None)
    ).scalar() or 0

    # Risk distribution
    risk_distribution = {
        "low": db.query(Contract).filter(Contract.risk_level == RiskLevel.LOW).count(),
        "medium": db.query(Contract).filter(Contract.risk_level == RiskLevel.MEDIUM).count(),
        "high": db.query(Contract).filter(Contract.risk_level == RiskLevel.HIGH).count(),
        "critical": db.query(Contract).filter(Contract.risk_level == RiskLevel.CRITICAL).count(),
    }

    # Common risks (top 10)
    common_risks = db.query(
        RiskItem.risk_type,
        func.count(RiskItem.id).label('count'),
        func.avg(RiskItem.risk_score).label('avg_score')
    ).group_by(
        RiskItem.risk_type
    ).order_by(
        desc('count')
    ).limit(10).all()

    common_risks_list = [
        {
            "risk_type": r[0],
            "count": r[1],
            "average_score": float(r[2]) if r[2] else 0
        }
        for r in common_risks
    ]

    # Compliance summary
    total_checks = db.query(ComplianceCheck).count()
    passed_checks = db.query(ComplianceCheck).filter(
        ComplianceCheck.passed == True
    ).count()

    compliance_summary = {
        "total_checks": total_checks,
        "passed": passed_checks,
        "failed": total_checks - passed_checks,
        "pass_rate": (passed_checks / total_checks * 100) if total_checks > 0 else 0
    }

    # Recent activity (last 10 contracts)
    recent_contracts = db.query(Contract).order_by(
        desc(Contract.created_at)
    ).limit(10).all()

    recent_activity = [
        {
            "contract_id": c.id,
            "title": c.title,
            "risk_score": c.risk_score,
            "status": c.status,
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in recent_contracts
    ]

    return AnalyticsSummaryResponse(
        total_contracts=total_contracts,
        average_risk_score=round(float(avg_risk), 2),
        risk_distribution=risk_distribution,
        common_risks=common_risks_list,
        compliance_summary=compliance_summary,
        recent_activity=recent_activity
    )


@router.get("/trends")
async def get_risk_trends(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get risk trends over time

    Returns daily risk scores and contract counts
    """
    start_date = datetime.utcnow() - timedelta(days=days)

    # Get contracts created in the time period
    contracts = db.query(Contract).filter(
        Contract.created_at >= start_date
    ).order_by(Contract.created_at).all()

    # Group by date
    trends = {}
    for contract in contracts:
        date_key = contract.created_at.date().isoformat()
        if date_key not in trends:
            trends[date_key] = {
                "date": date_key,
                "count": 0,
                "total_risk": 0,
                "contracts": []
            }
        trends[date_key]["count"] += 1
        if contract.risk_score:
            trends[date_key]["total_risk"] += contract.risk_score
        trends[date_key]["contracts"].append(contract.id)

    # Calculate averages
    result = []
    for date_key, data in trends.items():
        result.append({
            "date": data["date"],
            "contract_count": data["count"],
            "average_risk_score": data["total_risk"] / data["count"] if data["count"] > 0 else 0,
            "contract_ids": data["contracts"]
        })

    return {
        "period_days": days,
        "trends": sorted(result, key=lambda x: x["date"])
    }


@router.get("/clause-distribution")
async def get_clause_distribution(db: Session = Depends(get_db)):
    """
    Get distribution of clause categories across all contracts
    """
    distribution = db.query(
        Clause.category,
        func.count(Clause.id).label('count')
    ).group_by(
        Clause.category
    ).order_by(
        desc('count')
    ).all()

    return {
        "distribution": [
            {
                "category": d[0],
                "count": d[1]
            }
            for d in distribution
        ]
    }


@router.get("/compliance-breakdown")
async def get_compliance_breakdown(db: Session = Depends(get_db)):
    """
    Get compliance breakdown by framework and severity
    """
    # By framework
    by_framework = db.query(
        ComplianceCheck.framework,
        func.count(ComplianceCheck.id).label('total'),
        func.sum(func.cast(ComplianceCheck.passed, db.Integer)).label('passed')
    ).group_by(
        ComplianceCheck.framework
    ).all()

    framework_data = [
        {
            "framework": f[0],
            "total": f[1],
            "passed": f[2] or 0,
            "failed": f[1] - (f[2] or 0),
            "pass_rate": ((f[2] or 0) / f[1] * 100) if f[1] > 0 else 0
        }
        for f in by_framework
    ]

    # By severity (failed checks only)
    by_severity = db.query(
        ComplianceCheck.severity,
        func.count(ComplianceCheck.id).label('count')
    ).filter(
        ComplianceCheck.passed == False
    ).group_by(
        ComplianceCheck.severity
    ).all()

    severity_data = [
        {
            "severity": s[0],
            "count": s[1]
        }
        for s in by_severity
    ]

    return {
        "by_framework": framework_data,
        "by_severity": severity_data
    }


@router.post("/search", response_model=SearchResultResponse)
async def search_contracts(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search contracts and clauses by query

    Supports:
    - Full-text search
    - Filters by risk level, industry, jurisdiction
    - Clause category filtering
    """
    query = request.query.lower()
    filters = request.filters or {}

    # Search contracts
    contract_query = db.query(Contract).filter(
        (Contract.title.ilike(f"%{query}%")) |
        (Contract.raw_text.ilike(f"%{query}%"))
    )

    # Apply filters
    if "risk_level" in filters:
        contract_query = contract_query.filter(
            Contract.risk_level == filters["risk_level"]
        )

    if "industry" in filters:
        contract_query = contract_query.filter(
            Contract.industry == filters["industry"]
        )

    if "jurisdiction" in filters:
        contract_query = contract_query.filter(
            Contract.jurisdiction == filters["jurisdiction"]
        )

    contracts = contract_query.limit(request.limit).all()

    # Search clauses
    clause_query = db.query(Clause).filter(
        Clause.content.ilike(f"%{query}%")
    )

    if "category" in filters:
        clause_query = clause_query.filter(
            Clause.category == filters["category"]
        )

    clauses = clause_query.limit(request.limit).all()

    # Calculate simple relevance scores (would use proper search engine in production)
    contract_scores = [1.0] * len(contracts)

    return SearchResultResponse(
        total_results=len(contracts) + len(clauses),
        contracts=contracts,
        clauses=clauses,
        relevance_scores=contract_scores
    )


@router.get("/risk-heatmap")
async def get_risk_heatmap(db: Session = Depends(get_db)):
    """
    Get risk heatmap by clause category
    Shows which clause categories have highest average risk
    """
    heatmap = db.query(
        Clause.category,
        func.count(Clause.id).label('count'),
        func.avg(Clause.risk_score).label('avg_risk'),
        func.sum(func.cast(Clause.is_risky, db.Integer)).label('risky_count')
    ).filter(
        Clause.risk_score.isnot(None)
    ).group_by(
        Clause.category
    ).order_by(
        desc('avg_risk')
    ).all()

    return {
        "heatmap": [
            {
                "category": h[0],
                "total_clauses": h[1],
                "average_risk_score": float(h[2]) if h[2] else 0,
                "risky_clause_count": h[3] or 0,
                "risk_percentage": ((h[3] or 0) / h[1] * 100) if h[1] > 0 else 0
            }
            for h in heatmap
        ]
    }


@router.get("/contract/{contract_id}/timeline")
async def get_contract_timeline(
    contract_id: int,
    db: Session = Depends(get_db)
):
    """
    Get timeline of events for a contract (deadlines, obligations, etc.)
    """
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    # Extract deadlines from clauses
    clauses = db.query(Clause).filter(Clause.contract_id == contract_id).all()

    timeline = []
    for clause in clauses:
        if clause.deadlines:
            for deadline in clause.deadlines:
                timeline.append({
                    "type": "deadline",
                    "clause_id": clause.id,
                    "clause_category": clause.category,
                    "description": deadline.get("text", ""),
                    "context": deadline.get("context", "")
                })

    # Add contract dates
    if contract.effective_date:
        timeline.append({
            "type": "effective_date",
            "date": contract.effective_date.isoformat(),
            "description": "Contract Effective Date"
        })

    if contract.expiration_date:
        timeline.append({
            "type": "expiration_date",
            "date": contract.expiration_date.isoformat(),
            "description": "Contract Expiration Date"
        })

    return {
        "contract_id": contract_id,
        "timeline": timeline
    }
