#!/bin/bash
# Simple script to create a test PDF using system tools

# Create a text file with content
cat > /tmp/test_document.txt << 'EOF'
YOU ARE MY EYES
Test Document for PDF Reading Demo

Page 1: Introduction

This is a test PDF document created to demonstrate the document reading
capabilities of the You Are My Eyes MCP server. This document contains
multiple pages with various types of content to test different aspects
of PDF text extraction.

The purpose of this document is to provide sample content:
  - Complete PDF text extraction from all pages
  - Page-by-page navigation and content retrieval
  - Page range filtering (extracting specific page ranges)
  - Metadata extraction (page count, document properties)
  - Text formatting and structure preservation

---

Page 2: Technical Implementation

The You Are My Eyes MCP server uses PyPDF2 for PDF text extraction.
This library provides reliable text extraction capabilities while
maintaining a small footprint and minimal dependencies.

Key Features:

Browser Tools:
  Capture screenshots, extract DOM structure, analyze accessibility
  trees, and query elements using CSS selectors.

Document Tools:
  Read PDF files with support for page range filtering. Extract text
  content while preserving structure.

Log Tools:
  Access local and remote log files. Support for filtering by pattern,
  line count, and time range.

---

Page 3: Use Cases and Applications

Corporate Development Environments:
  In restricted corporate environments where AI assistants cannot
  access internal resources directly, You Are My Eyes acts as a bridge.

UI Development and Testing:
  Developers can share browser screenshots and DOM structures with AI
  assistants to validate UI implementations and debug layout issues.

Document Analysis:
  Extract and analyze content from PDF documents without manual
  transcription. Useful for reviewing technical documentation.

Log Analysis and Debugging:
  Access application logs from local or remote servers. Filter logs
  by patterns, time ranges, or line counts to quickly identify issues.

This test document demonstrates that the PDF reading functionality can
successfully extract text from multiple pages and handle various content.
EOF

# Try to convert to PDF using available tools
if command -v cupsfilter &> /dev/null; then
    cupsfilter /tmp/test_document.txt > examples/test_document.pdf 2>/dev/null
    echo "✓ PDF created using cupsfilter"
elif command -v enscript &> /dev/null && command -v ps2pdf &> /dev/null; then
    enscript -B -o /tmp/test_document.ps /tmp/test_document.txt 2>/dev/null
    ps2pdf /tmp/test_document.ps examples/test_document.pdf 2>/dev/null
    rm /tmp/test_document.ps
    echo "✓ PDF created using enscript + ps2pdf"
else
    echo "⚠ No PDF conversion tool found. Please install one of:"
    echo "  - cupsfilter (usually pre-installed on macOS)"
    echo "  - enscript + ps2pdf (brew install enscript ghostscript)"
    echo ""
    echo "Or manually create a PDF from /tmp/test_document.txt"
    exit 1
fi

# Check if PDF was created
if [ -f "examples/test_document.pdf" ]; then
    size=$(wc -c < examples/test_document.pdf)
    echo "  Size: $size bytes"
else
    echo "✗ Failed to create PDF"
    exit 1
fi
