"""
FastMCP Server implementation for you-are-my-eyes.

This is a simpler implementation using FastMCP that has better VS Code integration.
"""

import logging
from fastmcp import FastMCP

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastMCP server
mcp = FastMCP("you-are-my-eyes")

# Import tool modules
from . import browser_tools, document_tools, log_tools, system_tools


# Browser Tools
@mcp.tool()
async def capture_browser_screenshot(url: str | None = None) -> dict:
    """Capture screenshot of browser content with optional URL navigation.
    
    Args:
        url: Optional URL to navigate to before capture
        
    Returns:
        Dictionary with screenshot data, URL, title, and timestamp
    """
    return await browser_tools.capture_browser_screenshot(url=url)


@mcp.tool()
async def get_page_dom(url: str | None = None, selector: str | None = None) -> dict:
    """Extract simplified DOM structure from current page.
    
    Args:
        url: Optional URL to navigate to before extraction
        selector: Optional CSS selector to limit extraction to specific elements
        
    Returns:
        Dictionary with DOM structure, text content, and URL
    """
    return await browser_tools.get_page_dom(url=url, selector=selector)


@mcp.tool()
async def get_accessibility_tree(url: str | None = None) -> dict:
    """Extract accessibility tree showing semantic UI structure.
    
    Args:
        url: Optional URL to navigate to before extraction
        
    Returns:
        Dictionary with accessibility tree and URL
    """
    return await browser_tools.get_accessibility_tree(url=url)


@mcp.tool()
async def query_elements(selector: str, url: str | None = None) -> dict:
    """Query elements by CSS selector and extract their information.
    
    Args:
        selector: CSS selector to query elements (required)
        url: Optional URL to navigate to before querying
        
    Returns:
        Dictionary with element information
    """
    return await browser_tools.query_elements(selector=selector, url=url)


@mcp.tool()
async def enable_network_monitoring() -> dict:
    """Enable network request monitoring for the browser.
    
    Returns:
        Dictionary with success status
    """
    return await browser_tools.enable_network_monitoring()


@mcp.tool()
async def disable_network_monitoring() -> dict:
    """Disable network request monitoring for the browser.
    
    Returns:
        Dictionary with success status
    """
    return await browser_tools.disable_network_monitoring()


@mcp.tool()
async def get_network_requests(url_pattern: str | None = None, clear_after: bool = False) -> dict:
    """Retrieve captured network requests with optional URL pattern filtering.
    
    Args:
        url_pattern: Optional regex pattern to filter requests by URL
        clear_after: If true, clear captured requests after retrieval
        
    Returns:
        Dictionary with captured network requests
    """
    return await browser_tools.get_network_requests(url_pattern=url_pattern, clear_after=clear_after)


@mcp.tool()
async def clear_network_requests() -> dict:
    """Clear all captured network requests.
    
    Returns:
        Dictionary with success status
    """
    return await browser_tools.clear_network_requests()


# Document Tools
@mcp.tool()
async def read_pdf(file_path: str, start_page: int = 1, end_page: int | None = None) -> dict:
    """Extract text content from PDF file with optional page range filtering.
    
    Args:
        file_path: Path to the PDF file (required)
        start_page: Starting page number (1-indexed, default: 1)
        end_page: Ending page number (inclusive, default: None = all pages)
        
    Returns:
        Dictionary with extracted text, page count, and file path
    """
    return document_tools.read_pdf(file_path=file_path, start_page=start_page, end_page=end_page)


@mcp.tool()
async def get_pdf_info(file_path: str) -> dict:
    """Extract metadata and information from PDF file without reading content.
    
    Args:
        file_path: Path to the PDF file (required)
        
    Returns:
        Dictionary with PDF metadata
    """
    return document_tools.get_pdf_info(file_path=file_path)


# Log Tools
@mcp.tool()
async def read_local_log(file_path: str, lines: int | None = None, pattern: str | None = None) -> dict:
    """Read local log file with optional filtering.
    
    Args:
        file_path: Path to the log file (required)
        lines: Number of recent lines to read (None = all lines)
        pattern: Regex pattern to filter log entries (None = no filtering)
        
    Returns:
        Dictionary with log content and metadata
    """
    return log_tools.read_local_log(file_path=file_path, lines=lines, pattern=pattern)


@mcp.tool()
async def tail_local_log(file_path: str, reset: bool = False) -> dict:
    """Tail local log file to get only new content since last read.
    
    Args:
        file_path: Path to the log file (required)
        reset: If true, reset the position tracker and return all content
        
    Returns:
        Dictionary with new log content
    """
    return log_tools.tail_local_log(file_path=file_path, reset=reset)


