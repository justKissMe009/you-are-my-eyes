"""
Script to generate a test PDF file for document tools demo.

This script creates a simple PDF with multiple pages containing
sample text that can be used to test PDF reading functionality.
"""

from pathlib import Path
from PyPDF2 import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io


def create_test_pdf():
    """Create a test PDF with sample content using reportlab."""
    output_path = Path(__file__).parent / "test_document.pdf"
    
    # Create a PDF writer
    writer = PdfWriter()
    
    # Page 1
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica-Bold", 24)
    can.drawCentredString(300, 750, "You Are My Eyes")
    can.setFont("Helvetica-Bold", 16)
    can.drawCentredString(300, 720, "Test Document for PDF Reading Demo")
    
    can.setFont("Helvetica", 12)
    y = 680
    text_lines = [
        "This is a test PDF document created to demonstrate the document reading",
        "capabilities of the You Are My Eyes MCP server. This document contains",
        "multiple pages with various types of content to test different aspects",
        "of PDF text extraction.",
        "",
        "The purpose of this document is to provide sample content:",
        "  - Complete PDF text extraction from all pages",
        "  - Page-by-page navigation and content retrieval",
        "  - Page range filtering (extracting specific page ranges)",
        "  - Metadata extraction (page count, document properties)",
        "  - Text formatting and structure preservation",
    ]
    for line in text_lines:
        can.drawString(50, y, line)
        y -= 20
    
    can.showPage()
    
    # Page 2
    can.setFont("Helvetica-Bold", 16)
    can.drawString(50, 750, "Technical Implementation")
    
    can.setFont("Helvetica", 12)
    y = 720
    text_lines = [
        "The You Are My Eyes MCP server uses PyPDF2 for PDF text extraction.",
        "This library provides reliable text extraction capabilities while",
        "maintaining a small footprint and minimal dependencies.",
        "",
        "Key Features:",
        "",
        "Browser Tools:",
        "  Capture screenshots, extract DOM structure, analyze accessibility",
        "  trees, and query elements using CSS selectors.",
        "",
        "Document Tools:",
        "  Read PDF files with support for page range filtering. Extract text",
        "  content while preserving structure.",
        "",
        "Log Tools:",
        "  Access local and remote log files. Support for filtering by pattern,",
        "  line count, and time range.",
    ]
    for line in text_lines:
        can.drawString(50, y, line)
        y -= 20
    
    can.showPage()
    
    # Page 3
    can.setFont("Helvetica-Bold", 16)
    can.drawString(50, 750, "Use Cases and Applications")
    
    can.setFont("Helvetica", 12)
    y = 720
    text_lines = [
        "Corporate Development Environments:",
        "  In restricted corporate environments where AI assistants cannot",
        "  access internal resources directly, You Are My Eyes acts as a bridge.",
        "",
        "UI Development and Testing:",
        "  Developers can share browser screenshots and DOM structures with AI",
        "  assistants to validate UI implementations and debug layout issues.",
        "",
        "Document Analysis:",
        "  Extract and analyze content from PDF documents without manual",
        "  transcription. Useful for reviewing technical documentation.",
        "",
        "Log Analysis and Debugging:",
        "  Access application logs from local or remote servers. Filter logs",
        "  by patterns, time ranges, or line counts to quickly identify issues.",
        "",
        "This test document demonstrates that the PDF reading functionality can",
        "successfully extract text from multiple pages and handle various content.",
    ]
    for line in text_lines:
        can.drawString(50, y, line)
        y -= 20
    
    can.save()
    
    # Move to the beginning of the BytesIO buffer
    packet.seek(0)
    
    # Read the PDF from the buffer
    reader = PdfReader(packet)
    for page in reader.pages:
        writer.add_page(page)
    
    # Write to file
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
    
    print(f"✓ Test PDF created: {output_path}")
    print(f"  Pages: {len(writer.pages)}")
    print(f"  Size: {output_path.stat().st_size} bytes")


if __name__ == "__main__":
    try:
        create_test_pdf()
    except Exception as e:
        print(f"Error creating PDF: {e}")
        print("\nMake sure PyPDF2 and reportlab are installed:")
        print("  pip install PyPDF2 reportlab")
