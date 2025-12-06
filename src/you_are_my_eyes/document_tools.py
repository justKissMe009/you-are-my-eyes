"""
Document processing tools for you-are-my-eyes MCP server.

This module provides document reading capabilities, primarily for PDF files,
including text extraction and metadata retrieval.
"""

import logging
import os
from typing import Optional, Dict, Any, Tuple

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

from .errors import InvalidInputError, ResourceAccessError, ProcessingError
from .models import DocumentContent


logger = logging.getLogger(__name__)


def read_pdf(
    file_path: str,
    start_page: int = 1,
    end_page: Optional[int] = None
) -> Dict[str, Any]:
    """
    Extract text content from PDF file with optional page range filtering.
    
    Args:
        file_path: Path to the PDF file
        start_page: Starting page number (1-indexed, default: 1)
        end_page: Ending page number (inclusive, default: None = all pages)
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - content: Extracted text content
            - pages: Total number of pages in PDF
            - file_path: Path to the PDF file
            - extracted_pages: Tuple of (start_page, end_page) that were extracted
            - metadata: Additional document metadata
            
    Raises:
        InvalidInputError: If file path is invalid or page range is invalid
        ResourceAccessError: If file cannot be accessed
        ProcessingError: If PDF parsing fails
    """
    try:
        # Validate file path
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise ResourceAccessError(
                "PDF file not found",
                resource=file_path,
                reason="File does not exist",
                suggestion="Verify the file path is correct"
            )
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            raise ResourceAccessError(
                "PDF file is not readable",
                resource=file_path,
                reason="Permission denied",
                suggestion="Check file permissions"
            )
        
        logger.info(f"Reading PDF: {file_path}")
        
        # Check file size and warn for large files
        file_size = os.path.getsize(file_path)
        size_mb = file_size / (1024 * 1024)
        
        # For files larger than 10MB, suggest using page ranges
        if size_mb > 10 and end_page is None:
            logger.warning(f"Large PDF detected ({size_mb:.1f}MB). Consider using page ranges for better performance.")
            return {
                "success": False,
                "error": {
                    "type": "ProcessingError",
                    "message": f"PDF file is large ({size_mb:.1f}MB). For better performance, please specify a page range.",
                    "details": {
                        "file_size_mb": round(size_mb, 1),
                        "suggestion": "Use start_page and end_page parameters to read specific pages (e.g., pages 1-10)",
                        "example": f"Try reading pages 1-10 first to see the content structure"
                    }
                }
            }
        
        # Open and read PDF
        try:
            reader = PdfReader(file_path)
        except PdfReadError as e:
            raise ProcessingError(
                "Failed to parse PDF file",
                operation="pdf_parsing",
                cause=str(e),
                suggestion="Ensure the file is a valid PDF"
            )
        except Exception as e:
            raise ProcessingError(
                "Failed to open PDF file",
                operation="pdf_opening",
                cause=str(e),
                suggestion="Ensure the file is not corrupted"
            )
        
        total_pages = len(reader.pages)
        
        # Validate page range
        if start_page < 1:
            raise InvalidInputError(
                "Start page must be >= 1",
                parameter="start_page",
                value=start_page,
                suggestion="Page numbers are 1-indexed"
            )
        
        if start_page > total_pages:
            raise InvalidInputError(
                f"Start page {start_page} exceeds total pages {total_pages}",
                parameter="start_page",
                value=start_page,
                suggestion=f"Choose a page number between 1 and {total_pages}"
            )
        
        # Set end_page to total_pages if not specified
        if end_page is None:
            end_page = total_pages
        
        if end_page < start_page:
            raise InvalidInputError(
                "End page must be >= start page",
                parameter="end_page",
                value=end_page,
                suggestion=f"End page should be >= {start_page}"
            )
        
        if end_page > total_pages:
            raise InvalidInputError(
                f"End page {end_page} exceeds total pages {total_pages}",
                parameter="end_page",
                value=end_page,
                suggestion=f"Choose a page number between {start_page} and {total_pages}"
            )
        
        logger.info(f"Extracting pages {start_page} to {end_page} from {total_pages} total pages")
        
        # Extract text from specified page range
        # Convert to 0-indexed for PyPDF2
        extracted_text = []
        for page_num in range(start_page - 1, end_page):
            try:
                page = reader.pages[page_num]
                text = page.extract_text()
                if text:
                    extracted_text.append(text)
            except Exception as e:
                logger.warning(f"Failed to extract text from page {page_num + 1}: {e}")
                # Continue with other pages even if one fails
                continue
        
        content = "\n\n".join(extracted_text)
        
        # Extract metadata
        metadata = {}
        if reader.metadata:
            try:
                metadata = {
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                    "creator": reader.metadata.get("/Creator", ""),
                    "producer": reader.metadata.get("/Producer", ""),
                }
                # Remove empty values
                metadata = {k: v for k, v in metadata.items() if v}
            except Exception as e:
                logger.warning(f"Failed to extract metadata: {e}")
        
        logger.info(f"Successfully extracted {len(content)} characters from PDF")
        
        return {
            "success": True,
            "content": content,
            "pages": total_pages,
            "file_path": file_path,
            "extracted_pages": (start_page, end_page),
            "metadata": metadata
        }
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"PDF reading failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error reading PDF: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while reading PDF",
            operation="pdf_reading",
            cause=str(e),
            suggestion="Check the PDF file and try again"
        )
        return error.to_response()