@mcp.tool()
async def filter_logs_by_time(
    file_path: str,
    start_time: str | None = None,
    end_time: str | None = None,
    time_format: str | None = None
) -> dict:
    """Filter log entries by time range.
    
    Args:
        file_path: Path to the log file (required)
        start_time: Start time (ISO 8601 or custom format)
        end_time: End time (ISO 8601 or custom format)
        time_format: Optional custom time format (strptime format)
        
    Returns:
        Dictionary with filtered log entries
    """
    return log_tools.filter_logs_by_time(
        file_path=file_path,
        start_time=start_time,
        end_time=end_time,
        time_format=time_format
    )


@mcp.tool()
async def read_remote_log(
    host: str,
    username: str,
    log_path: str,
    password: str | None = None,
    key_file: str | None = None,
    port: int = 22,
    lines: int | None = None,
    pattern: str | None = None,
    timeout: int = 10,
    max_retries: int = 3
) -> dict:
    """Read log file from remote server via SSH.
    
    Args:
        host: Remote server hostname/IP (required)
        username: SSH username (required)
        log_path: Path to log file on remote server (required)
        password: SSH password (optional, use key_file instead if possible)
        key_file: Path to SSH private key file (optional)
        port: SSH port (default 22)
        lines: Number of recent lines to read (None = all lines)
        pattern: Regex pattern to filter log entries (None = no filtering)
        timeout: Connection timeout in seconds
        max_retries: Maximum number of retry attempts for transient failures
        
    Returns:
        Dictionary with remote log content
    """
    return log_tools.read_remote_log(
        host=host,
        username=username,
        log_path=log_path,
        password=password,
        key_file=key_file,
        port=port,
        lines=lines,
        pattern=pattern,
        timeout=timeout,
        max_retries=max_retries
    )


# Enhanced Browser Tools (Form Interactions)
@mcp.tool()
async def fill_form_field(selector: str, value: str, url: str | None = None, clear_first: bool = True) -> dict:
    """Fill a form field with specified value.
    
    Args:
        selector: CSS selector or XPath for the field (required)
        value: Text value to enter (required)
        url: Optional URL to navigate to before filling
        clear_first: Whether to clear existing content before filling
        
    Returns:
        Dictionary with field information and fill result
    """
    return await browser_tools.fill_form_field(selector=selector, value=value, url=url, clear_first=clear_first)


@mcp.tool()
async def select_dropdown_option(selector: str, option: str, selection_method: str = "text") -> dict:
    """Select option from dropdown.
    
    Args:
        selector: CSS selector for the dropdown (required)
        option: Option to select - text, value, or index (required)
        selection_method: How to interpret option parameter ("text", "value", "index")
        
    Returns:
        Dictionary with dropdown selection result
    """
    return await browser_tools.select_dropdown_option(selector=selector, option=option, selection_method=selection_method)


@mcp.tool()
async def upload_file(file_input_selector: str, file_path: str, validate_file: bool = True) -> dict:
    """Upload file to file input element.
    
    Args:
        file_input_selector: CSS selector for file input (required)
        file_path: Path to file to upload (required)
        validate_file: Whether to validate file exists before upload
        
    Returns:
        Dictionary with file upload result
    """
    return await browser_tools.upload_file(file_input_selector=file_input_selector, file_path=file_path, validate_file=validate_file)


@mcp.tool()
async def submit_form(form_selector: str, url: str | None = None) -> dict:
    """Submit a form and wait for the response.
    
    Args:
        form_selector: CSS selector for the form (required)
        url: Optional URL to navigate to before submitting
        
    Returns:
        Dictionary with form submission result
    """
    return await browser_tools.submit_form(form_selector=form_selector, url=url)


# Enhanced Browser Tools (Element Interactions)
@mcp.tool()
async def click_element(selector: str, url: str | None = None, wait_for_navigation: bool = True) -> dict:
    """Click an element on the page.
    
    Args:
        selector: CSS selector for the element (required)
        url: Optional URL to navigate to before clicking
        wait_for_navigation: Whether to wait for page changes after click
        
    Returns:
        Dictionary with click result and element information
    """
    return await browser_tools.click_element(selector=selector, url=url, wait_for_navigation=wait_for_navigation)


@mcp.tool()
async def hover_element(selector: str, capture_changes: bool = True) -> dict:
    """Hover over an element and capture changes.
    
    Args:
        selector: CSS selector for the element (required)
        capture_changes: Whether to capture tooltip/menu content
        
    Returns:
        Dictionary with hover result and captured content
    """
    return await browser_tools.hover_element(selector=selector, capture_changes=capture_changes)


