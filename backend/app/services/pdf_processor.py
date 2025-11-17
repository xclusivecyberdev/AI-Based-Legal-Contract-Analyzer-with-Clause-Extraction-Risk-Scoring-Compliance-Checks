"""
PDF Processing and OCR Service
Handles PDF ingestion, text extraction, and OCR for scanned documents
"""
import fitz  # PyMuPDF
import pdfplumber
from PIL import Image
import pytesseract
from typing import Dict, List, Optional, Tuple
import io
import re
from loguru import logger


class PDFProcessor:
    """Process PDF documents with OCR support"""

    def __init__(self, tesseract_path: Optional[str] = None):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path

    def extract_text(self, pdf_path: str, use_ocr: bool = False) -> Dict:
        """
        Extract text from PDF with optional OCR

        Args:
            pdf_path: Path to PDF file
            use_ocr: Force OCR even if text is extractable

        Returns:
            Dict with extracted text, metadata, and page information
        """
        logger.info(f"Processing PDF: {pdf_path}")

        # Try extracting text directly first
        text_data = self._extract_text_direct(pdf_path)

        # Check if OCR is needed
        needs_ocr = use_ocr or self._is_scanned(text_data)

        if needs_ocr:
            logger.info("Performing OCR on scanned document")
            text_data = self._extract_text_ocr(pdf_path)

        # Extract metadata
        metadata = self._extract_metadata(pdf_path)

        return {
            "text": text_data["full_text"],
            "pages": text_data["pages"],
            "metadata": metadata,
            "ocr_performed": needs_ocr,
            "page_count": len(text_data["pages"])
        }

    def _extract_text_direct(self, pdf_path: str) -> Dict:
        """Extract text directly from PDF using pdfplumber"""
        pages_data = []
        full_text = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""
                    pages_data.append({
                        "page_number": page_num,
                        "text": text,
                        "char_count": len(text)
                    })
                    full_text.append(text)

            return {
                "full_text": "\n\n".join(full_text),
                "pages": pages_data
            }
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            raise

    def _extract_text_ocr(self, pdf_path: str) -> Dict:
        """Extract text using OCR from scanned PDF"""
        pages_data = []
        full_text = []

        try:
            doc = fitz.open(pdf_path)

            for page_num in range(len(doc)):
                page = doc[page_num]

                # Convert page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better quality
                img_data = pix.tobytes("png")
                image = Image.open(io.BytesIO(img_data))

                # Perform OCR
                text = pytesseract.image_to_string(image, lang='eng')

                pages_data.append({
                    "page_number": page_num + 1,
                    "text": text,
                    "char_count": len(text)
                })
                full_text.append(text)

            doc.close()

            return {
                "full_text": "\n\n".join(full_text),
                "pages": pages_data
            }
        except Exception as e:
            logger.error(f"Error performing OCR: {e}")
            raise

    def _is_scanned(self, text_data: Dict) -> bool:
        """
        Determine if document is scanned (no extractable text)

        Returns True if average characters per page is less than 100
        """
        if not text_data["pages"]:
            return True

        avg_chars = sum(p["char_count"] for p in text_data["pages"]) / len(text_data["pages"])
        return avg_chars < 100

    def _extract_metadata(self, pdf_path: str) -> Dict:
        """Extract PDF metadata"""
        try:
            doc = fitz.open(pdf_path)
            metadata = doc.metadata

            result = {
                "title": metadata.get("title", ""),
                "author": metadata.get("author", ""),
                "subject": metadata.get("subject", ""),
                "creator": metadata.get("creator", ""),
                "producer": metadata.get("producer", ""),
                "creation_date": metadata.get("creationDate", ""),
                "modification_date": metadata.get("modDate", ""),
                "page_count": len(doc)
            }

            doc.close()
            return result
        except Exception as e:
            logger.error(f"Error extracting metadata: {e}")
            return {}

    def segment_document(self, text: str) -> Dict[str, List[Dict]]:
        """
        Segment document into sections

        Identifies: Recitals, Definitions, Terms, Representations,
        Warranties, Indemnity, Termination, Confidentiality, Liability, etc.
        """
        sections = {
            "recitals": [],
            "definitions": [],
            "terms": [],
            "representations": [],
            "warranties": [],
            "indemnity": [],
            "termination": [],
            "confidentiality": [],
            "liability": [],
            "governing_law": [],
            "dispute_resolution": [],
            "miscellaneous": [],
            "signatures": []
        }

        # Common section headers patterns
        section_patterns = {
            "recitals": r"(?i)(RECITALS?|WHEREAS|BACKGROUND)",
            "definitions": r"(?i)(DEFINITIONS?|DEFINED TERMS)",
            "representations": r"(?i)(REPRESENTATIONS?|REPS)",
            "warranties": r"(?i)(WARRANTIES|WARRANTS)",
            "indemnity": r"(?i)(INDEMNIT(Y|ICATION)|HOLD HARMLESS)",
            "termination": r"(?i)(TERMINATION|TERM AND TERMINATION|DURATION)",
            "confidentiality": r"(?i)(CONFIDENTIAL|NON-DISCLOSURE|NDA)",
            "liability": r"(?i)(LIABILITY|LIMITATION OF LIABILITY|DAMAGES)",
            "governing_law": r"(?i)(GOVERNING LAW|CHOICE OF LAW|JURISDICTION)",
            "dispute_resolution": r"(?i)(DISPUTE RESOLUTION|ARBITRATION|MEDIATION)",
        }

        # Split text into paragraphs
        paragraphs = re.split(r'\n\s*\n', text)

        current_section = "miscellaneous"
        section_content = []

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # Check if this paragraph is a section header
            matched = False
            for section_type, pattern in section_patterns.items():
                if re.match(pattern, para) and len(para) < 200:
                    # Save previous section
                    if section_content:
                        sections[current_section].append({
                            "content": "\n\n".join(section_content),
                            "word_count": sum(len(c.split()) for c in section_content)
                        })
                        section_content = []

                    current_section = section_type
                    matched = True
                    break

            if not matched:
                section_content.append(para)

        # Save last section
        if section_content:
            sections[current_section].append({
                "content": "\n\n".join(section_content),
                "word_count": sum(len(c.split()) for c in section_content)
            })

        return sections

    def extract_parties(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Extract contracting parties from document"""
        # Common patterns for party identification
        patterns = [
            r"between\s+([A-Z][A-Za-z\s&,.]+?)(?:\s+\(|,\s+a\s+|\s+and\s+).*?and\s+([A-Z][A-Za-z\s&,.]+?)(?:\s+\(|,\s+a\s+)",
            r"This\s+Agreement.*?by and between\s+([A-Z][A-Za-z\s&,.]+?)\s+\(.*?\)\s+and\s+([A-Z][A-Za-z\s&,.]+?)\s+\(",
            r"Party A[:\s]+([A-Z][A-Za-z\s&,.]+?)[\n\r]+Party B[:\s]+([A-Z][A-Za-z\s&,.]+?)[\n\r]"
        ]

        for pattern in patterns:
            match = re.search(pattern, text[:2000], re.IGNORECASE | re.DOTALL)
            if match:
                party_a = match.group(1).strip()
                party_b = match.group(2).strip()
                return party_a, party_b

        return None, None

    def extract_dates(self, text: str) -> Dict[str, Optional[str]]:
        """Extract key dates from contract"""
        dates = {
            "effective_date": None,
            "expiration_date": None,
            "execution_date": None
        }

        # Effective date patterns
        effective_patterns = [
            r"Effective Date[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"effective as of\s+(\w+\s+\d{1,2},\s+\d{4})",
        ]

        # Expiration/Term patterns
        expiration_patterns = [
            r"(?:expires?|expiration date)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"term of\s+(\d+)\s+(years?|months?)",
        ]

        for pattern in effective_patterns:
            match = re.search(pattern, text[:3000], re.IGNORECASE)
            if match:
                dates["effective_date"] = match.group(1)
                break

        for pattern in expiration_patterns:
            match = re.search(pattern, text[:3000], re.IGNORECASE)
            if match:
                dates["expiration_date"] = match.group(1)
                break

        return dates
