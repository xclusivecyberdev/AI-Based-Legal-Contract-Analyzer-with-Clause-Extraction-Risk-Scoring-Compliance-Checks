"""
Clause Extraction Service using LegalBERT and NLP
Extracts and classifies legal clauses from contract text
"""
from transformers import AutoTokenizer, AutoModel, pipeline
import torch
import spacy
from typing import List, Dict, Tuple
import re
from loguru import logger
import numpy as np


class ClauseExtractor:
    """Extract and classify legal clauses using LegalBERT"""

    def __init__(self, model_name: str = "nlpaueb/legal-bert-base-uncased"):
        logger.info("Initializing ClauseExtractor with LegalBERT")

        try:
            # Load LegalBERT tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModel.from_pretrained(model_name)
            self.model.eval()

            # Load spaCy for entity extraction
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model not found, downloading...")
                import subprocess
                subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
                self.nlp = spacy.load("en_core_web_sm")

            # Clause classification categories
            self.clause_categories = {
                "payment_terms": ["payment", "fee", "cost", "price", "invoice", "billing"],
                "governing_law": ["governing law", "jurisdiction", "venue", "forum"],
                "intellectual_property": ["intellectual property", "ip", "patent", "copyright", "trademark"],
                "confidentiality": ["confidential", "non-disclosure", "proprietary", "secret"],
                "warranty": ["warranty", "warranties", "represent", "guarantee"],
                "non_compete": ["non-compete", "non compete", "covenant not to compete"],
                "termination": ["termination", "terminate", "cancel", "end"],
                "indemnity": ["indemnify", "indemnification", "hold harmless"],
                "liability": ["liability", "liable", "damages", "loss"],
                "force_majeure": ["force majeure", "act of god", "unforeseen"],
                "arbitration": ["arbitration", "arbitrate", "dispute resolution"],
                "data_privacy": ["data privacy", "gdpr", "personal data", "privacy"],
                "service_level": ["sla", "service level", "uptime", "availability"],
                "auto_renewal": ["auto-renewal", "automatic renewal", "renew automatically"],
                "exclusivity": ["exclusive", "exclusivity", "sole"]
            }

            logger.info("ClauseExtractor initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing ClauseExtractor: {e}")
            raise

    def extract_clauses(self, text: str, sections: Dict = None) -> List[Dict]:
        """
        Extract clauses from contract text

        Args:
            text: Full contract text
            sections: Pre-segmented sections (optional)

        Returns:
            List of extracted clauses with metadata
        """
        logger.info("Extracting clauses from contract")

        # Split text into potential clauses (paragraphs or numbered sections)
        raw_clauses = self._split_into_clauses(text)

        # Process each clause
        clauses = []
        for idx, clause_text in enumerate(raw_clauses):
            if len(clause_text.split()) < 10:  # Skip very short clauses
                continue

            # Classify clause
            category, confidence = self._classify_clause(clause_text)

            # Extract entities and obligations
            entities = self._extract_entities(clause_text)
            obligations = self._extract_obligations(clause_text)
            deadlines = self._extract_deadlines(clause_text)

            # Calculate sentiment
            sentiment = self._analyze_sentiment(clause_text)

            clause_data = {
                "id": idx,
                "content": clause_text,
                "category": category,
                "confidence": confidence,
                "entities": entities,
                "obligations": obligations,
                "deadlines": deadlines,
                "sentiment": sentiment,
                "word_count": len(clause_text.split())
            }

            clauses.append(clause_data)

        logger.info(f"Extracted {len(clauses)} clauses")
        return clauses

    def _split_into_clauses(self, text: str) -> List[str]:
        """Split text into individual clauses"""
        # Try to identify numbered/lettered sections first
        numbered_pattern = r'(?:^|\n)\s*(\d+\.|\([a-z]\)|\([0-9]+\))'
        splits = re.split(numbered_pattern, text)

        clauses = []
        current_clause = ""

        for part in splits:
            if re.match(numbered_pattern, part):
                if current_clause.strip():
                    clauses.append(current_clause.strip())
                current_clause = part
            else:
                current_clause += part

        if current_clause.strip():
            clauses.append(current_clause.strip())

        # If no numbered sections, split by paragraphs
        if len(clauses) <= 1:
            clauses = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]

        return clauses

    def _classify_clause(self, clause_text: str) -> Tuple[str, float]:
        """
        Classify clause into a category using keyword matching and embeddings

        Returns:
            (category, confidence_score)
        """
        clause_lower = clause_text.lower()

        # Keyword-based classification
        category_scores = {}
        for category, keywords in self.clause_categories.items():
            score = sum(1 for keyword in keywords if keyword in clause_lower)
            if score > 0:
                category_scores[category] = score

        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            # Normalize confidence score
            max_score = max(category_scores.values())
            confidence = min(0.5 + (max_score * 0.1), 1.0)
            return best_category, confidence

        return "other", 0.3

    def _extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities using spaCy"""
        doc = self.nlp(text[:1000])  # Limit length for performance

        entities = []
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            })

        return entities

    def _extract_obligations(self, text: str) -> List[str]:
        """Extract obligations from clause text"""
        obligations = []

        # Obligation patterns
        patterns = [
            r"(?:shall|must|will|agrees? to|obligated to|required to)\s+([^.;]+)",
            r"(?:Party|Company|Client|Vendor)\s+(?:shall|must|will)\s+([^.;]+)",
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                obligation = match.group(1).strip()
                if len(obligation) > 10 and len(obligation) < 200:
                    obligations.append(obligation)

        return obligations[:5]  # Limit to top 5

    def _extract_deadlines(self, text: str) -> List[Dict]:
        """Extract deadlines and time-sensitive terms"""
        deadlines = []

        # Deadline patterns
        patterns = [
            r"within\s+(\d+)\s+(days?|weeks?|months?|years?)",
            r"no later than\s+(\d+)\s+(days?|weeks?|months?)",
            r"(?:by|before)\s+(\w+\s+\d{1,2},\s+\d{4})",
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                deadlines.append({
                    "text": match.group(0),
                    "context": text[max(0, match.start()-50):min(len(text), match.end()+50)]
                })

        return deadlines[:5]  # Limit to top 5

    def _analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of clause text

        Returns score from -1 (negative) to 1 (positive)
        """
        # Simple sentiment based on positive/negative keywords
        positive_words = ["benefit", "rights", "protection", "guarantee", "favorable"]
        negative_words = ["liability", "penalty", "breach", "damages", "terminate", "forfeit"]

        text_lower = text.lower()
        pos_score = sum(1 for word in positive_words if word in text_lower)
        neg_score = sum(1 for word in negative_words if word in text_lower)

        if pos_score + neg_score == 0:
            return 0.0

        return (pos_score - neg_score) / (pos_score + neg_score)

    def get_clause_embeddings(self, clause_text: str) -> np.ndarray:
        """
        Generate embeddings for a clause using LegalBERT

        Returns:
            Embedding vector (numpy array)
        """
        # Tokenize and encode
        inputs = self.tokenizer(
            clause_text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True
        )

        # Get embeddings
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use CLS token embedding
            embeddings = outputs.last_hidden_state[:, 0, :].numpy()

        return embeddings[0]

    def compare_clauses(self, clause1: str, clause2: str) -> float:
        """
        Calculate semantic similarity between two clauses

        Returns:
            Similarity score (0-1)
        """
        emb1 = self.get_clause_embeddings(clause1)
        emb2 = self.get_clause_embeddings(clause2)

        # Cosine similarity
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

        return float(similarity)
