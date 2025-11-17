"""
Risk Scoring Service
Assesses contract clauses for potential risks and assigns risk scores
"""
from typing import List, Dict, Tuple
import re
from loguru import logger


class RiskScorer:
    """Assess and score risks in contract clauses"""

    def __init__(self):
        # Define risk patterns and their severity
        self.risk_patterns = {
            # High-risk patterns
            "unlimited_liability": {
                "patterns": [
                    r"unlimited liability",
                    r"no limit.*?liability",
                    r"liability.*?without limit"
                ],
                "severity": "critical",
                "score": 90,
                "description": "Unlimited liability exposure"
            },
            "auto_renewal": {
                "patterns": [
                    r"automatically renew",
                    r"auto-renew",
                    r"renewal.*?automatic",
                    r"unless.*?notice.*?terminate"
                ],
                "severity": "high",
                "score": 75,
                "description": "Auto-renewal clause without clear opt-out"
            },
            "binding_arbitration": {
                "patterns": [
                    r"binding arbitration",
                    r"arbitration.*?final",
                    r"waive.*?right.*?jury"
                ],
                "severity": "medium",
                "score": 60,
                "description": "Mandatory binding arbitration"
            },
            "exclusivity": {
                "patterns": [
                    r"exclusive(?:ly)?\s+(?:right|license|agreement)",
                    r"sole.*?provider",
                    r"may not.*?compete"
                ],
                "severity": "high",
                "score": 70,
                "description": "Exclusivity requirements"
            },
            "indemnification_broad": {
                "patterns": [
                    r"indemnify.*?any.*?all",
                    r"hold.*?harmless.*?from.*?any",
                    r"defend.*?indemnify.*?all claims"
                ],
                "severity": "high",
                "score": 80,
                "description": "Broad indemnification obligations"
            },
            "liability_cap_low": {
                "patterns": [
                    r"liability.*?limited to.*?\$\d+",
                    r"maximum.*?liability.*?fees paid",
                    r"not exceed.*?amount paid"
                ],
                "severity": "medium",
                "score": 55,
                "description": "Low liability cap"
            },
            "data_usage_broad": {
                "patterns": [
                    r"use.*?data.*?any purpose",
                    r"collect.*?information.*?without",
                    r"share.*?data.*?third parties"
                ],
                "severity": "high",
                "score": 75,
                "description": "Broad data usage rights"
            },
            "ip_assignment": {
                "patterns": [
                    r"assign.*?all.*?intellectual property",
                    r"ownership.*?work product",
                    r"hereby assign.*?ip"
                ],
                "severity": "high",
                "score": 70,
                "description": "IP rights assignment"
            },
            "termination_difficult": {
                "patterns": [
                    r"may not.*?terminate",
                    r"termination.*?only.*?cause",
                    r"(?:90|180).*?days.*?notice"
                ],
                "severity": "medium",
                "score": 60,
                "description": "Difficult termination conditions"
            },
            "warranty_disclaimer": {
                "patterns": [
                    r"as is.*?without warranty",
                    r"disclaims all warranties",
                    r"no warranty.*?fitness"
                ],
                "severity": "medium",
                "score": 65,
                "description": "Broad warranty disclaimer"
            },
            "non_compete": {
                "patterns": [
                    r"non-compete",
                    r"covenant not to compete",
                    r"shall not.*?compete.*?business"
                ],
                "severity": "high",
                "score": 75,
                "description": "Non-compete restrictions"
            },
            "unilateral_modification": {
                "patterns": [
                    r"may.*?modify.*?without notice",
                    r"change.*?terms.*?at.*?time",
                    r"reserve.*?right.*?amend"
                ],
                "severity": "medium",
                "score": 60,
                "description": "Unilateral modification rights"
            }
        }

        # Missing mandatory clauses
        self.mandatory_clauses = {
            "gdpr_compliance": {
                "keywords": ["gdpr", "data protection", "personal data", "data subject rights"],
                "required_for": ["EU", "Europe"],
                "severity": "critical",
                "score": 95
            },
            "data_breach_notification": {
                "keywords": ["data breach", "security incident", "notify", "breach notification"],
                "required_for": ["all"],
                "severity": "high",
                "score": 85
            },
            "service_level_agreement": {
                "keywords": ["sla", "service level", "uptime", "availability"],
                "required_for": ["SaaS", "software"],
                "severity": "medium",
                "score": 60
            },
            "termination_clause": {
                "keywords": ["termination", "terminate", "cancellation"],
                "required_for": ["all"],
                "severity": "critical",
                "score": 90
            },
            "confidentiality": {
                "keywords": ["confidential", "proprietary", "non-disclosure"],
                "required_for": ["all"],
                "severity": "high",
                "score": 75
            }
        }

    def analyze_contract_risk(
        self,
        clauses: List[Dict],
        full_text: str,
        jurisdiction: str = None,
        industry: str = None
    ) -> Dict:
        """
        Perform comprehensive risk analysis on contract

        Args:
            clauses: List of extracted clauses
            full_text: Full contract text
            jurisdiction: Contract jurisdiction
            industry: Industry type

        Returns:
            Risk analysis results with score and identified risks
        """
        logger.info("Performing risk analysis")

        risks = []
        total_risk_score = 0
        high_risk_count = 0

        # Analyze each clause for risks
        for clause in clauses:
            clause_risks = self._analyze_clause_risk(clause["content"])
            for risk in clause_risks:
                risk["clause_id"] = clause["id"]
                risk["clause_category"] = clause["category"]
                risks.append(risk)
                total_risk_score += risk["score"]
                if risk["severity"] in ["high", "critical"]:
                    high_risk_count += 1

        # Check for missing mandatory clauses
        missing_clauses = self._check_missing_clauses(full_text, jurisdiction, industry)
        risks.extend(missing_clauses)
        total_risk_score += sum(r["score"] for r in missing_clauses)

        # Calculate overall risk score (0-100)
        if len(clauses) > 0:
            average_risk = min(100, total_risk_score / len(clauses))
        else:
            average_risk = 0

        # Determine risk level
        risk_level = self._calculate_risk_level(average_risk, high_risk_count)

        return {
            "overall_risk_score": round(average_risk, 2),
            "risk_level": risk_level,
            "total_risks_found": len(risks),
            "high_risk_count": high_risk_count,
            "critical_risk_count": sum(1 for r in risks if r["severity"] == "critical"),
            "risks": risks,
            "missing_clauses": [r for r in risks if r["risk_type"] == "missing_clause"],
            "risky_clauses": [r for r in risks if r["risk_type"] == "risky_clause"]
        }

    def _analyze_clause_risk(self, clause_text: str) -> List[Dict]:
        """Analyze a single clause for risk patterns"""
        risks = []

        for risk_id, risk_config in self.risk_patterns.items():
            for pattern in risk_config["patterns"]:
                if re.search(pattern, clause_text, re.IGNORECASE):
                    risks.append({
                        "risk_type": "risky_clause",
                        "risk_id": risk_id,
                        "title": risk_config["description"],
                        "description": self._generate_risk_description(risk_id, clause_text),
                        "severity": risk_config["severity"],
                        "score": risk_config["score"],
                        "evidence": self._extract_evidence(clause_text, pattern),
                        "recommendation": self._generate_recommendation(risk_id)
                    })
                    break  # Only match once per risk type

        return risks

    def _check_missing_clauses(
        self,
        text: str,
        jurisdiction: str = None,
        industry: str = None
    ) -> List[Dict]:
        """Check for missing mandatory clauses"""
        missing = []

        for clause_id, clause_config in self.mandatory_clauses.items():
            # Check if this clause is required for the jurisdiction/industry
            if "all" not in clause_config["required_for"]:
                if jurisdiction and jurisdiction not in clause_config["required_for"]:
                    if industry and industry not in clause_config["required_for"]:
                        continue

            # Check if clause is present
            found = any(
                keyword.lower() in text.lower()
                for keyword in clause_config["keywords"]
            )

            if not found:
                missing.append({
                    "risk_type": "missing_clause",
                    "risk_id": f"missing_{clause_id}",
                    "title": f"Missing {clause_id.replace('_', ' ').title()}",
                    "description": f"The contract appears to be missing a {clause_id.replace('_', ' ')} clause.",
                    "severity": clause_config["severity"],
                    "score": clause_config["score"],
                    "evidence": None,
                    "recommendation": f"Add a comprehensive {clause_id.replace('_', ' ')} clause to address this requirement."
                })

        return missing

    def _extract_evidence(self, text: str, pattern: str) -> str:
        """Extract relevant evidence text for a risk"""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            evidence = text[start:end].strip()
            return f"...{evidence}..."
        return text[:200]

    def _generate_risk_description(self, risk_id: str, clause_text: str) -> str:
        """Generate detailed risk description"""
        descriptions = {
            "unlimited_liability": "This clause exposes the party to unlimited liability, which could result in catastrophic financial losses.",
            "auto_renewal": "This auto-renewal clause may trap parties in unwanted contract extensions if proper notice is not provided.",
            "binding_arbitration": "This clause requires binding arbitration, waiving the right to a jury trial and potentially limiting legal recourse.",
            "exclusivity": "This exclusivity provision restricts business opportunities and may limit competitive options.",
            "indemnification_broad": "This broad indemnification clause creates extensive liability for events that may be outside of reasonable control.",
            "liability_cap_low": "The liability cap may be insufficient to cover actual damages in case of breach or negligence.",
            "data_usage_broad": "This clause grants broad data usage rights that may not comply with privacy regulations.",
            "ip_assignment": "This clause assigns intellectual property rights, potentially limiting future use and commercialization.",
            "termination_difficult": "The termination provisions make it difficult or expensive to exit the contract.",
            "warranty_disclaimer": "This broad warranty disclaimer provides minimal protection against defects or failures.",
            "non_compete": "This non-compete clause restricts business activities and employment opportunities.",
            "unilateral_modification": "This allows one party to unilaterally change terms without consent or notice."
        }
        return descriptions.get(risk_id, "Potential risk identified in this clause.")

    def _generate_recommendation(self, risk_id: str) -> str:
        """Generate recommendations for mitigating risks"""
        recommendations = {
            "unlimited_liability": "Negotiate a reasonable liability cap (e.g., 2-3x annual fees) with exceptions only for gross negligence and willful misconduct.",
            "auto_renewal": "Request clear opt-out provisions with reasonable notice periods (30-60 days) and confirmation requirements.",
            "binding_arbitration": "Consider negotiating for mediation before arbitration, mutual choice of arbitrator, or retention of certain court rights.",
            "exclusivity": "Limit exclusivity scope, duration, or geography. Add performance requirements and termination rights if minimums aren't met.",
            "indemnification_broad": "Narrow indemnification to direct claims related to specific obligations. Add mutual indemnification provisions.",
            "liability_cap_low": "Negotiate higher liability caps or remove cap for specific scenarios (IP infringement, data breaches).",
            "data_usage_broad": "Restrict data usage to specified purposes. Add data protection, privacy, and security requirements.",
            "ip_assignment": "Negotiate for license instead of assignment, or limit assignment scope. Retain background IP rights.",
            "termination_difficult": "Add termination for convenience with reasonable notice. Reduce notice periods and exit penalties.",
            "warranty_disclaimer": "Add specific warranties for core functionality, fitness for purpose, and compliance with laws.",
            "non_compete": "Narrow scope, reduce duration (typically 6-12 months), limit geography, and define restricted activities precisely.",
            "unilateral_modification": "Require advance notice of changes, mutual consent for material changes, and termination rights."
        }
        return recommendations.get(risk_id, "Review and negotiate this clause with legal counsel.")

    def _calculate_risk_level(self, average_risk: float, high_risk_count: int) -> str:
        """Calculate overall risk level"""
        if average_risk >= 75 or high_risk_count >= 5:
            return "critical"
        elif average_risk >= 60 or high_risk_count >= 3:
            return "high"
        elif average_risk >= 40 or high_risk_count >= 1:
            return "medium"
        else:
            return "low"

    def compare_contract_risks(self, contract1_risks: Dict, contract2_risks: Dict) -> Dict:
        """Compare risks between two contracts"""
        return {
            "risk_score_diff": contract2_risks["overall_risk_score"] - contract1_risks["overall_risk_score"],
            "contract1_unique_risks": [
                r for r in contract1_risks["risks"]
                if not any(r2["risk_id"] == r["risk_id"] for r2 in contract2_risks["risks"])
            ],
            "contract2_unique_risks": [
                r for r in contract2_risks["risks"]
                if not any(r1["risk_id"] == r["risk_id"] for r1 in contract1_risks["risks"])
            ],
            "common_risks": [
                r for r in contract1_risks["risks"]
                if any(r2["risk_id"] == r["risk_id"] for r2 in contract2_risks["risks"])
            ]
        }
