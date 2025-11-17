"""
Tests for Compliance Checker
"""
import pytest
from app.services.compliance_checker import ComplianceChecker


@pytest.fixture
def compliance_checker():
    return ComplianceChecker()


def test_gdpr_compliance(compliance_checker):
    """Test GDPR compliance checking"""
    text = """
    The parties shall process personal data in accordance with GDPR.
    Data subjects have the right to access, rectification, and erasure.
    Data breach notification will be provided within 72 hours.
    """

    result = compliance_checker.check_compliance(text, [], "technology", "EU")

    assert result["compliance_score"] > 0
    assert "gdpr" in result["applicable_frameworks"]


def test_hipaa_compliance(compliance_checker):
    """Test HIPAA compliance for healthcare"""
    text = """
    This Business Associate Agreement governs the use of Protected Health Information (PHI).
    Administrative, physical, and technical safeguards are required.
    """

    result = compliance_checker.check_compliance(text, [], "healthcare", "US")

    assert result["compliance_score"] > 0
    assert "hipaa" in result["applicable_frameworks"]


def test_missing_compliance(compliance_checker):
    """Test detection of compliance failures"""
    text = "This is a basic agreement with no compliance provisions."

    result = compliance_checker.check_compliance(text, [], "healthcare", "US")

    assert result["failed"] > 0
    assert result["critical_failures"] > 0


def test_compliance_report_generation(compliance_checker):
    """Test compliance report generation"""
    result = {
        "compliance_score": 75.5,
        "total_checks": 10,
        "passed": 8,
        "failed": 2,
        "critical_failures": 1,
        "checks": [
            {
                "rule_name": "Test Rule",
                "severity": "high",
                "passed": False,
                "finding": "Test finding",
                "recommendation": "Test recommendation"
            }
        ]
    }

    report = compliance_checker.get_compliance_report(result)

    assert "75.5" in report
    assert "Test Rule" in report
