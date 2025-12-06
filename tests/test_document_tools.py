"""
Tests for document tools module.
"""

import os
import tempfile
import pytest
from PyPDF2 import PdfWriter, PdfReader
from PyPDF2.generic import TextStringObject

from src.you_are_my_eyes.document_tools import read_pdf, get_pdf_info


@pytest.fixture
def sample_pdf():
    """Create a temporary PDF file for testing."""
    # Create a temporary file
    fd, path = tempfile.mkstemp(suffix='.pdf')
    os.close(fd)
    
    # Create a simple PDF with PyPDF2
    # We'll use an existing minimal PDF structure
    writer = PdfWriter()
    
    # Add 3 blank pages
    for i in range(3):
        writer.add_blank_page(width=612, height=792)
    
    # Write to file
    with open(path, 'wb') as f:
        writer.write(f)
    
    yield path
    
    # Cleanup
    try:
        os.unlink(path)
    except:
        pass


def test_document_tools_import():
    """Test that document tools can be imported successfully."""
    assert read_pdf is not None
    assert get_pdf_info is not None


def test_read_pdf_all_pages(sample_pdf):
    """Test reading all pages from a PDF."""
    result = read_pdf(sample_pdf)
    
    assert result["success"] is True
    assert "content" in result
    assert "pages" in result
    assert result["pages"] == 3
    assert result["extracted_pages"] == (1, 3)
    assert result["file_path"] == sample_pdf


def test_read_pdf_single_page(sample_pdf):
    """Test reading a single page from a PDF."""
    result = read_pdf(sample_pdf, start_page=2, end_page=2)
    
    assert result["success"] is True
    assert "content" in result
    assert result["extracted_pages"] == (2, 2)
    assert result["pages"] == 3


def test_read_pdf_page_range(sample_pdf):
    """Test reading a page range from a PDF."""
    result = read_pdf(sample_pdf, start_page=1, end_page=2)
    
    assert result["success"] is True
    assert "content" in result
    assert result["extracted_pages"] == (1, 2)
    assert result["pages"] == 3


def test_read_pdf_invalid_file_path():
    """Test that invalid file path is rejected."""
    result = read_pdf("/nonexistent/file.pdf")
    
    assert result["success"] is False
    assert result["error"]["type"] == "ResourceAccessError"


def test_read_pdf_empty_path():
    """Test that empty file path is rejected."""
    result = read_pdf("")
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


def test_read_pdf_invalid_start_page(sample_pdf):
    """Test that invalid start page is rejected."""
    result = read_pdf(sample_pdf, start_page=0)
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


def test_read_pdf_start_page_exceeds_total(sample_pdf):
    """Test that start page exceeding total pages is rejected."""
    result = read_pdf(sample_pdf, start_page=10)
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


def test_read_pdf_end_before_start(sample_pdf):
    """Test that end page before start page is rejected."""
    result = read_pdf(sample_pdf, start_page=3, end_page=1)
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


def test_read_pdf_end_page_exceeds_total(sample_pdf):
    """Test that end page exceeding total pages is rejected."""
    result = read_pdf(sample_pdf, start_page=1, end_page=10)
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


def test_get_pdf_info(sample_pdf):
    """Test getting PDF metadata and info."""
    result = get_pdf_info(sample_pdf)
    
    assert result["success"] is True
    assert "page_count" in result
    assert result["page_count"] == 3
    assert "file_path" in result
    assert result["file_path"] == sample_pdf
    assert "file_size" in result
    assert result["file_size"] > 0
    assert "metadata" in result


def test_get_pdf_info_invalid_file():
    """Test that get_pdf_info rejects invalid file path."""
    result = get_pdf_info("/nonexistent/file.pdf")
    
    assert result["success"] is False
    assert result["error"]["type"] == "ResourceAccessError"


def test_get_pdf_info_empty_path():
    """Test that get_pdf_info rejects empty file path."""
    result = get_pdf_info("")
    
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"
