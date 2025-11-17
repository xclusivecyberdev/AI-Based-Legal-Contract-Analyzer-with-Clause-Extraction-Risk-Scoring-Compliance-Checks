"""
AI Recommendation Engine
Suggests improved wording and alternative clauses using generative AI
"""
from typing import Dict, List, Optional
import openai
from loguru import logger
from app.core.config import settings


class RecommendationEngine:
    """Generate AI-powered recommendations for contract improvements"""

    def __init__(self):
        self.openai_api_key = settings.OPENAI_API_KEY
        if self.openai_api_key:
            openai.api_key = self.openai_api_key

        # Template prompts for different recommendation types
        self.prompts = {
            "improve_clause": """You are an expert contract attorney. Review the following clause and suggest improvements to make it more balanced, clear, and fair to both parties.

Original Clause:
{clause_text}

Clause Category: {category}
Identified Issues: {issues}

Provide:
1. Analysis of the current clause
2. Specific concerns or risks
3. Improved version of the clause
4. Explanation of changes made

Format your response as JSON with keys: analysis, concerns, improved_clause, explanation""",

            "alternative_clause": """You are an expert contract attorney. Provide an alternative version of this clause that addresses the identified risks while maintaining the core intent.

Original Clause:
{clause_text}

Clause Category: {category}
Risks Identified: {risks}

Provide an alternative clause that:
1. Maintains the original intent
2. Mitigates identified risks
3. Uses clear, unambiguous language
4. Is fair to both parties

Format your response as JSON with keys: alternative_clause, rationale, key_changes""",

            "missing_clause": """You are an expert contract attorney. Draft a clause for the following missing provision in a contract.

Missing Provision: {provision_type}
Contract Type: {contract_type}
Jurisdiction: {jurisdiction}
Industry: {industry}

Provide:
1. A well-drafted clause addressing this provision
2. Key elements included
3. Considerations for customization

Format your response as JSON with keys: clause_text, key_elements, considerations""",

            "risk_mitigation": """You are an expert contract attorney. Suggest specific language to mitigate the following risk in a contract clause.

Current Clause:
{clause_text}

Risk Identified: {risk_description}
Risk Level: {risk_level}

Provide:
1. Specific language modifications
2. Additional protective provisions
3. Negotiation talking points

Format your response as JSON with keys: modifications, protective_provisions, talking_points"""
        }

    def improve_clause(
        self,
        clause_text: str,
        category: str,
        issues: List[str] = None
    ) -> Dict:
        """
        Generate improved version of a clause

        Args:
            clause_text: Original clause text
            category: Clause category
            issues: List of identified issues

        Returns:
            Improvement recommendations
        """
        if not self.openai_api_key:
            return self._generate_fallback_improvement(clause_text, category, issues)

        try:
            prompt = self.prompts["improve_clause"].format(
                clause_text=clause_text,
                category=category,
                issues=", ".join(issues) if issues else "None specified"
            )

            response = self._call_openai(prompt)
            return response

        except Exception as e:
            logger.error(f"Error generating improvement: {e}")
            return self._generate_fallback_improvement(clause_text, category, issues)

    def generate_alternative(
        self,
        clause_text: str,
        category: str,
        risks: List[str]
    ) -> Dict:
        """Generate alternative clause addressing risks"""
        if not self.openai_api_key:
            return self._generate_fallback_alternative(clause_text, category, risks)

        try:
            prompt = self.prompts["alternative_clause"].format(
                clause_text=clause_text,
                category=category,
                risks=", ".join(risks) if risks else "None specified"
            )

            response = self._call_openai(prompt)
            return response

        except Exception as e:
            logger.error(f"Error generating alternative: {e}")
            return self._generate_fallback_alternative(clause_text, category, risks)

    def draft_missing_clause(
        self,
        provision_type: str,
        contract_type: str = "general",
        jurisdiction: str = "US",
        industry: str = "general"
    ) -> Dict:
        """Draft a missing clause"""
        if not self.openai_api_key:
            return self._generate_fallback_missing_clause(provision_type)

        try:
            prompt = self.prompts["missing_clause"].format(
                provision_type=provision_type,
                contract_type=contract_type,
                jurisdiction=jurisdiction,
                industry=industry
            )

            response = self._call_openai(prompt)
            return response

        except Exception as e:
            logger.error(f"Error drafting missing clause: {e}")
            return self._generate_fallback_missing_clause(provision_type)

    def suggest_risk_mitigation(
        self,
        clause_text: str,
        risk_description: str,
        risk_level: str
    ) -> Dict:
        """Suggest ways to mitigate identified risk"""
        if not self.openai_api_key:
            return self._generate_fallback_mitigation(risk_description, risk_level)

        try:
            prompt = self.prompts["risk_mitigation"].format(
                clause_text=clause_text,
                risk_description=risk_description,
                risk_level=risk_level
            )

            response = self._call_openai(prompt)
            return response

        except Exception as e:
            logger.error(f"Error generating risk mitigation: {e}")
            return self._generate_fallback_mitigation(risk_description, risk_level)

    def _call_openai(self, prompt: str, model: str = "gpt-4") -> Dict:
        """Call OpenAI API"""
        try:
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an expert contract attorney providing legal analysis and recommendations. Always format responses as valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )

            content = response.choices[0].message.content

            # Try to parse as JSON
            import json
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # If not valid JSON, return as text
                return {"response": content}

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

    # Fallback methods when AI is not available
    def _generate_fallback_improvement(self, clause_text: str, category: str, issues: List[str]) -> Dict:
        """Generate basic improvement suggestions without AI"""
        suggestions = {
            "payment_terms": "Consider adding specific payment schedules, late payment penalties, and dispute resolution procedures.",
            "confidentiality": "Ensure the clause specifies duration of confidentiality obligations and exceptions (e.g., legally required disclosures).",
            "termination": "Include clear grounds for termination, notice periods, and effects of termination on ongoing obligations.",
            "liability": "Consider adding reasonable liability caps with exceptions for gross negligence and willful misconduct.",
            "indemnity": "Ensure mutual indemnification provisions and clear scope of indemnifiable events."
        }

        return {
            "analysis": f"This is a {category} clause that may benefit from review.",
            "concerns": issues or ["Clause may lack specificity or balance"],
            "improved_clause": "AI recommendations not available. Please consult with legal counsel for specific improvements.",
            "explanation": suggestions.get(category, "Consider reviewing with legal counsel to ensure all necessary provisions are included and balanced.")
        }

    def _generate_fallback_alternative(self, clause_text: str, category: str, risks: List[str]) -> Dict:
        """Generate basic alternative without AI"""
        return {
            "alternative_clause": "AI-generated alternatives not available. Please consult with legal counsel.",
            "rationale": f"The original clause has been identified with the following risks: {', '.join(risks)}",
            "key_changes": ["Consult legal counsel for specific modifications", "Consider negotiating identified risk areas"]
        }

    def _generate_fallback_missing_clause(self, provision_type: str) -> Dict:
        """Generate basic missing clause template without AI"""
        templates = {
            "confidentiality": """CONFIDENTIALITY. Each party agrees to maintain in confidence all Confidential Information of the other party and to not disclose such Confidential Information to third parties without prior written consent. This obligation shall survive termination of this Agreement for a period of [X] years.""",

            "termination": """TERMINATION. Either party may terminate this Agreement upon [X] days' written notice to the other party. Upon termination, all rights and obligations shall cease except those that by their nature should survive.""",

            "governing_law": """GOVERNING LAW. This Agreement shall be governed by and construed in accordance with the laws of [Jurisdiction], without regard to its conflict of law provisions.""",

            "data_privacy": """DATA PRIVACY. The parties shall comply with all applicable data protection laws, including but not limited to GDPR and CCPA. Each party shall implement appropriate technical and organizational measures to protect personal data."""
        }

        return {
            "clause_text": templates.get(provision_type, f"[Draft {provision_type} clause - consult legal counsel]"),
            "key_elements": ["This is a basic template", "Customize for specific needs", "Review with legal counsel"],
            "considerations": ["Add specific terms relevant to your agreement", "Ensure compliance with applicable laws"]
        }

    def _generate_fallback_mitigation(self, risk_description: str, risk_level: str) -> Dict:
        """Generate basic mitigation suggestions without AI"""
        return {
            "modifications": [
                "Add specific limitations or exceptions",
                "Include mutual obligations where appropriate",
                "Define key terms clearly"
            ],
            "protective_provisions": [
                "Consider adding termination rights",
                "Include audit or verification rights",
                "Add notice requirements"
            ],
            "talking_points": [
                f"This {risk_level} risk should be addressed in negotiations",
                "Consider whether this term is market-standard",
                "Evaluate the business impact of this risk"
            ]
        }

    def batch_improve_clauses(self, clauses: List[Dict]) -> List[Dict]:
        """Generate improvements for multiple clauses"""
        results = []

        for clause in clauses:
            if clause.get("is_risky", False):
                improvement = self.improve_clause(
                    clause["content"],
                    clause["category"],
                    [clause.get("risk_explanation", "")]
                )
                results.append({
                    "clause_id": clause["id"],
                    "original": clause["content"],
                    "improvement": improvement
                })

        return results