def get_pdf_info(file_path: str) -> Dict[str, Any]:
    """
    Extract metadata and information from PDF file without reading content.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - page_count: Total number of pages
            - file_path: Path to the PDF file
            - metadata: Document metadata (title, author, etc.)
            - file_size: File size in bytes
            
    Raises:
        InvalidInputError: If file path is invalid
        ResourceAccessError: If file cannot be accessed
        ProcessingError: If PDF parsing fails
    """
    try:
        # Validate file path
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise ResourceAccessError(
                "PDF file not found",
                resource=file_path,
                reason="File does not exist",
                suggestion="Verify the file path is correct"
            )
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            raise ResourceAccessError(
                "PDF file is not readable",
                resource=file_path,
                reason="Permission denied",
                suggestion="Check file permissions"
            )
        
        logger.info(f"Getting PDF info: {file_path}")
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Open and read PDF
        try:
            reader = PdfReader(file_path)
        except PdfReadError as e:
            raise ProcessingError(
                "Failed to parse PDF file",
                operation="pdf_parsing",
                cause=str(e),
                suggestion="Ensure the file is a valid PDF"
            )
        except Exception as e:
            raise ProcessingError(
                "Failed to open PDF file",
                operation="pdf_opening",
                cause=str(e),
                suggestion="Ensure the file is not corrupted"
            )
        
        page_count = len(reader.pages)
        
        # Extract metadata
        metadata = {}
        if reader.metadata:
            try:
                metadata = {
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                    "creator": reader.metadata.get("/Creator", ""),
                    "producer": reader.metadata.get("/Producer", ""),
                    "creation_date": str(reader.metadata.get("/CreationDate", "")),
                    "modification_date": str(reader.metadata.get("/ModDate", "")),
                }
                # Remove empty values
                metadata = {k: v for k, v in metadata.items() if v}
            except Exception as e:
                logger.warning(f"Failed to extract metadata: {e}")
        
        logger.info(f"PDF info retrieved: {page_count} pages, {file_size} bytes")
        
        return {
            "success": True,
            "page_count": page_count,
            "file_path": file_path,
            "metadata": metadata,
            "file_size": file_size
        }
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"PDF info retrieval failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error getting PDF info: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while getting PDF info",
            operation="pdf_info",
            cause=str(e),
            suggestion="Check the PDF file and try again"
        )
        return error.to_response()
