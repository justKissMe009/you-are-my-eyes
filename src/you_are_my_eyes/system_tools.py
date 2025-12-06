"""
System tools module for accessing system-level information.

This module provides tools for accessing clipboard content and other
system-level resources.
"""

from datetime import datetime
from typing import Dict, Any
import pyperclip

from .errors import ResourceAccessError


def get_clipboard() -> Dict[str, Any]:
    """
    Get current clipboard content.
    
    Retrieves text content from the system clipboard, preserving formatting
    and whitespace. Handles empty clipboard gracefully and provides
    platform-specific error handling.
    
    Returns:
        dict: A dictionary containing:
            - content (str): The clipboard text content
            - content_type (str): Type of content (always "text" for now)
            - timestamp (str): ISO format timestamp of retrieval
            - is_empty (bool): Whether the clipboard was empty
            
    Raises:
        ResourceAccessError: If clipboard access fails due to platform issues
        
    Requirements:
        - 6.1: Retrieve current clipboard text
        - 6.2: Preserve formatting and indentation
        - 6.3: Handle empty clipboard gracefully
    """
    try:
        # Get clipboard content
        content = pyperclip.paste()
        
        # Check if clipboard is empty
        is_empty = content == "" or content is None
        
        # Ensure content is a string
        if content is None:
            content = ""
        
        return {
            "content": content,
            "content_type": "text",
            "timestamp": datetime.now().isoformat(),
            "is_empty": is_empty
        }
        
    except pyperclip.PyperclipException as e:
        # Platform-specific clipboard access error
        raise ResourceAccessError(
            message=f"Failed to access clipboard: {str(e)}",
            resource="system_clipboard",
            reason="platform_access_error",
            suggestion="Ensure clipboard access is available on your platform. "
                      "On Linux, you may need to install xclip or xsel."
        )
    except Exception as e:
        # Catch any other unexpected errors
        raise ResourceAccessError(
            message=f"Unexpected error accessing clipboard: {str(e)}",
            resource="system_clipboard",
            reason="unknown_error",
            suggestion="Check system clipboard functionality"
        )
