"""
Data models for you-are-my-eyes MCP server.

This module defines dataclasses for structured data returned by MCP tools.
"""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, Dict, Any, Tuple
import json


@dataclass
class BrowserCapture:
    """
    Represents a captured browser state including screenshot and DOM.
    
    Attributes:
        url: The current URL of the page
        title: The page title
        screenshot: Base64 encoded screenshot image
        dom: Optional simplified DOM tree structure
        accessibility_tree: Optional accessibility tree structure
        timestamp: When the capture was taken
        viewport_size: Tuple of (width, height) in pixels
    """
    url: str
    title: str
    screenshot: str
    dom: Optional[Dict[str, Any]]
    accessibility_tree: Optional[Dict[str, Any]]
    timestamp: datetime
    viewport_size: Tuple[int, int]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "url": self.url,
            "title": self.title,
            "screenshot": self.screenshot,
            "dom": self.dom,
            "accessibility_tree": self.accessibility_tree,
            "timestamp": self.timestamp.isoformat(),
            "viewport_size": self.viewport_size
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class LogEntry:
    """
    Represents a single log entry.
    
    Attributes:
        timestamp: Optional timestamp of the log entry
        level: Optional log level (INFO, ERROR, etc.)
        message: The log message content
        source: Source file path or hostname
        line_number: Line number in the log file
    """
    timestamp: Optional[datetime]
    level: Optional[str]
    message: str
    source: str
    line_number: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "level": self.level,
            "message": self.message,
            "source": self.source,
            "line_number": self.line_number
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class DocumentContent:
    """
    Represents extracted content from a document (e.g., PDF).
    
    Attributes:
        file_path: Path to the document file
        content: Extracted text content
        page_count: Optional total number of pages
        extracted_pages: Tuple of (start_page, end_page) that were extracted
        metadata: Additional document metadata
    """
    file_path: str
    content: str
    page_count: Optional[int]
    extracted_pages: Tuple[int, int]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "file_path": self.file_path,
            "content": self.content,
            "page_count": self.page_count,
            "extracted_pages": self.extracted_pages,
            "metadata": self.metadata
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class NetworkRequest:
    """
    Represents a captured network request/response.
    
    Attributes:
        url: Request URL
        method: HTTP method (GET, POST, etc.)
        status_code: HTTP response status code
        request_headers: Request headers dictionary
        response_headers: Response headers dictionary
        request_body: Optional request body content
        response_body: Optional response body content
        timestamp: When the request was made
        duration_ms: Request duration in milliseconds
    """
    url: str
    method: str
    status_code: int
    request_headers: Dict[str, str]
    response_headers: Dict[str, str]
    request_body: Optional[str]
    response_body: Optional[str]
    timestamp: datetime
    duration_ms: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "url": self.url,
            "method": self.method,
            "status_code": self.status_code,
            "request_headers": self.request_headers,
            "response_headers": self.response_headers,
            "request_body": self.request_body,
            "response_body": self.response_body,
            "timestamp": self.timestamp.isoformat(),
            "duration_ms": self.duration_ms
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class FormFieldInfo:
    """
    Represents information about a form field.
    
    Attributes:
        selector: CSS selector used to identify the field
        field_type: Type of field (text, email, password, number, textarea, select, checkbox, radio)
        current_value: Current value in the field
        placeholder: Placeholder text if any
        required: Whether the field is required
        disabled: Whether the field is disabled
        readonly: Whether the field is readonly
    """
    selector: str
    field_type: str
    current_value: Optional[str]
    placeholder: Optional[str]
    required: bool
    disabled: bool
    readonly: bool
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "selector": self.selector,
            "field_type": self.field_type,
            "current_value": self.current_value,
            "placeholder": self.placeholder,
            "required": self.required,
            "disabled": self.disabled,
            "readonly": self.readonly
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class ElementInteraction:
    """
    Represents an element interaction result.
    
    Attributes:
        selector: CSS selector used to identify the element
        element_type: Type of element (button, link, checkbox, radio, div, etc.)
        action_performed: Action that was performed (click, hover, scroll)
        element_text: Text content of the element
        element_attributes: Dictionary of element attributes
        interaction_result: Result data from the interaction
        timestamp: When the interaction occurred
    """
    selector: str
    element_type: str
    action_performed: str
    element_text: Optional[str]
    element_attributes: Dict[str, str]
    interaction_result: Dict[str, Any]
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "selector": self.selector,
            "element_type": self.element_type,
            "action_performed": self.action_performed,
            "element_text": self.element_text,
            "element_attributes": self.element_attributes,
            "interaction_result": self.interaction_result,
            "timestamp": self.timestamp.isoformat()
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class NavigationState:
    """
    Represents the current browser navigation state.
    
    Attributes:
        current_url: Current page URL
        page_title: Current page title
        can_go_back: Whether back navigation is available
        can_go_forward: Whether forward navigation is available
        loading_state: Current loading state (loading, complete, error)
        navigation_type: Type of navigation performed (back, forward, refresh, direct)
    """
    current_url: str
    page_title: str
    can_go_back: bool
    can_go_forward: bool
    loading_state: str
    navigation_type: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "current_url": self.current_url,
            "page_title": self.page_title,
            "can_go_back": self.can_go_back,
            "can_go_forward": self.can_go_forward,
            "loading_state": self.loading_state,
            "navigation_type": self.navigation_type
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class FileUploadInfo:
    """
    Represents information about a file upload operation.
    
    Attributes:
        file_path: Path to the file being uploaded
        file_size: Size of the file in bytes
        file_type: MIME type of the file
        upload_element: Selector of the file input element
        upload_success: Whether the upload was successful
        error_message: Error message if upload failed
    """
    file_path: str
    file_size: int
    file_type: str
    upload_element: str
    upload_success: bool
    error_message: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "file_path": self.file_path,
            "file_size": self.file_size,
            "file_type": self.file_type,
            "upload_element": self.upload_element,
            "upload_success": self.upload_success,
            "error_message": self.error_message
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class TimeoutConfig:
    """
    Configuration for operation timeouts.
    
    Attributes:
        navigation: Timeout for page navigation operations (seconds)
        element_wait: Timeout for waiting for elements (seconds)
        element_interaction: Timeout for element interactions like clicks (seconds)
        form_interaction: Timeout for form field operations (seconds)
        file_upload: Timeout for file upload operations (seconds)
        screenshot: Timeout for screenshot capture (seconds)
        scroll: Timeout for scrolling operations (seconds)
        hover: Timeout for hover operations (seconds)
        keyboard: Timeout for keyboard input operations (seconds)
        drag_drop: Timeout for drag and drop operations (seconds)
        page_load: Timeout for page load completion (seconds)
    """
    navigation: int = 30
    element_wait: int = 10
    element_interaction: int = 5
    form_interaction: int = 5
    file_upload: int = 30
    screenshot: int = 10
    scroll: int = 5
    hover: int = 5
    keyboard: int = 5
    drag_drop: int = 10
    page_load: int = 30
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "navigation": self.navigation,
            "element_wait": self.element_wait,
            "element_interaction": self.element_interaction,
            "form_interaction": self.form_interaction,
            "file_upload": self.file_upload,
            "screenshot": self.screenshot,
            "scroll": self.scroll,
            "hover": self.hover,
            "keyboard": self.keyboard,
            "drag_drop": self.drag_drop,
            "page_load": self.page_load
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())
    
    def validate(self) -> None:
        """
        Validate timeout configuration values.
        
        Raises:
            ValueError: If any timeout value is invalid
        """
        timeout_fields = [
            "navigation", "element_wait", "element_interaction", "form_interaction",
            "file_upload", "screenshot", "scroll", "hover", "keyboard", "drag_drop", "page_load"
        ]
        
        for field in timeout_fields:
            value = getattr(self, field)
            if not isinstance(value, int) or value <= 0:
                raise ValueError(f"Timeout '{field}' must be a positive integer, got: {value}")
            if value > 300:  # 5 minutes max
                raise ValueError(f"Timeout '{field}' cannot exceed 300 seconds, got: {value}")
    
    def get_timeout_ms(self, operation: str) -> int:
        """
        Get timeout in milliseconds for a specific operation.
        
        Args:
            operation: Name of the operation
            
        Returns:
            Timeout in milliseconds
            
        Raises:
            ValueError: If operation is not recognized
        """
        if not hasattr(self, operation):
            raise ValueError(f"Unknown timeout operation: {operation}")
        
        timeout_seconds = getattr(self, operation)
        return timeout_seconds * 1000
