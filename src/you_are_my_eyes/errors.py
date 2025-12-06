"""
Error handling utilities for you-are-my-eyes MCP server.

This module defines custom error classes and error response formatting.
"""

from typing import Any, Dict, Optional


class MCPError(Exception):
    """Base exception class for MCP server errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        """
        Initialize MCP error.
        
        Args:
            message: Human-readable error message
            details: Optional dictionary with additional error context
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def to_response(self) -> Dict[str, Any]:
        """
        Convert error to MCP error response format.
        
        Returns:
            Dictionary with success=False and error details
        """
        return {
            "success": False,
            "error": {
                "type": self.__class__.__name__,
                "message": self.message,
                "details": self.details
            }
        }


class InvalidInputError(MCPError):
    """
    Raised when tool receives invalid input parameters.
    
    Examples:
        - Invalid file paths
        - Malformed URLs
        - Invalid CSS selectors
        - Invalid page ranges
    """
    
    def __init__(
        self,
        message: str,
        parameter: Optional[str] = None,
        value: Any = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize invalid input error.
        
        Args:
            message: Error message
            parameter: Name of the invalid parameter
            value: The invalid value provided
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if parameter:
            details["parameter"] = parameter
        if value is not None:
            details["value"] = str(value)
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class ResourceAccessError(MCPError):
    """
    Raised when unable to access a required resource.
    
    Examples:
        - File not found
        - Permission denied
        - Network timeouts
        - SSH connection failures
    """
    
    def __init__(
        self,
        message: str,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize resource access error.
        
        Args:
            message: Error message
            resource: The resource that couldn't be accessed
            reason: Reason for the access failure
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if resource:
            details["resource"] = resource
        if reason:
            details["reason"] = reason
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class ProcessingError(MCPError):
    """
    Raised when an error occurs during data processing.
    
    Examples:
        - PDF parsing failures
        - Browser automation failures
        - Screenshot capture failures
        - Log parsing errors
    """
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        cause: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize processing error.
        
        Args:
            message: Error message
            operation: The operation that failed
            cause: Root cause of the failure
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if operation:
            details["operation"] = operation
        if cause:
            details["cause"] = cause
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


def format_error_response(
    error_type: str,
    message: str,
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Format an error response in the standard MCP format.
    
    Args:
        error_type: Type of error (e.g., "InvalidInputError")
        message: Human-readable error message
        details: Optional additional error details
    
    Returns:
        Dictionary with success=False and error information
    """
    return {
        "success": False,
        "error": {
            "type": error_type,
            "message": message,
            "details": details or {}
        }
    }


class FormInteractionError(MCPError):
    """
    Raised when form interaction operations fail.
    
    Examples:
        - Field not found or not fillable
        - Invalid input type for field
        - Field disabled or readonly
        - Form submission failures
    """
    
    def __init__(
        self,
        message: str,
        selector: Optional[str] = None,
        field_type: Optional[str] = None,
        page_url: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize form interaction error.
        
        Args:
            message: Error message
            selector: CSS selector that failed
            field_type: Type of form field
            page_url: URL of the page where error occurred
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if selector:
            details["selector"] = selector
        if field_type:
            details["field_type"] = field_type
        if page_url:
            details["page_url"] = page_url
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class ElementInteractionError(MCPError):
    """
    Raised when element interaction operations fail.
    
    Examples:
        - Element not clickable or not found
        - Element obscured by other elements
        - Navigation timeout after click
        - Hover target not responsive
    """
    
    def __init__(
        self,
        message: str,
        selector: Optional[str] = None,
        element_type: Optional[str] = None,
        element_state: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize element interaction error.
        
        Args:
            message: Error message
            selector: CSS selector that failed
            element_type: Type of element
            element_state: Current state of the element
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if selector:
            details["selector"] = selector
        if element_type:
            details["element_type"] = element_type
        if element_state:
            details["element_state"] = element_state
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class NavigationError(MCPError):
    """
    Raised when browser navigation operations fail.
    
    Examples:
        - History navigation unavailable
        - Page load timeout
        - Network connectivity issues
        - Invalid page state
    """
    
    def __init__(
        self,
        message: str,
        navigation_type: Optional[str] = None,
        current_url: Optional[str] = None,
        target_url: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize navigation error.
        
        Args:
            message: Error message
            navigation_type: Type of navigation attempted
            current_url: Current page URL
            target_url: Target URL if applicable
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if navigation_type:
            details["navigation_type"] = navigation_type
        if current_url:
            details["current_url"] = current_url
        if target_url:
            details["target_url"] = target_url
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class FileUploadError(MCPError):
    """
    Raised when file upload operations fail.
    
    Examples:
        - File not found or not accessible
        - File too large or wrong type
        - File input not found
        - Upload process failures
    """
    
    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        file_size: Optional[int] = None,
        file_type: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize file upload error.
        
        Args:
            message: Error message
            file_path: Path to the file
            file_size: Size of the file in bytes
            file_type: MIME type of the file
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if file_path:
            details["file_path"] = file_path
        if file_size is not None:
            details["file_size"] = file_size
        if file_type:
            details["file_type"] = file_type
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class TimingError(MCPError):
    """
    Raised when timing and synchronization operations fail.
    
    Examples:
        - Element wait timeout
        - Animation not completing
        - Page not ready for interaction
        - Race conditions in dynamic content
    """
    
    def __init__(
        self,
        message: str,
        timeout_duration: Optional[int] = None,
        wait_condition: Optional[str] = None,
        element_selector: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize timing error.
        
        Args:
            message: Error message
            timeout_duration: Timeout duration in seconds
            wait_condition: Condition that was being waited for
            element_selector: Element selector if applicable
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if timeout_duration is not None:
            details["timeout_duration"] = timeout_duration
        if wait_condition:
            details["wait_condition"] = wait_condition
        if element_selector:
            details["element_selector"] = element_selector
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


class TimeoutConfigurationError(MCPError):
    """
    Raised when timeout configuration is invalid.
    
    Examples:
        - Negative timeout values
        - Timeout values exceeding maximum limits
        - Invalid timeout operation names
    """
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        value: Optional[int] = None,
        valid_range: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize timeout configuration error.
        
        Args:
            message: Error message
            operation: Name of the timeout operation
            value: Invalid timeout value
            valid_range: Valid range for the timeout
            suggestion: Suggestion for fixing the error
        """
        details = {}
        if operation:
            details["operation"] = operation
        if value is not None:
            details["value"] = value
        if valid_range:
            details["valid_range"] = valid_range
        if suggestion:
            details["suggestion"] = suggestion
        
        super().__init__(message, details)


def format_success_response(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format a success response in the standard MCP format.
    
    Args:
        data: Response data to return
    
    Returns:
        Dictionary with success=True and the data
    """
    return {
        "success": True,
        **data
    }
