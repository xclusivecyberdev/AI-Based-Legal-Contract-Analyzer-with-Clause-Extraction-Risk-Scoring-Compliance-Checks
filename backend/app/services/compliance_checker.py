"""
Compliance Checking Engine
Industry and jurisdiction-specific compliance rules
"""
from typing import List, Dict
import re
from loguru import logger


class ComplianceChecker:
    """Check contracts for regulatory and industry compliance"""

    def __init__(self):
        # Define compliance rules by framework
        self.compliance_rules = {
            "gdpr": self._get_gdpr_rules(),
            "ccpa": self._get_ccpa_rules(),
            "hipaa": self._get_hipaa_rules(),
            "sox": self._get_sox_rules(),
            "general": self._get_general_rules()
        }

        # Industry-specific rules
        self.industry_rules = {
            "healthcare": ["hipaa", "general"],
            "finance": ["sox", "general"],
            "technology": ["gdpr", "ccpa", "general"],
            "hr": ["general"],
            "saas": ["gdpr", "ccpa", "general"]
        }

        # Jurisdiction-specific rules
        self.jurisdiction_rules = {
            "EU": ["gdpr", "general"],
            "California": ["ccpa", "general"],
            "US": ["general"],
            "UK": ["gdpr", "general"]
        }

    def check_compliance(
        self,
        text: str,
        clauses: List[Dict],
        industry: str = None,
        jurisdiction: str = None
    ) -> Dict:
        """
        Perform comprehensive compliance check

        Args:
            text: Full contract text
            clauses: Extracted clauses
            industry: Industry type
            jurisdiction: Legal jurisdiction

        Returns:
            Compliance check results
        """
        logger.info(f"Checking compliance for industry: {industry}, jurisdiction: {jurisdiction}")

        # Determine which rule sets to apply
        applicable_frameworks = set(["general"])

        if industry and industry.lower() in self.industry_rules:
            applicable_frameworks.update(self.industry_rules[industry.lower()])

        if jurisdiction and jurisdiction in self.jurisdiction_rules:
            applicable_frameworks.update(self.jurisdiction_rules[jurisdiction])

        # Run compliance checks
        all_checks = []
        passed_count = 0
        failed_count = 0
        critical_failures = []

        for framework in applicable_frameworks:
            if framework in self.compliance_rules:
                rules = self.compliance_rules[framework]
                for rule in rules:
                    result = self._check_rule(rule, text, clauses)
                    result["framework"] = framework
                    all_checks.append(result)

                    if result["passed"]:
                        passed_count += 1
                    else:
                        failed_count += 1
                        if result["severity"] == "critical":
                            critical_failures.append(result)

        # Calculate compliance score
        total_checks = len(all_checks)
        compliance_score = (passed_count / total_checks * 100) if total_checks > 0 else 100

        return {
            "compliance_score": round(compliance_score, 2),
            "total_checks": total_checks,
            "passed": passed_count,
            "failed": failed_count,
            "critical_failures": len(critical_failures),
            "checks": all_checks,
            "applicable_frameworks": list(applicable_frameworks)
        }

    def _check_rule(self, rule: Dict, text: str, clauses: List[Dict]) -> Dict:
        """Check a single compliance rule"""
        # Check if required keywords/patterns are present
        text_lower = text.lower()
        found = False
        evidence = None

        for pattern in rule["patterns"]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                found = True
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                evidence = text[start:end].strip()
                break

        # For "must_not_contain" rules, invert the logic
        if rule.get("must_not_contain", False):
            found = not found

        passed = found if not rule.get("optional", False) else True

        return {
            "rule_id": rule["id"],
            "rule_name": rule["name"],
            "passed": passed,
            "severity": rule["severity"],
            "finding": rule["finding_pass"] if passed else rule["finding_fail"],
            "recommendation": None if passed else rule["recommendation"],
            "evidence": evidence if found else None
        }

    def _get_gdpr_rules(self) -> List[Dict]:
        """GDPR compliance rules"""
        return [
            {
                "id": "gdpr_data_processing",
                "name": "Data Processing Agreement",
                "patterns": [
                    r"data processing agreement",
                    r"process personal data",
                    r"data processor"
                ],
                "severity": "critical",
                "finding_pass": "Contract includes data processing provisions",
                "finding_fail": "Contract lacks required data processing agreement (GDPR Article 28)",
                "recommendation": "Add a Data Processing Agreement (DPA) or Data Processing Addendum that complies with GDPR Article 28 requirements."
            },
            {
                "id": "gdpr_data_subject_rights",
                "name": "Data Subject Rights",
                "patterns": [
                    r"data subject rights",
                    r"right to access",
                    r"right to erasure",
                    r"right to rectification"
                ],
                "severity": "critical",
                "finding_pass": "Contract addresses data subject rights",
                "finding_fail": "Contract does not address data subject rights (GDPR Chapter III)",
                "recommendation": "Include provisions for data subject rights including access, rectification, erasure, and portability."
            },
            {
                "id": "gdpr_breach_notification",
                "name": "Data Breach Notification",
                "patterns": [
                    r"data breach",
                    r"security breach.*?notify",
                    r"breach notification",
                    r"72 hours"
                ],
                "severity": "critical",
                "finding_pass": "Contract includes breach notification requirements",
                "finding_fail": "Contract lacks data breach notification provisions (GDPR Article 33)",
                "recommendation": "Add breach notification requirements within 72 hours as required by GDPR Article 33."
            },
            {
                "id": "gdpr_international_transfer",
                "name": "International Data Transfer",
                "patterns": [
                    r"international.*?transfer",
                    r"standard contractual clauses",
                    r"scc",
                    r"adequacy decision"
                ],
                "severity": "high",
                "finding_pass": "Contract addresses international data transfers",
                "finding_fail": "Contract does not address international data transfer mechanisms",
                "recommendation": "Include provisions for international data transfers using SCCs or other approved mechanisms.",
                "optional": True
            },
            {
                "id": "gdpr_subprocessors",
                "name": "Sub-processors",
                "patterns": [
                    r"sub-?processor",
                    r"third[ -]party processor"
                ],
                "severity": "high",
                "finding_pass": "Contract addresses use of sub-processors",
                "finding_fail": "Contract does not adequately address sub-processor usage",
                "recommendation": "Add provisions requiring consent or notification for sub-processor engagement."
            }
        ]

    def _get_ccpa_rules(self) -> List[Dict]:
        """CCPA (California Consumer Privacy Act) compliance rules"""
        return [
            {
                "id": "ccpa_consumer_rights",
                "name": "Consumer Rights",
                "patterns": [
                    r"right to know",
                    r"right to delete",
                    r"right to opt-out",
                    r"consumer.*?rights"
                ],
                "severity": "critical",
                "finding_pass": "Contract addresses CCPA consumer rights",
                "finding_fail": "Contract does not address CCPA consumer rights",
                "recommendation": "Include provisions for California consumer rights under CCPA."
            },
            {
                "id": "ccpa_sale_of_data",
                "name": "Sale of Personal Information",
                "patterns": [
                    r"sale of personal information",
                    r"do not sell",
                    r"selling.*?personal data"
                ],
                "severity": "high",
                "finding_pass": "Contract addresses sale of personal information",
                "finding_fail": "Contract does not address whether personal information will be sold",
                "recommendation": "Clearly state whether personal information will be sold and provide opt-out mechanisms."
            },
            {
                "id": "ccpa_service_provider",
                "name": "Service Provider Obligations",
                "patterns": [
                    r"service provider",
                    r"business purpose"
                ],
                "severity": "high",
                "finding_pass": "Contract defines service provider relationship",
                "finding_fail": "Contract does not properly define service provider obligations",
                "recommendation": "Define the service provider relationship and limit use of personal information to business purposes."
            }
        ]

    def _get_hipaa_rules(self) -> List[Dict]:
        """HIPAA compliance rules for healthcare"""
        return [
            {
                "id": "hipaa_baa",
                "name": "Business Associate Agreement",
                "patterns": [
                    r"business associate agreement",
                    r"baa",
                    r"protected health information",
                    r"phi"
                ],
                "severity": "critical",
                "finding_pass": "Contract includes Business Associate Agreement",
                "finding_fail": "Contract lacks required Business Associate Agreement for PHI",
                "recommendation": "Include a HIPAA-compliant Business Associate Agreement (BAA)."
            },
            {
                "id": "hipaa_security",
                "name": "Security Safeguards",
                "patterns": [
                    r"administrative.*?safeguards",
                    r"physical.*?safeguards",
                    r"technical.*?safeguards",
                    r"hipaa.*?security"
                ],
                "severity": "critical",
                "finding_pass": "Contract addresses HIPAA security safeguards",
                "finding_fail": "Contract does not address required HIPAA security safeguards",
                "recommendation": "Include provisions for administrative, physical, and technical safeguards."
            },
            {
                "id": "hipaa_breach",
                "name": "Breach Notification",
                "patterns": [
                    r"breach.*?phi",
                    r"breach notification",
                    r"unsecured.*?protected health"
                ],
                "severity": "critical",
                "finding_pass": "Contract includes PHI breach notification requirements",
                "finding_fail": "Contract lacks PHI breach notification provisions",
                "recommendation": "Add breach notification requirements for PHI as required by HIPAA Breach Notification Rule."
            }
        ]

    def _get_sox_rules(self) -> List[Dict]:
        """SOX (Sarbanes-Oxley) compliance rules for finance"""
        return [
            {
                "id": "sox_internal_controls",
                "name": "Internal Controls",
                "patterns": [
                    r"internal controls",
                    r"financial reporting",
                    r"sox.*?compliance"
                ],
                "severity": "high",
                "finding_pass": "Contract addresses internal controls",
                "finding_fail": "Contract does not address internal controls for financial reporting",
                "recommendation": "Include provisions for maintaining internal controls over financial reporting."
            },
            {
                "id": "sox_audit_rights",
                "name": "Audit Rights",
                "patterns": [
                    r"audit rights",
                    r"right to audit",
                    r"inspection.*?records"
                ],
                "severity": "high",
                "finding_pass": "Contract includes audit rights",
                "finding_fail": "Contract lacks audit rights provisions",
                "recommendation": "Add audit rights allowing inspection of records and controls."
            },
            {
                "id": "sox_record_retention",
                "name": "Record Retention",
                "patterns": [
                    r"record retention",
                    r"retain.*?records",
                    r"document retention"
                ],
                "severity": "medium",
                "finding_pass": "Contract includes record retention requirements",
                "finding_fail": "Contract does not specify record retention requirements",
                "recommendation": "Include record retention policies compliant with SOX requirements."
            }
        ]

    def _get_general_rules(self) -> List[Dict]:
        """General legal best practices"""
        return [
            {
                "id": "general_governing_law",
                "name": "Governing Law",
                "patterns": [
                    r"governed by.*?laws? of",
                    r"governing law",
                    r"choice of law"
                ],
                "severity": "high",
                "finding_pass": "Contract specifies governing law",
                "finding_fail": "Contract does not specify governing law",
                "recommendation": "Add a governing law clause specifying which jurisdiction's laws apply."
            },
            {
                "id": "general_dispute_resolution",
                "name": "Dispute Resolution",
                "patterns": [
                    r"dispute resolution",
                    r"arbitration",
                    r"mediation",
                    r"litigation"
                ],
                "severity": "high",
                "finding_pass": "Contract includes dispute resolution mechanism",
                "finding_fail": "Contract lacks dispute resolution provisions",
                "recommendation": "Add dispute resolution provisions (arbitration, mediation, or litigation)."
            },
            {
                "id": "general_termination",
                "name": "Termination Clause",
                "patterns": [
                    r"termination",
                    r"terminate.*?agreement",
                    r"cancellation"
                ],
                "severity": "critical",
                "finding_pass": "Contract includes termination provisions",
                "finding_fail": "Contract lacks termination clause",
                "recommendation": "Add clear termination provisions including grounds, notice periods, and effects."
            },
            {
                "id": "general_limitation_liability",
                "name": "Limitation of Liability",
                "patterns": [
                    r"limitation of liability",
                    r"liability.*?limited to",
                    r"maximum liability"
                ],
                "severity": "medium",
                "finding_pass": "Contract includes limitation of liability",
                "finding_fail": "Contract does not limit liability",
                "recommendation": "Consider adding reasonable limitation of liability provisions.",
                "optional": True
            },
            {
                "id": "general_force_majeure",
                "name": "Force Majeure",
                "patterns": [
                    r"force majeure",
                    r"act of god",
                    r"beyond.*?control"
                ],
                "severity": "low",
                "finding_pass": "Contract includes force majeure clause",
                "finding_fail": "Contract lacks force majeure provisions",
                "recommendation": "Consider adding force majeure clause for unforeseeable circumstances.",
                "optional": True
            },
            {
                "id": "general_confidentiality",
                "name": "Confidentiality",
                "patterns": [
                    r"confidential",
                    r"non-disclosure",
                    r"proprietary.*?information"
                ],
                "severity": "high",
                "finding_pass": "Contract includes confidentiality provisions",
                "finding_fail": "Contract lacks confidentiality protections",
                "recommendation": "Add confidentiality provisions to protect sensitive information."
            },
            {
                "id": "general_entire_agreement",
                "name": "Entire Agreement",
                "patterns": [
                    r"entire agreement",
                    r"entire understanding",
                    r"supersedes.*?prior"
                ],
                "severity": "medium",
                "finding_pass": "Contract includes entire agreement clause",
                "finding_fail": "Contract lacks entire agreement clause",
                "recommendation": "Add entire agreement clause to supersede prior negotiations."
            }
        ]

    def get_compliance_report(self, compliance_results: Dict) -> str:
        """Generate human-readable compliance report"""
        report = []
        report.append(f"Compliance Score: {compliance_results['compliance_score']}%")
        report.append(f"Total Checks: {compliance_results['total_checks']}")
        report.append(f"Passed: {compliance_results['passed']}")
        report.append(f"Failed: {compliance_results['failed']}")
        report.append(f"Critical Failures: {compliance_results['critical_failures']}\n")

        if compliance_results['failed'] > 0:
            report.append("Failed Checks:")
            for check in compliance_results['checks']:
                if not check['passed']:
                    report.append(f"  [{check['severity'].upper()}] {check['rule_name']}")
                    report.append(f"    Finding: {check['finding']}")
                    report.append(f"    Recommendation: {check['recommendation']}\n")

        return "\n".join(report)
