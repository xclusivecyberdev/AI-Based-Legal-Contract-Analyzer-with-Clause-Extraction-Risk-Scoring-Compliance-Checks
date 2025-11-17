"""
Tests for PDF Processor
"""
import pytest
from app.services.pdf_processor import PDFProcessor


@pytest.fixture
def pdf_processor():
    return PDFProcessor()


def test_extract_parties():
    """Test party extraction from contract text"""
    processor = PDFProcessor()

    text = """
    This Agreement is made between Acme Corporation, a Delaware corporation ("Company"),
    and John Doe ("Contractor").
    """

    party_a, party_b = processor.extract_parties(text)

    assert party_a is not None
    assert party_b is not None


def test_segment_document():
    """Test document segmentation"""
    processor = PDFProcessor()

    text = """
    RECITALS

    WHEREAS, the parties wish to enter into an agreement...

    DEFINITIONS

    "Confidential Information" means...

    TERMINATION

    Either party may terminate this agreement...
    """

    sections = processor.segment_document(text)

    assert "recitals" in sections
    assert "definitions" in sections
    assert "termination" in sections


def test_extract_dates():
    """Test date extraction"""
    processor = PDFProcessor()

    text = """
    This Agreement is effective as of January 1, 2024.
    The term shall expire on December 31, 2025.
    """

    dates = processor.extract_dates(text)

    assert dates is not None
    assert "effective_date" in dates
