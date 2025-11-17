"""
Tests for Risk Scorer
"""
import pytest
from app.services.risk_scorer import RiskScorer


@pytest.fixture
def risk_scorer():
    return RiskScorer()


def test_unlimited_liability_detection(risk_scorer):
    """Test detection of unlimited liability"""
    clause = "The Company shall have unlimited liability for any damages."

    risks = risk_scorer._analyze_clause_risk(clause)

    assert len(risks) > 0
    assert any(r["risk_id"] == "unlimited_liability" for r in risks)


def test_auto_renewal_detection(risk_scorer):
    """Test detection of auto-renewal clauses"""
    clause = "This agreement will automatically renew for successive one-year terms."

    risks = risk_scorer._analyze_clause_risk(clause)

    assert len(risks) > 0
    assert any(r["risk_id"] == "auto_renewal" for r in risks)


def test_risk_level_calculation(risk_scorer):
    """Test risk level calculation"""
    risk_level = risk_scorer._calculate_risk_level(75.0, 5)
    assert risk_level == "critical"

    risk_level = risk_scorer._calculate_risk_level(50.0, 2)
    assert risk_level == "medium"

    risk_level = risk_scorer._calculate_risk_level(20.0, 0)
    assert risk_level == "low"


def test_missing_clause_detection(risk_scorer):
    """Test detection of missing clauses"""
    text = "This is a simple agreement between parties."

    missing = risk_scorer._check_missing_clauses(text, "US", "technology")

    assert len(missing) > 0
    # Should flag missing termination, confidentiality, etc.