@mcp.tool()
async def get_element_screenshot(selector: str, url: str | None = None) -> dict:
    """Capture screenshot of a specific element.
    
    Args:
        selector: CSS selector for the element (required)
        url: Optional URL to navigate to before capture
        
    Returns:
        Dictionary with element screenshot and bounds
    """
    return await browser_tools.get_element_screenshot(selector=selector, url=url)


# Enhanced Browser Tools (Navigation)
@mcp.tool()
async def navigate_back() -> dict:
    """Navigate back in browser history.
    
    Returns:
        Dictionary with navigation result and page state
    """
    return await browser_tools.navigate_back()


@mcp.tool()
async def navigate_forward() -> dict:
    """Navigate forward in browser history.
    
    Returns:
        Dictionary with navigation result and page state
    """
    return await browser_tools.navigate_forward()


@mcp.tool()
async def refresh_page() -> dict:
    """Refresh the current page.
    
    Returns:
        Dictionary with refresh result and page state
    """
    return await browser_tools.refresh_page()


@mcp.tool()
async def scroll_to_element(selector: str, url: str | None = None) -> dict:
    """Scroll element into view.
    
    Args:
        selector: CSS selector for the element to scroll to (required)
        url: Optional URL to navigate to before scrolling
        
    Returns:
        Dictionary with scroll result and element visibility
    """
    return await browser_tools.scroll_to_element(selector=selector, url=url)


@mcp.tool()
async def wait_for_element(selector: str, condition: str = "visible", timeout: int | None = None, expected_text: str | None = None) -> dict:
    """Wait for element to meet specified condition.
    
    Args:
        selector: CSS selector for the element (required)
        condition: What to wait for ("visible", "present", "text")
        timeout: Maximum wait time in seconds (uses configured default if None)
        expected_text: Text to wait for (if condition="text")
        
    Returns:
        Dictionary with wait result and element state
    """
    return await browser_tools.wait_for_element(selector=selector, condition=condition, timeout=timeout, expected_text=expected_text)


# Enhanced Browser Tools (Advanced Interactions)
@mcp.tool()
async def send_keyboard_input(keys: str, target_selector: str | None = None) -> dict:
    """Send keyboard input to the active element or specified target.
    
    Args:
        keys: Key combination to send (e.g., "Ctrl+A", "Tab", "Enter") (required)
        target_selector: Optional CSS selector to focus before sending keys
        
    Returns:
        Dictionary with keyboard input result
    """
    return await browser_tools.send_keyboard_input(keys=keys, target_selector=target_selector)


@mcp.tool()
async def drag_and_drop(source_selector: str, target_selector: str, url: str | None = None) -> dict:
    """Perform drag and drop operation between elements.
    
    Args:
        source_selector: CSS selector for the element to drag (required)
        target_selector: CSS selector for the drop target (required)
        url: Optional URL to navigate to before drag and drop
        
    Returns:
        Dictionary with drag and drop result
    """
    return await browser_tools.drag_and_drop(source_selector=source_selector, target_selector=target_selector, url=url)


# Timeout Configuration Tools
@mcp.tool()
async def get_timeout_configuration() -> dict:
    """Get the current timeout configuration for all browser operations.
    
    Returns:
        Dictionary with current timeout settings and descriptions
    """
    return await browser_tools.get_timeout_configuration()


@mcp.tool()
async def update_timeout_configuration(
    navigation: int | None = None,
    element_wait: int | None = None,
    element_interaction: int | None = None,
    form_interaction: int | None = None,
    file_upload: int | None = None,
    screenshot: int | None = None,
    scroll: int | None = None,
    hover: int | None = None,
    keyboard: int | None = None,
    drag_drop: int | None = None,
    page_load: int | None = None
) -> dict:
    """Update timeout configuration for browser operations.
    
    Args:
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
        
    Returns:
        Dictionary with previous and new timeout configurations
    """
    return await browser_tools.update_timeout_configuration(
        navigation=navigation,
        element_wait=element_wait,
        element_interaction=element_interaction,
        form_interaction=form_interaction,
        file_upload=file_upload,
        screenshot=screenshot,
        scroll=scroll,
        hover=hover,
        keyboard=keyboard,
        drag_drop=drag_drop,
        page_load=page_load
    )


@mcp.tool()
async def reset_timeout_configuration() -> dict:
    """Reset timeout configuration to default values.
    
    Returns:
        Dictionary with previous and new (default) timeout configurations
    """
    return await browser_tools.reset_timeout_configuration()


# System Tools
@mcp.tool()
async def get_clipboard() -> dict:
    """Get current clipboard content.
    
    Returns:
        Dictionary with clipboard content and metadata
    """
    return system_tools.get_clipboard()


# Entry point
if __name__ == "__main__":
    logger.info("Starting FastMCP server for you-are-my-eyes")
    mcp.run()
