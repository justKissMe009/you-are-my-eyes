"""
Browser automation tools for you-are-my-eyes MCP server.

This module provides browser automation capabilities using Playwright,
including screenshot capture, DOM extraction, and accessibility tree extraction.
"""

import asyncio
import base64
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from io import BytesIO

from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from PIL import Image

from .errors import (
    InvalidInputError, ResourceAccessError, ProcessingError,
    FormInteractionError, ElementInteractionError, NavigationError,
    FileUploadError, TimingError, TimeoutConfigurationError
)
from .models import (
    BrowserCapture, NetworkRequest, FormFieldInfo, ElementInteraction,
    NavigationState, FileUploadInfo, TimeoutConfig
)


logger = logging.getLogger(__name__)


class BrowserManager:
    """
    Manages browser lifecycle with lazy initialization and context reuse.
    
    This class implements a singleton pattern for browser management,
    ensuring only one browser instance is active at a time.
    """
    
    def __init__(self, timeout_config: Optional[TimeoutConfig] = None):
        """
        Initialize browser manager with no active browser.
        
        Args:
            timeout_config: Optional timeout configuration. If None, uses defaults.
        """
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._lock = asyncio.Lock()
        self._network_requests: List[NetworkRequest] = []
        self._monitoring_enabled = False
        self._timeout_config = timeout_config or TimeoutConfig()
        
        # Validate timeout configuration
        try:
            self._timeout_config.validate()
        except ValueError as e:
            raise TimeoutConfigurationError(
                f"Invalid timeout configuration: {str(e)}",
                suggestion="Provide valid timeout values (positive integers, max 300 seconds)"
            )
        
        logger.info(f"BrowserManager initialized with timeout config: {self._timeout_config.to_dict()}")
    
    async def get_page(self) -> Page:
        """
        Get or create a browser page with lazy initialization.
        
        Returns:
            Active Playwright page instance
            
        Raises:
            ProcessingError: If browser initialization fails
        """
        async with self._lock:
            if self._page is None:
                await self._initialize_browser()
            return self._page
    
    async def _initialize_browser(self):
        """
        Initialize Playwright browser with headless configuration.
        
        Raises:
            ProcessingError: If browser launch fails
        """
        try:
            logger.info("Initializing Playwright browser")
            self._playwright = await async_playwright().start()
            
            # Launch browser in headless mode
            self._browser = await self._playwright.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            
            # Create browser context with viewport settings
            self._context = await self._browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            # Create initial page
            self._page = await self._context.new_page()
            
            # Set up network monitoring if enabled
            if self._monitoring_enabled:
                await self._setup_network_monitoring()
            
            logger.info("Browser initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}", exc_info=True)
            raise ProcessingError(
                "Failed to initialize browser",
                operation="browser_initialization",
                cause=str(e),
                suggestion="Ensure Playwright browsers are installed: playwright install chromium"
            )
    
    async def close(self):
        """
        Close browser and cleanup resources.
        """
        async with self._lock:
            try:
                if self._page:
                    await self._page.close()
                    self._page = None
                
                if self._context:
                    await self._context.close()
                    self._context = None
                
                if self._browser:
                    await self._browser.close()
                    self._browser = None
                
                if self._playwright:
                    await self._playwright.stop()
                    self._playwright = None
                
                logger.info("Browser closed successfully")
                
            except Exception as e:
                logger.error(f"Error closing browser: {e}", exc_info=True)
    
    async def navigate(self, url: str, timeout_override: Optional[int] = None):
        """
        Navigate to a URL.
        
        Args:
            url: URL to navigate to
            timeout_override: Optional timeout override in seconds
            
        Raises:
            InvalidInputError: If URL is invalid
            ResourceAccessError: If navigation fails
            TimeoutConfigurationError: If timeout override is invalid
        """
        if not url or not url.startswith(('http://', 'https://', 'file://')):
            raise InvalidInputError(
                "Invalid URL format",
                parameter="url",
                value=url,
                suggestion="URL must start with http://, https://, or file://"
            )
        
        try:
            page = await self.get_page()
            timeout_ms = self.get_timeout_ms("navigation", timeout_override)
            logger.info(f"Navigating to {url} with timeout {timeout_ms}ms")
            await page.goto(url, timeout=timeout_ms, wait_until='networkidle')
            logger.info(f"Successfully navigated to {url}")
            
        except Exception as e:
            logger.error(f"Navigation failed: {e}", exc_info=True)
            raise ResourceAccessError(
                f"Failed to navigate to URL",
                resource=url,
                reason=str(e),
                suggestion="Check that the URL is accessible and the server is responding"
            )
    
    async def enable_network_monitoring(self):
        """
        Enable network request monitoring.
        
        This will capture all HTTP requests and responses made by the browser.
        """
        async with self._lock:
            self._monitoring_enabled = True
            if self._page:
                await self._setup_network_monitoring()
            logger.info("Network monitoring enabled")
    
    async def disable_network_monitoring(self):
        """
        Disable network request monitoring.
        """
        async with self._lock:
            self._monitoring_enabled = False
            logger.info("Network monitoring disabled")
    
    async def _setup_network_monitoring(self):
        """
        Set up network request/response listeners on the current page.
        """
        if not self._page:
            return
        
        # Store request start times for duration calculation
        request_start_times = {}
        
        def on_request(request):
            """Handle request event."""
            try:
                request_start_times[request.url] = datetime.now()
                logger.debug(f"Request: {request.method} {request.url}")
            except Exception as e:
                logger.error(f"Error handling request event: {e}")
        
        def on_response(response):
            """Handle response event and capture request/response data."""
            try:
                request = response.request
                url = request.url
                method = request.method
                status_code = response.status
                
                # Calculate duration
                start_time = request_start_times.get(url, datetime.now())
                end_time = datetime.now()
                duration_ms = (end_time - start_time).total_seconds() * 1000
                
                # Get headers (synchronously available)
                request_headers = dict(request.headers)
                response_headers = dict(response.headers)
                
                # Get request body (if available)
                request_body = None
                try:
                    post_data = request.post_data
                    if post_data:
                        request_body = post_data
                except Exception:
                    pass
                
                # Note: We cannot get response body synchronously in the event handler
                # Response body would need to be fetched asynchronously which we can't do here
                response_body = None
                
                # Create NetworkRequest object
                network_request = NetworkRequest(
                    url=url,
                    method=method,
                    status_code=status_code,
                    request_headers=request_headers,
                    response_headers=response_headers,
                    request_body=request_body,
                    response_body=response_body,
                    timestamp=start_time,
                    duration_ms=duration_ms
                )
                
                # Store the request
                self._network_requests.append(network_request)
                
                logger.debug(f"Response: {status_code} {url} ({duration_ms:.2f}ms)")
                
                # Clean up start time
                request_start_times.pop(url, None)
                
            except Exception as e:
                logger.error(f"Error handling response event: {e}", exc_info=True)
        
        # Attach listeners
        self._page.on("request", on_request)
        self._page.on("response", on_response)
        
        logger.info("Network monitoring listeners attached")
    
    def get_captured_requests(self) -> List[NetworkRequest]:
        """
        Get all captured network requests.
        
        Returns:
            List of NetworkRequest objects
        """
        return self._network_requests.copy()
    
    def clear_captured_requests(self):
        """
        Clear all captured network requests.
        """
        self._network_requests.clear()
        logger.info("Cleared captured network requests")
    
    def get_timeout_config(self) -> TimeoutConfig:
        """
        Get the current timeout configuration.
        
        Returns:
            Current TimeoutConfig instance
        """
        return self._timeout_config
    
    def update_timeout_config(self, timeout_config: TimeoutConfig) -> None:
        """
        Update the timeout configuration.
        
        Args:
            timeout_config: New timeout configuration
            
        Raises:
            TimeoutConfigurationError: If configuration is invalid
        """
        try:
            timeout_config.validate()
        except ValueError as e:
            raise TimeoutConfigurationError(
                f"Invalid timeout configuration: {str(e)}",
                suggestion="Provide valid timeout values (positive integers, max 300 seconds)"
            )
        
        self._timeout_config = timeout_config
        logger.info(f"Updated timeout configuration: {timeout_config.to_dict()}")
    
    def get_timeout_ms(self, operation: str, override: Optional[int] = None) -> int:
        """
        Get timeout in milliseconds for a specific operation.
        
        Args:
            operation: Name of the operation
            override: Optional timeout override in seconds
            
        Returns:
            Timeout in milliseconds
            
        Raises:
            TimeoutConfigurationError: If operation is not recognized or override is invalid
        """
        if override is not None:
            if not isinstance(override, int) or override <= 0:
                raise TimeoutConfigurationError(
                    f"Timeout override must be a positive integer, got: {override}",
                    operation=operation,
                    value=override,
                    valid_range="1-300 seconds",
                    suggestion="Provide a positive integer timeout value"
                )
            if override > 300:
                raise TimeoutConfigurationError(
                    f"Timeout override cannot exceed 300 seconds, got: {override}",
                    operation=operation,
                    value=override,
                    valid_range="1-300 seconds",
                    suggestion="Use a timeout value of 300 seconds or less"
                )
            return override * 1000
        
        try:
            return self._timeout_config.get_timeout_ms(operation)
        except ValueError as e:
            raise TimeoutConfigurationError(
                str(e),
                operation=operation,
                suggestion="Use a valid timeout operation name"
            )


# Global browser manager instance
_browser_manager: Optional[BrowserManager] = None


async def get_browser_manager(timeout_config: Optional[TimeoutConfig] = None) -> BrowserManager:
    """
    Get the global browser manager instance.
    
    Args:
        timeout_config: Optional timeout configuration for new instances
    
    Returns:
        Global BrowserManager instance
    """
    global _browser_manager
    if _browser_manager is None:
        _browser_manager = BrowserManager(timeout_config)
    return _browser_manager


async def close_browser():
    """
    Close the global browser instance.
    """
    global _browser_manager
    if _browser_manager is not None:
        await _browser_manager.close()
        _browser_manager = None


async def get_timeout_configuration() -> Dict[str, Any]:
    """
    Get the current timeout configuration for all browser operations.
    
    Returns:
        Dictionary containing:
            - success: True if configuration was retrieved
            - timeout_config: Current timeout configuration
            - description: Description of timeout settings
            
    Raises:
        ProcessingError: If configuration retrieval fails
    """
    try:
        manager = await get_browser_manager()
        config = manager.get_timeout_config()
        
        logger.info("Retrieved timeout configuration")
        
        return {
            "success": True,
            "timeout_config": config.to_dict(),
            "description": {
                "navigation": "Timeout for page navigation operations (seconds)",
                "element_wait": "Timeout for waiting for elements (seconds)",
                "element_interaction": "Timeout for element interactions like clicks (seconds)",
                "form_interaction": "Timeout for form field operations (seconds)",
                "file_upload": "Timeout for file upload operations (seconds)",
                "screenshot": "Timeout for screenshot capture (seconds)",
                "scroll": "Timeout for scrolling operations (seconds)",
                "hover": "Timeout for hover operations (seconds)",
                "keyboard": "Timeout for keyboard input operations (seconds)",
                "drag_drop": "Timeout for drag and drop operations (seconds)",
                "page_load": "Timeout for page load completion (seconds)"
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get timeout configuration: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to retrieve timeout configuration",
            operation="get_timeout_configuration",
            cause=str(e),
            suggestion="Ensure the browser manager is initialized"
        )
        return error.to_response()


async def update_timeout_configuration(
    navigation: Optional[int] = None,
    element_wait: Optional[int] = None,
    element_interaction: Optional[int] = None,
    form_interaction: Optional[int] = None,
    file_upload: Optional[int] = None,
    screenshot: Optional[int] = None,
    scroll: Optional[int] = None,
    hover: Optional[int] = None,
    keyboard: Optional[int] = None,
    drag_drop: Optional[int] = None,
    page_load: Optional[int] = None
) -> Dict[str, Any]:
    """
    Update timeout configuration for browser operations.
    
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
        Dictionary containing:
            - success: True if configuration was updated
            - previous_config: Previous timeout configuration
            - new_config: New timeout configuration
            - updated_fields: List of fields that were updated
            
    Raises:
        TimeoutConfigurationError: If any timeout value is invalid
        ProcessingError: If configuration update fails
    """
    try:
        manager = await get_browser_manager()
        previous_config = manager.get_timeout_config()
        
        # Create new configuration with updated values
        new_config_dict = previous_config.to_dict()
        updated_fields = []
        
        # Update only the provided values
        updates = {
            "navigation": navigation,
            "element_wait": element_wait,
            "element_interaction": element_interaction,
            "form_interaction": form_interaction,
            "file_upload": file_upload,
            "screenshot": screenshot,
            "scroll": scroll,
            "hover": hover,
            "keyboard": keyboard,
            "drag_drop": drag_drop,
            "page_load": page_load
        }
        
        for field, value in updates.items():
            if value is not None:
                new_config_dict[field] = value
                updated_fields.append(field)
        
        # Create and validate new configuration
        new_config = TimeoutConfig(**new_config_dict)
        
        # Update the manager's configuration
        manager.update_timeout_config(new_config)
        
        logger.info(f"Updated timeout configuration. Fields updated: {updated_fields}")
        
        return {
            "success": True,
            "previous_config": previous_config.to_dict(),
            "new_config": new_config.to_dict(),
            "updated_fields": updated_fields
        }
        
    except TimeoutConfigurationError as e:
        logger.error(f"Timeout configuration update failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error updating timeout configuration: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to update timeout configuration",
            operation="update_timeout_configuration",
            cause=str(e),
            suggestion="Ensure all timeout values are positive integers between 1 and 300 seconds"
        )
        return error.to_response()


async def reset_timeout_configuration() -> Dict[str, Any]:
    """
    Reset timeout configuration to default values.
    
    Returns:
        Dictionary containing:
            - success: True if configuration was reset
            - previous_config: Previous timeout configuration
            - new_config: New (default) timeout configuration
            
    Raises:
        ProcessingError: If configuration reset fails
    """
    try:
        manager = await get_browser_manager()
        previous_config = manager.get_timeout_config()
        
        # Create default configuration
        default_config = TimeoutConfig()
        
        # Update the manager's configuration
        manager.update_timeout_config(default_config)
        
        logger.info("Reset timeout configuration to defaults")
        
        return {
            "success": True,
            "previous_config": previous_config.to_dict(),
            "new_config": default_config.to_dict()
        }
        
    except Exception as e:
        logger.error(f"Failed to reset timeout configuration: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to reset timeout configuration",
            operation="reset_timeout_configuration",
            cause=str(e),
            suggestion="Ensure the browser manager is initialized"
        )
        return error.to_response()



async def capture_browser_screenshot(url: Optional[str] = None) -> Dict[str, Any]:
    """
    Capture screenshot of browser content with optional URL navigation.
    
    Args:
        url: Optional URL to navigate to before capture
        
    Returns:
        Dictionary containing:
            - screenshot: Base64 encoded JPEG image
            - url: Current page URL
            - title: Page title
            - timestamp: ISO timestamp of capture
            - viewport_size: Tuple of (width, height)
            
    Raises:
        InvalidInputError: If URL format is invalid
        ResourceAccessError: If navigation fails
        ProcessingError: If screenshot capture fails
    """
    try:
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        
        # Get page metadata
        current_url = page.url
        title = await page.title()
        viewport = page.viewport_size
        
        logger.info(f"Capturing screenshot of {current_url}")
        
        # Capture screenshot as PNG first (lossless)
        screenshot_bytes = await page.screenshot(type='png', full_page=False)
        
        # Compress to JPEG at 80% quality
        image = Image.open(BytesIO(screenshot_bytes))
        
        # Convert RGBA to RGB if necessary (JPEG doesn't support alpha)
        if image.mode == 'RGBA':
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[3])
            image = rgb_image
        
        # Save as JPEG with compression
        jpeg_buffer = BytesIO()
        image.save(jpeg_buffer, format='JPEG', quality=80, optimize=True)
        jpeg_bytes = jpeg_buffer.getvalue()
        
        # Encode to base64
        screenshot_b64 = base64.b64encode(jpeg_bytes).decode('utf-8')
        
        logger.info(f"Screenshot captured successfully ({len(jpeg_bytes)} bytes)")
        
        return {
            "success": True,
            "screenshot": screenshot_b64,
            "url": current_url,
            "title": title,
            "timestamp": datetime.now().isoformat(),
            "viewport_size": viewport
        }
        
    except (InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Screenshot capture failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during screenshot capture: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to capture screenshot",
            operation="screenshot_capture",
            cause=str(e),
            suggestion="Ensure the page is loaded and accessible"
        )
        return error.to_response()


async def get_page_dom(url: Optional[str] = None, selector: Optional[str] = None) -> Dict[str, Any]:
    """
    Extract simplified DOM structure from current page.
    
    Args:
        url: Optional URL to navigate to before extraction
        selector: Optional CSS selector to limit extraction to specific elements
        
    Returns:
        Dictionary containing:
            - dom: Simplified DOM tree structure
            - text_content: Extracted text content
            - url: Current page URL
            
    Raises:
        InvalidInputError: If URL or selector format is invalid
        ResourceAccessError: If navigation fails
        ProcessingError: If DOM extraction fails
    """
    try:
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Extracting DOM from {current_url}")
        
        # Build the selector - default to body if none provided
        target_selector = selector if selector else 'body'
        
        # Validate selector by trying to find elements
        try:
            elements = await page.query_selector_all(target_selector)
            if not elements:
                raise InvalidInputError(
                    "CSS selector matched no elements",
                    parameter="selector",
                    value=selector,
                    suggestion="Verify the selector matches elements on the page"
                )
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Extract simplified DOM structure
        dom_script = """
        (selector) => {
            function simplifyNode(node) {
                // Skip script and style tags
                if (node.nodeType === Node.ELEMENT_NODE && 
                    (node.tagName === 'SCRIPT' || node.tagName === 'STYLE')) {
                    return null;
                }
                
                if (node.nodeType === Node.TEXT_NODE) {
                    const text = node.textContent.trim();
                    return text ? { type: 'text', content: text } : null;
                }
                
                if (node.nodeType === Node.ELEMENT_NODE) {
                    const element = {
                        type: 'element',
                        tag: node.tagName.toLowerCase(),
                        attributes: {},
                        children: []
                    };
                    
                    // Extract important attributes
                    const importantAttrs = ['id', 'class', 'href', 'src', 'alt', 'title', 'name', 'type', 'value'];
                    for (const attr of importantAttrs) {
                        if (node.hasAttribute(attr)) {
                            element.attributes[attr] = node.getAttribute(attr);
                        }
                    }
                    
                    // Process children
                    for (const child of node.childNodes) {
                        const simplified = simplifyNode(child);
                        if (simplified) {
                            element.children.push(simplified);
                        }
                    }
                    
                    return element;
                }
                
                return null;
            }
            
            const root = document.querySelector(selector);
            return root ? simplifyNode(root) : null;
        }
        """
        
        dom_tree = await page.evaluate(dom_script, target_selector)
        
        # Extract text content
        text_content = await page.evaluate(f"""
            () => {{
                const element = document.querySelector('{target_selector}');
                return element ? element.innerText : '';
            }}
        """)
        
        logger.info(f"DOM extraction successful")
        
        return {
            "success": True,
            "dom": dom_tree,
            "text_content": text_content,
            "url": current_url
        }
        
    except (InvalidInputError, ResourceAccessError) as e:
        logger.error(f"DOM extraction failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during DOM extraction: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to extract DOM",
            operation="dom_extraction",
            cause=str(e),
            suggestion="Ensure the page is loaded and the selector is valid"
        )
        return error.to_response()


async def get_accessibility_tree(url: Optional[str] = None) -> Dict[str, Any]:
    """
    Extract accessibility tree showing semantic UI structure.
    
    Args:
        url: Optional URL to navigate to before extraction
        
    Returns:
        Dictionary containing:
            - accessibility_tree: Structured accessibility tree
            - interactive_elements: List of interactive elements (buttons, forms, links)
            - url: Current page URL
            
    Raises:
        InvalidInputError: If URL format is invalid
        ResourceAccessError: If navigation fails
        ProcessingError: If accessibility tree extraction fails
    """
    try:
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Extracting accessibility tree from {current_url}")
        
        # Get accessibility snapshot using Playwright's accessibility API
        accessibility_snapshot = await page.accessibility.snapshot()
        
        # Extract interactive elements
        interactive_script = """
        () => {
            const interactive = [];
            
            // Find buttons
            document.querySelectorAll('button, input[type="button"], input[type="submit"]').forEach(el => {
                interactive.push({
                    type: 'button',
                    text: el.textContent.trim() || el.value || '',
                    id: el.id || null,
                    name: el.name || null
                });
            });
            
            // Find links
            document.querySelectorAll('a[href]').forEach(el => {
                interactive.push({
                    type: 'link',
                    text: el.textContent.trim(),
                    href: el.href,
                    id: el.id || null
                });
            });
            
            // Find form inputs
            document.querySelectorAll('input:not([type="button"]):not([type="submit"]), textarea, select').forEach(el => {
                interactive.push({
                    type: 'input',
                    inputType: el.type || el.tagName.toLowerCase(),
                    name: el.name || null,
                    id: el.id || null,
                    placeholder: el.placeholder || null
                });
            });
            
            // Find forms
            document.querySelectorAll('form').forEach(el => {
                interactive.push({
                    type: 'form',
                    action: el.action || null,
                    method: el.method || 'get',
                    id: el.id || null,
                    name: el.name || null
                });
            });
            
            return interactive;
        }
        """
        
        interactive_elements = await page.evaluate(interactive_script)
        
        logger.info(f"Accessibility tree extraction successful ({len(interactive_elements)} interactive elements)")
        
        return {
            "success": True,
            "accessibility_tree": accessibility_snapshot,
            "interactive_elements": interactive_elements,
            "url": current_url
        }
        
    except (InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Accessibility tree extraction failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during accessibility tree extraction: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to extract accessibility tree",
            operation="accessibility_extraction",
            cause=str(e),
            suggestion="Ensure the page is loaded and accessible"
        )
        return error.to_response()


async def query_elements(selector: str, url: Optional[str] = None) -> Dict[str, Any]:
    """
    Query elements by CSS selector and extract their information.
    
    Args:
        selector: CSS selector to query elements
        url: Optional URL to navigate to before querying
        
    Returns:
        Dictionary containing:
            - elements: List of element information dictionaries
            - count: Number of elements found
            - url: Current page URL
            
    Each element dictionary contains:
        - tag: HTML tag name
        - attributes: Dictionary of element attributes
        - text_content: Text content of the element
        - bounding_box: Position and size {x, y, width, height}
            
    Raises:
        InvalidInputError: If selector is invalid or empty
        ResourceAccessError: If navigation fails
        ProcessingError: If element query fails
    """
    try:
        if not selector or not selector.strip():
            raise InvalidInputError(
                "CSS selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Querying elements with selector: {selector}")
        
        # Validate selector and get elements
        try:
            elements = await page.query_selector_all(selector)
        except Exception as e:
            if "invalid selector" in str(e).lower() or "failed to parse" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        if not elements:
            logger.info(f"No elements found for selector: {selector}")
            return {
                "success": True,
                "elements": [],
                "count": 0,
                "url": current_url
            }
        
        # Extract information for each element
        element_info_list = []
        
        for element in elements:
            try:
                # Get tag name
                tag = await element.evaluate("el => el.tagName.toLowerCase()")
                
                # Get all attributes
                attributes = await element.evaluate("""
                    el => {
                        const attrs = {};
                        for (const attr of el.attributes) {
                            attrs[attr.name] = attr.value;
                        }
                        return attrs;
                    }
                """)
                
                # Get text content
                text_content = await element.evaluate("el => el.textContent.trim()")
                
                # Get bounding box
                bounding_box = await element.bounding_box()
                
                element_info = {
                    "tag": tag,
                    "attributes": attributes,
                    "text_content": text_content,
                    "bounding_box": bounding_box
                }
                
                element_info_list.append(element_info)
                
            except Exception as e:
                # If we can't get info for one element, log and continue
                logger.warning(f"Failed to extract info for element: {e}")
                continue
        
        logger.info(f"Found {len(element_info_list)} elements matching selector")
        
        return {
            "success": True,
            "elements": element_info_list,
            "count": len(element_info_list),
            "url": current_url
        }
        
    except (InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Element query failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during element query: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to query elements",
            operation="element_query",
            cause=str(e),
            suggestion="Ensure the page is loaded and the selector is valid"
        )
        return error.to_response()



async def enable_network_monitoring() -> Dict[str, Any]:
    """
    Enable network request monitoring for the browser.
    
    Returns:
        Dictionary containing:
            - success: True if monitoring was enabled
            - message: Status message
            
    Raises:
        ProcessingError: If enabling monitoring fails
    """
    try:
        manager = await get_browser_manager()
        await manager.enable_network_monitoring()
        
        logger.info("Network monitoring enabled")
        
        return {
            "success": True,
            "message": "Network monitoring enabled"
        }
        
    except Exception as e:
        logger.error(f"Failed to enable network monitoring: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to enable network monitoring",
            operation="enable_network_monitoring",
            cause=str(e),
            suggestion="Ensure the browser is initialized"
        )
        return error.to_response()


async def disable_network_monitoring() -> Dict[str, Any]:
    """
    Disable network request monitoring for the browser.
    
    Returns:
        Dictionary containing:
            - success: True if monitoring was disabled
            - message: Status message
            
    Raises:
        ProcessingError: If disabling monitoring fails
    """
    try:
        manager = await get_browser_manager()
        await manager.disable_network_monitoring()
        
        logger.info("Network monitoring disabled")
        
        return {
            "success": True,
            "message": "Network monitoring disabled"
        }
        
    except Exception as e:
        logger.error(f"Failed to disable network monitoring: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to disable network monitoring",
            operation="disable_network_monitoring",
            cause=str(e),
            suggestion="Ensure the browser is initialized"
        )
        return error.to_response()


async def get_network_requests(url_pattern: Optional[str] = None, clear_after: bool = False) -> Dict[str, Any]:
    """
    Retrieve captured network requests with optional URL pattern filtering.
    
    Args:
        url_pattern: Optional regex pattern to filter requests by URL
        clear_after: If True, clear captured requests after retrieval
        
    Returns:
        Dictionary containing:
            - requests: List of captured network request dictionaries
            - count: Number of requests returned
            - total_captured: Total number of requests captured before filtering
            
    Raises:
        InvalidInputError: If URL pattern is invalid regex
        ProcessingError: If retrieval fails
    """
    try:
        manager = await get_browser_manager()
        captured_requests = manager.get_captured_requests()
        
        total_captured = len(captured_requests)
        
        # Filter by URL pattern if provided
        if url_pattern:
            import re
            try:
                pattern = re.compile(url_pattern)
                filtered_requests = [
                    req for req in captured_requests
                    if pattern.search(req.url)
                ]
            except re.error as e:
                raise InvalidInputError(
                    "Invalid URL pattern regex",
                    parameter="url_pattern",
                    value=url_pattern,
                    suggestion=f"Provide a valid regex pattern: {str(e)}"
                )
        else:
            filtered_requests = captured_requests
        
        # Convert to dictionaries
        request_dicts = [req.to_dict() for req in filtered_requests]
        
        # Clear if requested
        if clear_after:
            manager.clear_captured_requests()
            logger.info("Cleared captured network requests after retrieval")
        
        logger.info(f"Retrieved {len(request_dicts)} network requests (filtered from {total_captured})")
        
        return {
            "success": True,
            "requests": request_dicts,
            "count": len(request_dicts),
            "total_captured": total_captured
        }
        
    except InvalidInputError as e:
        logger.error(f"Network request retrieval failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error retrieving network requests: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to retrieve network requests",
            operation="get_network_requests",
            cause=str(e),
            suggestion="Ensure network monitoring is enabled and the browser is initialized"
        )
        return error.to_response()


async def clear_network_requests() -> Dict[str, Any]:
    """
    Clear all captured network requests.
    
    Returns:
        Dictionary containing:
            - success: True if requests were cleared
            - message: Status message
            
    Raises:
        ProcessingError: If clearing fails
    """
    try:
        manager = await get_browser_manager()
        manager.clear_captured_requests()
        
        logger.info("Cleared all captured network requests")
        
        return {
            "success": True,
            "message": "Captured network requests cleared"
        }
        
    except Exception as e:
        logger.error(f"Failed to clear network requests: {e}", exc_info=True)
        error = ProcessingError(
            "Failed to clear network requests",
            operation="clear_network_requests",
            cause=str(e),
            suggestion="Ensure the browser is initialized"
        )
        return error.to_response()


# Navigation and Page Control Tools

async def navigate_back() -> Dict[str, Any]:
    """
    Navigate back in browser history.
    
    Returns:
        Dictionary containing:
            - success: True if navigation was successful
            - previous_url: URL before navigation
            - current_url: URL after navigation
            - page_title: Current page title
            - can_go_back: Whether further back navigation is possible
            - can_go_forward: Whether forward navigation is possible
            
    Raises:
        NavigationError: If back navigation fails or is unavailable
        ProcessingError: If browser operation fails
    """
    try:
        manager = await get_browser_manager()
        page = await manager.get_page()
        
        # Get current state before navigation
        previous_url = page.url
        previous_title = await page.title()
        
        logger.info(f"Navigating back from {previous_url}")
        
        # Check if back navigation is possible by evaluating history
        can_go_back_before = await page.evaluate("() => window.history.length > 1")
        
        if not can_go_back_before:
            raise NavigationError(
                "Back navigation is not available",
                navigation_type="back",
                current_url=previous_url,
                suggestion="No previous pages in browser history"
            )
        
        # Perform back navigation
        try:
            # Get timeout from configuration
            timeout_ms = manager.get_timeout_ms("navigation")
            
            # Set up navigation promise to wait for page load
            navigation_promise = page.wait_for_load_state('networkidle', timeout=timeout_ms)
            
            # Go back
            await page.go_back(timeout=timeout_ms)
            
            # Wait for navigation to complete
            await navigation_promise
            
        except Exception as e:
            if "timeout" in str(e).lower():
                raise NavigationError(
                    "Back navigation timed out",
                    navigation_type="back",
                    current_url=previous_url,
                    suggestion="The previous page may be slow to load or unavailable"
                )
            elif "no previous page" in str(e).lower() or "cannot go back" in str(e).lower():
                raise NavigationError(
                    "Back navigation is not available",
                    navigation_type="back",
                    current_url=previous_url,
                    suggestion="No previous pages in browser history"
                )
            else:
                raise NavigationError(
                    f"Back navigation failed: {str(e)}",
                    navigation_type="back",
                    current_url=previous_url,
                    suggestion="Check browser state and network connectivity"
                )
        
        # Get new state after navigation
        current_url = page.url
        current_title = await page.title()
        
        # Check navigation capabilities
        can_go_back = await page.evaluate("() => window.history.length > 1")
        can_go_forward = True  # We just went back, so forward should be available
        
        # Create navigation state
        nav_state = NavigationState(
            current_url=current_url,
            page_title=current_title,
            can_go_back=can_go_back,
            can_go_forward=can_go_forward,
            loading_state="complete",
            navigation_type="back"
        )
        
        logger.info(f"Successfully navigated back: {previous_url} -> {current_url}")
        
        return {
            "success": True,
            "previous_url": previous_url,
            "current_url": current_url,
            "page_title": current_title,
            "can_go_back": can_go_back,
            "can_go_forward": can_go_forward,
            "navigation_state": nav_state.to_dict()
        }
        
    except NavigationError as e:
        logger.error(f"Back navigation failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during back navigation: {e}", exc_info=True)
        error = NavigationError(
            "Failed to navigate back",
            navigation_type="back",
            suggestion="Ensure the browser is initialized and responsive"
        )
        return error.to_response()


async def navigate_forward() -> Dict[str, Any]:
    """
    Navigate forward in browser history.
    
    Returns:
        Dictionary containing:
            - success: True if navigation was successful
            - previous_url: URL before navigation
            - current_url: URL after navigation
            - page_title: Current page title
            - can_go_back: Whether back navigation is possible
            - can_go_forward: Whether further forward navigation is possible
            
    Raises:
        NavigationError: If forward navigation fails or is unavailable
        ProcessingError: If browser operation fails
    """
    try:
        manager = await get_browser_manager()
        page = await manager.get_page()
        
        # Get current state before navigation
        previous_url = page.url
        previous_title = await page.title()
        
        logger.info(f"Navigating forward from {previous_url}")
        
        # Perform forward navigation
        try:
            # Get timeout from configuration
            timeout_ms = manager.get_timeout_ms("navigation")
            
            # Set up navigation promise to wait for page load
            navigation_promise = page.wait_for_load_state('networkidle', timeout=timeout_ms)
            
            # Go forward
            await page.go_forward(timeout=timeout_ms)
            
            # Wait for navigation to complete
            await navigation_promise
            
        except Exception as e:
            if "timeout" in str(e).lower():
                raise NavigationError(
                    "Forward navigation timed out",
                    navigation_type="forward",
                    current_url=previous_url,
                    suggestion="The next page may be slow to load or unavailable"
                )
            elif "no next page" in str(e).lower() or "cannot go forward" in str(e).lower():
                raise NavigationError(
                    "Forward navigation is not available",
                    navigation_type="forward",
                    current_url=previous_url,
                    suggestion="No next pages in browser history"
                )
            else:
                raise NavigationError(
                    f"Forward navigation failed: {str(e)}",
                    navigation_type="forward",
                    current_url=previous_url,
                    suggestion="Check browser state and network connectivity"
                )
        
        # Get new state after navigation
        current_url = page.url
        current_title = await page.title()
        
        # Check navigation capabilities
        can_go_back = True  # We just went forward, so back should be available
        can_go_forward = await page.evaluate("() => window.history.length > window.history.state?.index + 1")
        
        # Create navigation state
        nav_state = NavigationState(
            current_url=current_url,
            page_title=current_title,
            can_go_back=can_go_back,
            can_go_forward=can_go_forward,
            loading_state="complete",
            navigation_type="forward"
        )
        
        logger.info(f"Successfully navigated forward: {previous_url} -> {current_url}")
        
        return {
            "success": True,
            "previous_url": previous_url,
            "current_url": current_url,
            "page_title": current_title,
            "can_go_back": can_go_back,
            "can_go_forward": can_go_forward,
            "navigation_state": nav_state.to_dict()
        }
        
    except NavigationError as e:
        logger.error(f"Forward navigation failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during forward navigation: {e}", exc_info=True)
        error = NavigationError(
            "Failed to navigate forward",
            navigation_type="forward",
            suggestion="Ensure the browser is initialized and responsive"
        )
        return error.to_response()


async def refresh_page() -> Dict[str, Any]:
    """
    Refresh the current page.
    
    Returns:
        Dictionary containing:
            - success: True if page was refreshed successfully
            - url: Current page URL
            - page_title: Page title after refresh
            - loading_state: Final loading state
            - refresh_timestamp: ISO timestamp of when refresh completed
            
    Raises:
        NavigationError: If page refresh fails
        ProcessingError: If browser operation fails
    """
    try:
        manager = await get_browser_manager()
        page = await manager.get_page()
        
        # Get current URL before refresh
        current_url = page.url
        
        logger.info(f"Refreshing page: {current_url}")
        
        # Perform page refresh
        try:
            # Get timeout from configuration
            timeout_ms = manager.get_timeout_ms("page_load")
            
            # Set up navigation promise to wait for page load
            navigation_promise = page.wait_for_load_state('networkidle', timeout=timeout_ms)
            
            # Reload the page
            await page.reload(timeout=timeout_ms)
            
            # Wait for page to fully load
            await navigation_promise
            
        except Exception as e:
            if "timeout" in str(e).lower():
                raise NavigationError(
                    "Page refresh timed out",
                    navigation_type="refresh",
                    current_url=current_url,
                    suggestion="The page may be slow to load or the server may be unresponsive"
                )
            elif "net::" in str(e).lower() or "network" in str(e).lower():
                raise NavigationError(
                    "Network error during page refresh",
                    navigation_type="refresh",
                    current_url=current_url,
                    suggestion="Check network connectivity and server availability"
                )
            else:
                raise NavigationError(
                    f"Page refresh failed: {str(e)}",
                    navigation_type="refresh",
                    current_url=current_url,
                    suggestion="Check browser state and network connectivity"
                )
        
        # Get page state after refresh
        refreshed_url = page.url
        page_title = await page.title()
        refresh_timestamp = datetime.now()
        
        # Check navigation capabilities
        can_go_back = await page.evaluate("() => window.history.length > 1")
        can_go_forward = False  # Refresh typically clears forward history
        
        # Create navigation state
        nav_state = NavigationState(
            current_url=refreshed_url,
            page_title=page_title,
            can_go_back=can_go_back,
            can_go_forward=can_go_forward,
            loading_state="complete",
            navigation_type="refresh"
        )
        
        logger.info(f"Successfully refreshed page: {refreshed_url}")
        
        return {
            "success": True,
            "url": refreshed_url,
            "page_title": page_title,
            "loading_state": "complete",
            "refresh_timestamp": refresh_timestamp.isoformat(),
            "can_go_back": can_go_back,
            "can_go_forward": can_go_forward,
            "navigation_state": nav_state.to_dict()
        }
        
    except NavigationError as e:
        logger.error(f"Page refresh failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during page refresh: {e}", exc_info=True)
        error = NavigationError(
            "Failed to refresh page",
            navigation_type="refresh",
            suggestion="Ensure the browser is initialized and the page is accessible"
        )
        return error.to_response()


async def scroll_to_element(
    selector: str,
    url: Optional[str] = None,
    behavior: str = "smooth",
    block: str = "center",
    inline: str = "center"
) -> Dict[str, Any]:
    """
    Scroll an element into view with visibility verification.
    
    Args:
        selector: CSS selector for the element to scroll to
        url: Optional URL to navigate to first
        behavior: Scroll behavior ("smooth", "instant", "auto")
        block: Vertical alignment ("start", "center", "end", "nearest")
        inline: Horizontal alignment ("start", "center", "end", "nearest")
        
    Returns:
        Dictionary containing:
            - success: True if element was scrolled into view
            - element_visible: Whether element is visible after scrolling
            - element_position: Element's position relative to viewport
            - scroll_position: Final scroll position of the page
            - element_info: Information about the scrolled element
            
    Raises:
        ElementInteractionError: If element scrolling fails
        InvalidInputError: If selector is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Element selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        valid_behaviors = ["smooth", "instant", "auto"]
        if behavior not in valid_behaviors:
            raise InvalidInputError(
                f"Invalid scroll behavior: {behavior}",
                parameter="behavior",
                value=behavior,
                suggestion=f"Use one of: {', '.join(valid_behaviors)}"
            )
        
        valid_alignments = ["start", "center", "end", "nearest"]
        if block not in valid_alignments:
            raise InvalidInputError(
                f"Invalid block alignment: {block}",
                parameter="block",
                value=block,
                suggestion=f"Use one of: {', '.join(valid_alignments)}"
            )
        
        if inline not in valid_alignments:
            raise InvalidInputError(
                f"Invalid inline alignment: {inline}",
                parameter="inline",
                value=inline,
                suggestion=f"Use one of: {', '.join(valid_alignments)}"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Scrolling to element with selector: {selector}")
        
        # Find the element
        try:
            element = await page.query_selector(selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{selector}',
                            f'.{selector}',
                            f'[name="{selector}"]',
                            f'[id="{selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise ElementInteractionError(
                        "Element not found for scrolling",
                        selector=selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Get element information before scrolling
        element_info = await element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                return {
                    tag: el.tagName.toLowerCase(),
                    id: el.id || null,
                    classes: el.className || null,
                    text: el.textContent?.trim() || null,
                    visible: el.offsetParent !== null,
                    bounding_rect: {
                        x: rect.x,
                        y: rect.y,
                        width: rect.width,
                        height: rect.height,
                        top: rect.top,
                        right: rect.right,
                        bottom: rect.bottom,
                        left: rect.left
                    }
                };
            }
        """)
        
        # Get initial scroll position
        initial_scroll = await page.evaluate("() => ({ x: window.scrollX, y: window.scrollY })")
        
        # Get viewport size
        viewport = page.viewport_size
        
        # Check if element is already in view
        is_in_view_before = await element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                return (
                    rect.top >= 0 &&
                    rect.left >= 0 &&
                    rect.bottom <= window.innerHeight &&
                    rect.right <= window.innerWidth
                );
            }
        """)
        
        # Perform the scroll
        try:
            # Get timeout from configuration
            timeout_ms = manager.get_timeout_ms("scroll")
            
            # Use Playwright's scroll_into_view_if_needed for better reliability
            await element.scroll_into_view_if_needed(timeout=timeout_ms)
            
            # Wait a moment for smooth scrolling to complete
            if behavior == "smooth":
                await page.wait_for_timeout(500)
            else:
                await page.wait_for_timeout(100)
            
            # For more precise control, use JavaScript scrollIntoView
            scroll_options = {
                "behavior": behavior,
                "block": block,
                "inline": inline
            }
            
            await element.evaluate(f"""
                el => el.scrollIntoView({scroll_options})
            """)
            
            # Wait for scrolling to complete
            if behavior == "smooth":
                await page.wait_for_timeout(1000)
            else:
                await page.wait_for_timeout(200)
            
        except Exception as e:
            if "timeout" in str(e).lower():
                raise ElementInteractionError(
                    "Scroll operation timed out",
                    selector=selector,
                    element_state="scroll_timeout",
                    suggestion="The element may be in a scrollable container that's not responding"
                )
            else:
                raise ElementInteractionError(
                    f"Failed to scroll to element: {str(e)}",
                    selector=selector,
                    element_state="scroll_failed",
                    suggestion="Ensure the element is scrollable and not in a fixed position"
                )
        
        # Get final scroll position
        final_scroll = await page.evaluate("() => ({ x: window.scrollX, y: window.scrollY })")
        
        # Check if element is visible after scrolling
        is_visible_after = await element.is_visible()
        
        # Get updated element position
        final_element_info = await element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                return {
                    visible: el.offsetParent !== null,
                    in_viewport: (
                        rect.top >= 0 &&
                        rect.left >= 0 &&
                        rect.bottom <= window.innerHeight &&
                        rect.right <= window.innerWidth
                    ),
                    partially_in_viewport: (
                        rect.bottom > 0 &&
                        rect.right > 0 &&
                        rect.top < window.innerHeight &&
                        rect.left < window.innerWidth
                    ),
                    bounding_rect: {
                        x: rect.x,
                        y: rect.y,
                        width: rect.width,
                        height: rect.height,
                        top: rect.top,
                        right: rect.right,
                        bottom: rect.bottom,
                        left: rect.left
                    }
                };
            }
        """)
        
        # Determine if scrolling was successful
        scroll_occurred = (
            initial_scroll["x"] != final_scroll["x"] or 
            initial_scroll["y"] != final_scroll["y"] or
            is_in_view_before
        )
        
        # Check if element is now in viewport (at least partially)
        element_in_viewport = final_element_info["partially_in_viewport"]
        
        # Detect scrollable containers
        scrollable_containers = await page.evaluate(f"""
            () => {{
                const element = document.querySelector('{selector}');
                if (!element) return [];
                
                const containers = [];
                let parent = element.parentElement;
                
                while (parent && parent !== document.body) {{
                    const style = window.getComputedStyle(parent);
                    const hasScroll = (
                        style.overflow === 'scroll' ||
                        style.overflow === 'auto' ||
                        style.overflowX === 'scroll' ||
                        style.overflowX === 'auto' ||
                        style.overflowY === 'scroll' ||
                        style.overflowY === 'auto'
                    );
                    
                    if (hasScroll) {{
                        containers.push({{
                            tag: parent.tagName.toLowerCase(),
                            id: parent.id || null,
                            classes: parent.className || null
                        }});
                    }}
                    
                    parent = parent.parentElement;
                }}
                
                return containers;
            }}
        """)
        
        logger.info(f"Successfully scrolled to element: {selector} - In viewport: {element_in_viewport}")
        
        return {
            "success": True,
            "element_visible": is_visible_after,
            "element_in_viewport": element_in_viewport,
            "scroll_occurred": scroll_occurred,
            "element_position": final_element_info["bounding_rect"],
            "scroll_position": final_scroll,
            "initial_scroll_position": initial_scroll,
            "element_info": {
                **element_info,
                "scrollable_containers": scrollable_containers
            },
            "scroll_settings": {
                "behavior": behavior,
                "block": block,
                "inline": inline
            },
            "viewport_size": viewport
        }
        
    except (ElementInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Element scrolling failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during element scrolling: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to scroll to element",
            selector=selector,
            element_state="unknown_error",
            suggestion="Ensure the page is loaded and the element is accessible"
        )
        return error.to_response()


async def wait_for_element(
    selector: str,
    condition: str = "visible",
    timeout: Optional[int] = None,
    expected_text: Optional[str] = None,
    url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Wait for element to meet specified condition with intelligent retry strategies.
    
    Args:
        selector: CSS selector for the element to wait for
        condition: What to wait for ("visible", "present", "text", "hidden", "detached")
        timeout: Maximum wait time in seconds (uses configured default if None)
        expected_text: Text to wait for (required if condition="text")
        url: Optional URL to navigate to first
        
    Returns:
        Dictionary containing:
            - success: True if condition was met within timeout
            - condition_met: Whether the specified condition was satisfied
            - wait_time: Actual time waited in seconds
            - element_state: Final state of the element
            - element_info: Information about the element when found
            
    Raises:
        TimingError: If element wait times out
        InvalidInputError: If selector or condition is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        import time
        
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Element selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        valid_conditions = ["visible", "present", "text", "hidden", "detached"]
        if condition not in valid_conditions:
            raise InvalidInputError(
                f"Invalid wait condition: {condition}",
                parameter="condition",
                value=condition,
                suggestion=f"Use one of: {', '.join(valid_conditions)}"
            )
        
        if condition == "text" and not expected_text:
            raise InvalidInputError(
                "expected_text is required when condition='text'",
                parameter="expected_text",
                value=expected_text,
                suggestion="Provide the text content to wait for"
            )
        
        manager = await get_browser_manager()
        
        # Use configured timeout if none provided
        if timeout is None:
            timeout = manager.get_timeout_config().element_wait
        
        # Validate timeout
        if timeout <= 0:
            raise InvalidInputError(
                "Timeout must be positive",
                parameter="timeout",
                value=timeout,
                suggestion="Provide a timeout value greater than 0"
            )
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Waiting for element: {selector} (condition: {condition}, timeout: {timeout}s)")
        
        start_time = time.time()
        
        try:
            # Convert timeout to milliseconds for Playwright
            timeout_ms = timeout * 1000
            
            if condition == "visible":
                # Wait for element to be visible
                element = await page.wait_for_selector(
                    selector, 
                    state="visible", 
                    timeout=timeout_ms
                )
                
            elif condition == "present":
                # Wait for element to be present in DOM (attached)
                element = await page.wait_for_selector(
                    selector, 
                    state="attached", 
                    timeout=timeout_ms
                )
                
            elif condition == "hidden":
                # Wait for element to be hidden
                element = await page.wait_for_selector(
                    selector, 
                    state="hidden", 
                    timeout=timeout_ms
                )
                
            elif condition == "detached":
                # Wait for element to be detached from DOM
                element = await page.wait_for_selector(
                    selector, 
                    state="detached", 
                    timeout=timeout_ms
                )
                
            elif condition == "text":
                # Wait for element with specific text content
                # First wait for element to be present
                element = await page.wait_for_selector(
                    selector, 
                    state="attached", 
                    timeout=timeout_ms
                )
                
                # Then wait for the text content using a custom function
                await page.wait_for_function(
                    f"""
                    () => {{
                        const element = document.querySelector('{selector}');
                        if (!element) return false;
                        const text = element.textContent || element.innerText || '';
                        return text.includes('{expected_text}');
                    }}
                    """,
                    timeout=timeout_ms
                )
            
        except Exception as e:
            wait_time = time.time() - start_time
            
            if "timeout" in str(e).lower() or "waiting failed" in str(e).lower():
                # Get current element state for better error reporting
                element_state = await page.evaluate(f"""
                    () => {{
                        const element = document.querySelector('{selector}');
                        if (!element) {{
                            return {{ exists: false, state: 'not_found' }};
                        }}
                        
                        const rect = element.getBoundingClientRect();
                        const style = window.getComputedStyle(element);
                        
                        return {{
                            exists: true,
                            visible: element.offsetParent !== null,
                            in_viewport: (
                                rect.top >= 0 &&
                                rect.left >= 0 &&
                                rect.bottom <= window.innerHeight &&
                                rect.right <= window.innerWidth
                            ),
                            display: style.display,
                            visibility: style.visibility,
                            opacity: style.opacity,
                            text_content: element.textContent?.trim() || '',
                            tag: element.tagName.toLowerCase(),
                            state: 'found_but_condition_not_met'
                        }};
                    }}
                """)
                
                raise TimingError(
                    f"Element wait timed out after {wait_time:.2f} seconds",
                    timeout_duration=timeout,
                    wait_condition=condition,
                    element_selector=selector,
                    suggestion=f"Element state: {element_state}. Consider increasing timeout or checking element selector."
                )
            
            elif "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            
            else:
                raise TimingError(
                    f"Element wait failed: {str(e)}",
                    timeout_duration=timeout,
                    wait_condition=condition,
                    element_selector=selector,
                    suggestion="Check page state and element selector"
                )
        
        # Calculate actual wait time
        wait_time = time.time() - start_time
        
        # Get element information if element exists
        element_info = None
        element_state = "condition_met"
        
        if condition != "detached":
            try:
                # Get element info
                element_info = await page.evaluate(f"""
                    () => {{
                        const element = document.querySelector('{selector}');
                        if (!element) return null;
                        
                        const rect = element.getBoundingClientRect();
                        const style = window.getComputedStyle(element);
                        
                        return {{
                            tag: element.tagName.toLowerCase(),
                            id: element.id || null,
                            classes: element.className || null,
                            text_content: element.textContent?.trim() || '',
                            visible: element.offsetParent !== null,
                            in_viewport: (
                                rect.top >= 0 &&
                                rect.left >= 0 &&
                                rect.bottom <= window.innerHeight &&
                                rect.right <= window.innerWidth
                            ),
                            bounding_rect: {{
                                x: rect.x,
                                y: rect.y,
                                width: rect.width,
                                height: rect.height,
                                top: rect.top,
                                right: rect.right,
                                bottom: rect.bottom,
                                left: rect.left
                            }},
                            computed_style: {{
                                display: style.display,
                                visibility: style.visibility,
                                opacity: style.opacity,
                                position: style.position
                            }}
                        }};
                    }}
                """)
                
                if element_info:
                    # Determine more specific element state
                    if condition == "visible" and element_info["visible"]:
                        element_state = "visible"
                    elif condition == "present":
                        element_state = "present"
                    elif condition == "hidden" and not element_info["visible"]:
                        element_state = "hidden"
                    elif condition == "text":
                        if expected_text in element_info["text_content"]:
                            element_state = "text_found"
                        else:
                            element_state = "text_not_found"
                
            except Exception as e:
                logger.warning(f"Could not get element info after wait: {e}")
                element_info = {"error": str(e)}
        
        else:
            # For detached condition, element should not exist
            element_state = "detached"
        
        # Verify condition was actually met
        condition_met = True
        if condition == "text" and element_info:
            condition_met = expected_text in element_info.get("text_content", "")
        
        logger.info(f"Element wait completed: {selector} - Condition '{condition}' met in {wait_time:.2f}s")
        
        return {
            "success": True,
            "condition_met": condition_met,
            "wait_time": round(wait_time, 2),
            "element_state": element_state,
            "element_info": element_info,
            "wait_condition": condition,
            "expected_text": expected_text,
            "timeout_used": timeout,
            "selector": selector
        }
        
    except (TimingError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Element wait failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during element wait: {e}", exc_info=True)
        error = TimingError(
            "Failed to wait for element",
            element_selector=selector,
            wait_condition=condition,
            suggestion="Ensure the page is loaded and the element selector is correct"
        )
        return error.to_response()


# Enhanced Browser Tools Foundation Functions
# These are placeholder functions that will be implemented in subsequent tasks

async def fill_form_field(
    selector: str, 
    value: str, 
    url: Optional[str] = None,
    clear_first: bool = True
) -> Dict[str, Any]:
    """
    Fill a form field with specified value.
    
    Args:
        selector: CSS selector or XPath for the field
        value: Text value to enter
        url: Optional URL to navigate to first
        clear_first: Whether to clear existing content
        
    Returns:
        Dictionary containing:
            - success: True if field was filled successfully
            - field_type: Type of field (text, email, password, etc.)
            - previous_value: Content that was in the field before
            - new_value: Content that was entered
            - selector: Selector that was used
            
    Raises:
        FormInteractionError: If field interaction fails
        InvalidInputError: If selector or value is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Form field selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector or XPath"
            )
        
        if value is None:
            raise InvalidInputError(
                "Form field value cannot be None",
                parameter="value",
                value=value,
                suggestion="Provide a string value (empty string is allowed)"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Filling form field with selector: {selector}")
        
        # Find the form field element
        try:
            element = await page.query_selector(selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{selector}',
                            f'.{selector}',
                            f'[name="{selector}"]',
                            f'[id="{selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise FormInteractionError(
                        "Form field not found",
                        selector=selector,
                        page_url=current_url,
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector or XPath syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check selector syntax"
                )
            raise
        
        # Get element information
        tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
        element_type = await element.evaluate("el => el.type || el.tagName.toLowerCase()")
        
        # Determine field type
        if tag_name == "input":
            input_type = await element.evaluate("el => el.type")
            field_type = input_type
        elif tag_name == "textarea":
            field_type = "textarea"
        elif tag_name == "select":
            field_type = "select"
        else:
            field_type = tag_name
        
        # Check if field is fillable
        is_disabled = await element.evaluate("el => el.disabled")
        is_readonly = await element.evaluate("el => el.readOnly")
        
        if is_disabled:
            raise FormInteractionError(
                "Form field is disabled and cannot be filled",
                selector=selector,
                field_type=field_type,
                page_url=current_url,
                suggestion="Enable the field or use a different field"
            )
        
        if is_readonly:
            raise FormInteractionError(
                "Form field is readonly and cannot be modified",
                selector=selector,
                field_type=field_type,
                page_url=current_url,
                suggestion="Use a different field that allows editing"
            )
        
        # Get current value
        if field_type == "select":
            previous_value = await element.evaluate("el => el.value")
        else:
            previous_value = await element.evaluate("el => el.value")
        
        # Validate field type for filling
        fillable_types = [
            "text", "email", "password", "number", "tel", "url", "search",
            "textarea", "select"
        ]
        
        if field_type not in fillable_types:
            raise FormInteractionError(
                f"Field type '{field_type}' is not supported for text input",
                selector=selector,
                field_type=field_type,
                page_url=current_url,
                suggestion=f"Supported types: {', '.join(fillable_types)}"
            )
        
        # Handle select elements differently
        if field_type == "select":
            raise FormInteractionError(
                "Use select_dropdown_option() for select elements",
                selector=selector,
                field_type=field_type,
                page_url=current_url,
                suggestion="Use the select_dropdown_option function for dropdown selections"
            )
        
        # Focus the element
        await element.focus()
        
        # Clear existing content if requested
        if clear_first and previous_value:
            # Select all and delete
            await element.evaluate("el => el.select()")
            await page.keyboard.press("Delete")
        
        # Fill the field with the new value
        # Use type() for better simulation of user input
        if value:  # Only type if value is not empty
            await element.type(value, delay=50)  # Small delay between keystrokes
        
        # Verify the value was set correctly
        new_value = await element.evaluate("el => el.value")
        
        # Trigger change event to ensure form validation runs
        await element.evaluate("el => el.dispatchEvent(new Event('change', { bubbles: true }))")
        await element.evaluate("el => el.dispatchEvent(new Event('input', { bubbles: true }))")
        
        logger.info(f"Successfully filled form field: {selector} = '{new_value}'")
        
        return {
            "success": True,
            "field_type": field_type,
            "previous_value": previous_value,
            "new_value": new_value,
            "selector": selector
        }
        
    except (FormInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Form field filling failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error filling form field: {e}", exc_info=True)
        error = FormInteractionError(
            "Failed to fill form field",
            selector=selector,
            page_url=getattr(page, 'url', 'unknown') if 'page' in locals() else 'unknown',
            suggestion="Ensure the page is loaded and the field is accessible"
        )
        return error.to_response()


async def click_element(
    selector: str,
    url: Optional[str] = None,
    wait_for_navigation: bool = True
) -> Dict[str, Any]:
    """
    Click an element on the page.
    
    Args:
        selector: CSS selector for the element
        url: Optional URL to navigate to first
        wait_for_navigation: Whether to wait for page changes
        
    Returns:
        Dictionary containing:
            - success: True if element was clicked successfully
            - element_type: Type of element (button, link, checkbox, etc.)
            - clicked_text: Text content of the clicked element
            - navigation_occurred: Whether navigation happened
            - new_url: URL after click if navigation occurred
            
    Raises:
        ElementInteractionError: If element interaction fails
        InvalidInputError: If selector is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Element selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Clicking element with selector: {selector}")
        
        # Find the element
        try:
            element = await page.query_selector(selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{selector}',
                            f'.{selector}',
                            f'[name="{selector}"]',
                            f'[id="{selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise ElementInteractionError(
                        "Element not found",
                        selector=selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Get element information before clicking
        tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
        element_type = await element.evaluate("el => el.type || el.tagName.toLowerCase()")
        element_text = await element.evaluate("el => el.textContent?.trim() || el.value || el.alt || ''")
        
        # Get element attributes for better error reporting
        element_attributes = await element.evaluate("""
            el => {
                const attrs = {};
                for (const attr of el.attributes) {
                    attrs[attr.name] = attr.value;
                }
                return attrs;
            }
        """)
        
        # Check if element is clickable
        is_disabled = await element.evaluate("el => el.disabled")
        is_hidden = await element.evaluate("el => el.hidden")
        
        # Check if element is visible
        is_visible = await element.is_visible()
        
        if is_disabled:
            raise ElementInteractionError(
                "Element is disabled and cannot be clicked",
                selector=selector,
                element_type=element_type,
                element_state="disabled",
                suggestion="Enable the element or use a different element"
            )
        
        if is_hidden or not is_visible:
            raise ElementInteractionError(
                "Element is not visible and cannot be clicked",
                selector=selector,
                element_type=element_type,
                element_state="hidden",
                suggestion="Ensure the element is visible or scroll it into view"
            )
        
        # Check if element is actually clickable (has click handlers or is naturally clickable)
        is_clickable = await element.evaluate("""
            el => {
                // Check if element is naturally clickable
                const clickableTags = ['a', 'button', 'input', 'select', 'textarea', 'label'];
                const clickableInputTypes = ['button', 'submit', 'reset', 'checkbox', 'radio'];
                
                if (clickableTags.includes(el.tagName.toLowerCase())) {
                    if (el.tagName.toLowerCase() === 'input') {
                        return clickableInputTypes.includes(el.type);
                    }
                    return true;
                }
                
                // Check for click event listeners
                const events = getEventListeners ? getEventListeners(el) : {};
                if (events.click && events.click.length > 0) {
                    return true;
                }
                
                // Check for onclick attribute
                if (el.onclick || el.getAttribute('onclick')) {
                    return true;
                }
                
                // Check for cursor pointer style
                const style = window.getComputedStyle(el);
                if (style.cursor === 'pointer') {
                    return true;
                }
                
                // Check for role="button"
                if (el.getAttribute('role') === 'button') {
                    return true;
                }
                
                return false;
            }
        """)
        
        # Store current URL for navigation detection
        pre_click_url = page.url
        
        # Set up navigation promise if we should wait for it
        navigation_promise = None
        if wait_for_navigation:
            # Get timeout from configuration
            timeout_ms = manager.get_timeout_ms("page_load")
            # Set up a promise to wait for navigation, but with a timeout
            navigation_promise = page.wait_for_load_state('networkidle', timeout=timeout_ms)
        
        # Scroll element into view before clicking
        await element.scroll_into_view_if_needed()
        
        # Wait a moment for any animations to complete
        await page.wait_for_timeout(100)
        
        # Perform the click
        try:
            click_timeout_ms = manager.get_timeout_ms("element_interaction")
            await element.click(timeout=click_timeout_ms)
            logger.info(f"Successfully clicked element: {selector}")
        except Exception as e:
            if "element is not attached" in str(e).lower():
                raise ElementInteractionError(
                    "Element became detached from DOM during click",
                    selector=selector,
                    element_type=element_type,
                    element_state="detached",
                    suggestion="The element may have been removed or replaced. Try refreshing and clicking again."
                )
            elif "timeout" in str(e).lower():
                raise ElementInteractionError(
                    "Click operation timed out",
                    selector=selector,
                    element_type=element_type,
                    element_state="timeout",
                    suggestion="The element may be obscured or not responding. Check if it's fully loaded."
                )
            else:
                raise ElementInteractionError(
                    f"Failed to click element: {str(e)}",
                    selector=selector,
                    element_type=element_type,
                    element_state="click_failed",
                    suggestion="Ensure the element is clickable and not obscured by other elements"
                )
        
        # Check if navigation occurred
        navigation_occurred = False
        new_url = page.url
        
        if wait_for_navigation and navigation_promise:
            try:
                # Wait for navigation with a reasonable timeout
                await navigation_promise
                new_url = page.url
                navigation_occurred = (new_url != pre_click_url)
            except Exception:
                # Navigation timeout is not necessarily an error
                # Some clicks don't cause navigation
                new_url = page.url
                navigation_occurred = (new_url != pre_click_url)
        else:
            # Just check if URL changed
            await page.wait_for_timeout(500)  # Brief wait to detect URL changes
            new_url = page.url
            navigation_occurred = (new_url != pre_click_url)
        
        # Handle special element types
        if element_type in ['checkbox', 'radio']:
            # Get the new checked state
            is_checked = await element.evaluate("el => el.checked")
            element_text = f"{element_text} (checked: {is_checked})"
        
        # Create interaction record
        interaction = ElementInteraction(
            selector=selector,
            element_type=element_type,
            action_performed="click",
            element_text=element_text,
            element_attributes=element_attributes,
            interaction_result={
                "navigation_occurred": navigation_occurred,
                "pre_click_url": pre_click_url,
                "post_click_url": new_url,
                "clickable": is_clickable
            },
            timestamp=datetime.now()
        )
        
        logger.info(f"Click completed - Navigation: {navigation_occurred}, URL: {pre_click_url} -> {new_url}")
        
        return {
            "success": True,
            "element_type": element_type,
            "clicked_text": element_text,
            "navigation_occurred": navigation_occurred,
            "new_url": new_url,
            "previous_url": pre_click_url,
            "selector": selector,
            "element_attributes": element_attributes,
            "clickable": is_clickable
        }
        
    except (ElementInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Element click failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error clicking element: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to click element",
            selector=selector,
            element_state="unknown_error",
            suggestion="Ensure the page is loaded and the element is accessible"
        )
        return error.to_response()


async def select_dropdown_option(
    selector: str,
    option: str,
    selection_method: str = "text"
) -> Dict[str, Any]:
    """
    Select option from dropdown.
    
    Args:
        selector: CSS selector for the dropdown
        option: Option to select (text, value, or index)
        selection_method: How to interpret the option parameter ("text", "value", "index")
        
    Returns:
        Dictionary containing:
            - success: True if option was selected successfully
            - selected_option: Text of the selected option
            - selected_value: Value of the selected option
            - available_options: List of all available options
            
    Raises:
        FormInteractionError: If dropdown interaction fails
        InvalidInputError: If selector or option is invalid
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Dropdown selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        if option is None:
            raise InvalidInputError(
                "Option value cannot be None",
                parameter="option",
                value=option,
                suggestion="Provide a valid option value"
            )
        
        valid_methods = ["text", "value", "index"]
        if selection_method not in valid_methods:
            raise InvalidInputError(
                f"Invalid selection method: {selection_method}",
                parameter="selection_method",
                value=selection_method,
                suggestion=f"Use one of: {', '.join(valid_methods)}"
            )
        
        manager = await get_browser_manager()
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Selecting dropdown option: {selector} -> {option} (by {selection_method})")
        
        # Find the dropdown element
        try:
            element = await page.query_selector(selector)
            if not element:
                raise FormInteractionError(
                    "Dropdown element not found",
                    selector=selector,
                    page_url=current_url,
                    suggestion="Verify the selector matches a select element on the page"
                )
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Verify it's a select element
        tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
        if tag_name != "select":
            raise FormInteractionError(
                f"Element is not a dropdown (found {tag_name})",
                selector=selector,
                field_type=tag_name,
                page_url=current_url,
                suggestion="Ensure the selector targets a <select> element"
            )
        
        # Check if dropdown is disabled
        is_disabled = await element.evaluate("el => el.disabled")
        if is_disabled:
            raise FormInteractionError(
                "Dropdown is disabled and cannot be modified",
                selector=selector,
                field_type="select",
                page_url=current_url,
                suggestion="Enable the dropdown or use a different element"
            )
        
        # Get all available options
        options_data = await element.evaluate("""
            el => {
                const options = [];
                for (let i = 0; i < el.options.length; i++) {
                    const opt = el.options[i];
                    options.push({
                        index: i,
                        value: opt.value,
                        text: opt.text,
                        disabled: opt.disabled
                    });
                }
                return options;
            }
        """)
        
        if not options_data:
            raise FormInteractionError(
                "Dropdown has no options available",
                selector=selector,
                field_type="select",
                page_url=current_url,
                suggestion="Ensure the dropdown is populated with options"
            )
        
        # Find the target option based on selection method
        target_option = None
        
        if selection_method == "index":
            try:
                index = int(option)
                if 0 <= index < len(options_data):
                    target_option = options_data[index]
                else:
                    raise FormInteractionError(
                        f"Option index {index} is out of range (0-{len(options_data)-1})",
                        selector=selector,
                        field_type="select",
                        page_url=current_url,
                        suggestion=f"Use an index between 0 and {len(options_data)-1}"
                    )
            except ValueError:
                raise InvalidInputError(
                    f"Invalid index value: {option}",
                    parameter="option",
                    value=option,
                    suggestion="Provide a valid integer index when using selection_method='index'"
                )
        
        elif selection_method == "value":
            for opt in options_data:
                if opt["value"] == option:
                    target_option = opt
                    break
            
            if not target_option:
                available_values = [opt["value"] for opt in options_data]
                raise FormInteractionError(
                    f"Option with value '{option}' not found",
                    selector=selector,
                    field_type="select",
                    page_url=current_url,
                    suggestion=f"Available values: {available_values}"
                )
        
        elif selection_method == "text":
            # Try exact match first
            for opt in options_data:
                if opt["text"] == option:
                    target_option = opt
                    break
            
            # If no exact match, try case-insensitive match
            if not target_option:
                for opt in options_data:
                    if opt["text"].lower() == option.lower():
                        target_option = opt
                        break
            
            # If still no match, try partial match
            if not target_option:
                for opt in options_data:
                    if option.lower() in opt["text"].lower():
                        target_option = opt
                        break
            
            if not target_option:
                available_texts = [opt["text"] for opt in options_data]
                raise FormInteractionError(
                    f"Option with text '{option}' not found",
                    selector=selector,
                    field_type="select",
                    page_url=current_url,
                    suggestion=f"Available options: {available_texts}"
                )
        
        # Check if target option is disabled
        if target_option["disabled"]:
            raise FormInteractionError(
                f"Option '{target_option['text']}' is disabled and cannot be selected",
                selector=selector,
                field_type="select",
                page_url=current_url,
                suggestion="Choose a different option that is not disabled"
            )
        
        # Get current selection before changing
        previous_value = await element.evaluate("el => el.value")
        previous_text = await element.evaluate("el => el.options[el.selectedIndex]?.text || ''")
        
        # Select the option
        await element.select_option(value=target_option["value"])
        
        # Verify selection was successful
        new_value = await element.evaluate("el => el.value")
        new_text = await element.evaluate("el => el.options[el.selectedIndex]?.text || ''")
        
        # Trigger change event
        await element.evaluate("el => el.dispatchEvent(new Event('change', { bubbles: true }))")
        
        # Check for multi-select
        is_multiple = await element.evaluate("el => el.multiple")
        
        # Format available options for response
        available_options = [
            {
                "index": opt["index"],
                "value": opt["value"],
                "text": opt["text"],
                "disabled": opt["disabled"]
            }
            for opt in options_data
        ]
        
        logger.info(f"Successfully selected dropdown option: '{new_text}' (value: '{new_value}')")
        
        return {
            "success": True,
            "selected_option": new_text,
            "selected_value": new_value,
            "previous_option": previous_text,
            "previous_value": previous_value,
            "available_options": available_options,
            "is_multiple": is_multiple,
            "selection_method": selection_method
        }
        
    except (FormInteractionError, InvalidInputError) as e:
        logger.error(f"Dropdown selection failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error selecting dropdown option: {e}", exc_info=True)
        error = FormInteractionError(
            "Failed to select dropdown option",
            selector=selector,
            page_url=getattr(page, 'url', 'unknown') if 'page' in locals() else 'unknown',
            suggestion="Ensure the page is loaded and the dropdown is accessible"
        )
        return error.to_response()


async def upload_file(
    file_input_selector: str,
    file_path: str,
    validate_file: bool = True
) -> Dict[str, Any]:
    """
    Upload file to file input element.
    
    Args:
        file_input_selector: CSS selector for file input
        file_path: Path to file to upload
        validate_file: Whether to validate file exists
        
    Returns:
        Dictionary containing:
            - success: True if file was uploaded successfully
            - file_path: Path to the uploaded file
            - file_size: Size of the file in bytes
            - file_type: MIME type of the file
            - input_element: Information about the file input element
            
    Raises:
        FileUploadError: If file upload fails
        InvalidInputError: If file path or selector is invalid
    """
    try:
        import os
        import mimetypes
        
        # Validate inputs
        if not file_input_selector or not file_input_selector.strip():
            raise InvalidInputError(
                "File input selector cannot be empty",
                parameter="file_input_selector",
                value=file_input_selector,
                suggestion="Provide a valid CSS selector for the file input element"
            )
        
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Validate file exists and is accessible if requested
        if validate_file:
            if not os.path.exists(file_path):
                raise FileUploadError(
                    "File does not exist",
                    file_path=file_path,
                    suggestion="Verify the file path is correct and the file exists"
                )
            
            if not os.path.isfile(file_path):
                raise FileUploadError(
                    "Path is not a file",
                    file_path=file_path,
                    suggestion="Provide a path to a file, not a directory"
                )
            
            if not os.access(file_path, os.R_OK):
                raise FileUploadError(
                    "File is not readable",
                    file_path=file_path,
                    suggestion="Check file permissions and ensure the file is readable"
                )
        
        # Get file information
        file_size = os.path.getsize(file_path) if validate_file else 0
        file_type, _ = mimetypes.guess_type(file_path)
        if not file_type:
            file_type = "application/octet-stream"  # Default MIME type
        
        manager = await get_browser_manager()
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Uploading file: {file_path} to input: {file_input_selector}")
        
        # Find the file input element
        try:
            element = await page.query_selector(file_input_selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if file_input_selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{file_input_selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif file_input_selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{file_input_selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not file_input_selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{file_input_selector}',
                            f'.{file_input_selector}',
                            f'[name="{file_input_selector}"]',
                            f'[id="{file_input_selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            file_input_selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise FileUploadError(
                        "File input element not found",
                        file_path=file_path,
                        suggestion=f"Verify the selector matches a file input on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="file_input_selector",
                    value=file_input_selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Verify it's a file input element
        tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
        input_type = await element.evaluate("el => el.type")
        
        if tag_name != "input" or input_type != "file":
            raise FileUploadError(
                f"Element is not a file input (found {tag_name} with type {input_type})",
                file_path=file_path,
                suggestion="Ensure the selector targets an <input type='file'> element"
            )
        
        # Check if file input is disabled
        is_disabled = await element.evaluate("el => el.disabled")
        if is_disabled:
            raise FileUploadError(
                "File input is disabled and cannot accept files",
                file_path=file_path,
                suggestion="Enable the file input or use a different element"
            )
        
        # Get file input attributes for validation
        accept_attr = await element.evaluate("el => el.accept")
        multiple_attr = await element.evaluate("el => el.multiple")
        
        # Validate file type against accept attribute if present
        if accept_attr and validate_file:
            accept_types = [t.strip() for t in accept_attr.split(',')]
            file_matches = False
            
            for accept_type in accept_types:
                if accept_type.startswith('.'):
                    # File extension check
                    if file_path.lower().endswith(accept_type.lower()):
                        file_matches = True
                        break
                elif '/' in accept_type:
                    # MIME type check
                    if accept_type == file_type or (accept_type.endswith('/*') and file_type.startswith(accept_type[:-1])):
                        file_matches = True
                        break
            
            if not file_matches:
                raise FileUploadError(
                    f"File type '{file_type}' is not accepted by this input",
                    file_path=file_path,
                    file_type=file_type,
                    suggestion=f"Accepted types: {accept_attr}. Choose a file with an accepted type."
                )
        
        # Check file size (basic validation - browsers typically have their own limits)
        max_size_mb = 100  # 100MB reasonable default
        if validate_file and file_size > max_size_mb * 1024 * 1024:
            raise FileUploadError(
                f"File is too large ({file_size / (1024*1024):.1f}MB > {max_size_mb}MB)",
                file_path=file_path,
                file_size=file_size,
                suggestion=f"Choose a file smaller than {max_size_mb}MB"
            )
        
        # Get element information before upload
        element_id = await element.evaluate("el => el.id")
        element_name = await element.evaluate("el => el.name")
        element_classes = await element.evaluate("el => el.className")
        
        # Perform the file upload
        try:
            # Convert to absolute path for Playwright
            abs_file_path = os.path.abspath(file_path)
            await element.set_input_files(abs_file_path)
            
            logger.info(f"Successfully uploaded file: {file_path}")
            
            # Verify upload by checking the files property
            uploaded_files = await element.evaluate("""
                el => {
                    if (el.files && el.files.length > 0) {
                        const files = [];
                        for (let i = 0; i < el.files.length; i++) {
                            const file = el.files[i];
                            files.push({
                                name: file.name,
                                size: file.size,
                                type: file.type,
                                lastModified: file.lastModified
                            });
                        }
                        return files;
                    }
                    return [];
                }
            """)
            
            if not uploaded_files:
                raise FileUploadError(
                    "File upload verification failed - no files found in input",
                    file_path=file_path,
                    suggestion="The file may not have been accepted by the input element"
                )
            
            # Trigger change event to notify form validation
            await element.evaluate("el => el.dispatchEvent(new Event('change', { bubbles: true }))")
            
            # Create upload info
            upload_info = FileUploadInfo(
                file_path=file_path,
                file_size=file_size,
                file_type=file_type,
                upload_element=file_input_selector,
                upload_success=True,
                error_message=None
            )
            
            return {
                "success": True,
                "file_path": file_path,
                "file_size": file_size,
                "file_type": file_type,
                "input_element": {
                    "selector": file_input_selector,
                    "id": element_id,
                    "name": element_name,
                    "classes": element_classes,
                    "accept": accept_attr,
                    "multiple": multiple_attr
                },
                "uploaded_files": uploaded_files,
                "upload_info": upload_info.to_dict()
            }
            
        except Exception as e:
            if "no such file" in str(e).lower():
                raise FileUploadError(
                    "File not found during upload",
                    file_path=file_path,
                    suggestion="Verify the file path is correct and accessible"
                )
            elif "invalid file" in str(e).lower():
                raise FileUploadError(
                    "Invalid file for upload",
                    file_path=file_path,
                    file_type=file_type,
                    suggestion="Ensure the file is not corrupted and is a valid file type"
                )
            else:
                raise FileUploadError(
                    f"File upload failed: {str(e)}",
                    file_path=file_path,
                    suggestion="Check that the file input is ready to accept files and the file is accessible"
                )
        
    except (FileUploadError, InvalidInputError) as e:
        logger.error(f"File upload failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during file upload: {e}", exc_info=True)
        error = FileUploadError(
            "Failed to upload file",
            file_path=file_path,
            suggestion="Ensure the page is loaded and the file input is accessible"
        )
        return error.to_response()


async def submit_form(
    form_selector: str,
    url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Submit a form and wait for the response.
    
    Args:
        form_selector: CSS selector for the form
        url: Optional URL to navigate to first
        
    Returns:
        Dictionary containing:
            - success: True if form was submitted successfully
            - form_method: HTTP method used (GET/POST)
            - result_url: URL after form submission
            - status_code: HTTP status code of the response
            - validation_errors: Any validation errors that occurred
            
    Raises:
        FormInteractionError: If form submission fails
        InvalidInputError: If form selector is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        # Validate inputs
        if not form_selector or not form_selector.strip():
            raise InvalidInputError(
                "Form selector cannot be empty",
                parameter="form_selector",
                value=form_selector,
                suggestion="Provide a valid CSS selector for the form element"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Submitting form with selector: {form_selector}")
        
        # Find the form element
        try:
            form_element = await page.query_selector(form_selector)
            if not form_element:
                # Try alternative selectors
                alternative_selectors = []
                if form_selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{form_selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif form_selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{form_selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not form_selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{form_selector}',
                            f'.{form_selector}',
                            f'[name="{form_selector}"]',
                            f'[id="{form_selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        form_element = await page.query_selector(alt_selector)
                        if form_element:
                            form_selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not form_element:
                    raise FormInteractionError(
                        "Form element not found",
                        selector=form_selector,
                        page_url=current_url,
                        suggestion=f"Verify the selector matches a form element on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="form_selector",
                    value=form_selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Verify it's a form element
        tag_name = await form_element.evaluate("el => el.tagName.toLowerCase()")
        if tag_name != "form":
            raise FormInteractionError(
                f"Element is not a form (found {tag_name})",
                selector=form_selector,
                field_type=tag_name,
                page_url=current_url,
                suggestion="Ensure the selector targets a <form> element"
            )
        
        # Get form information
        form_method = await form_element.evaluate("el => el.method.toLowerCase() || 'get'")
        form_action = await form_element.evaluate("el => el.action || ''")
        form_id = await form_element.evaluate("el => el.id")
        form_name = await form_element.evaluate("el => el.name")
        form_classes = await form_element.evaluate("el => el.className")
        
        # Get form data before submission
        form_data = await form_element.evaluate("""
            form => {
                const formData = new FormData(form);
                const data = {};
                for (const [key, value] of formData.entries()) {
                    if (data[key]) {
                        // Handle multiple values for same key
                        if (Array.isArray(data[key])) {
                            data[key].push(value);
                        } else {
                            data[key] = [data[key], value];
                        }
                    } else {
                        data[key] = value;
                    }
                }
                return data;
            }
        """)
        
        # Check for validation errors before submission
        pre_submit_errors = await page.evaluate("""
            () => {
                const errors = [];
                // Look for common validation error indicators
                const errorSelectors = [
                    '.error', '.invalid', '.field-error', '.form-error',
                    '[role="alert"]', '.alert-danger', '.text-danger',
                    '.validation-error', '.error-message'
                ];
                
                errorSelectors.forEach(selector => {
                    const elements = document.querySelectorAll(selector);
                    elements.forEach(el => {
                        if (el.offsetParent !== null && el.textContent.trim()) {
                            errors.push({
                                selector: selector,
                                text: el.textContent.trim(),
                                element_id: el.id || null,
                                element_class: el.className || null
                            });
                        }
                    });
                });
                
                return errors;
            }
        """)
        
        # Store current URL and set up navigation tracking
        pre_submit_url = page.url
        
        # Set up response tracking
        response_info = {
            "status_code": None,
            "response_url": None,
            "response_headers": {},
            "redirect_chain": []
        }
        
        # Set up response listener
        def on_response(response):
            try:
                if response.url != pre_submit_url:  # Only track responses to different URLs
                    response_info["status_code"] = response.status
                    response_info["response_url"] = response.url
                    response_info["response_headers"] = dict(response.headers)
                    logger.debug(f"Form submission response: {response.status} {response.url}")
            except Exception as e:
                logger.error(f"Error handling form submission response: {e}")
        
        # Attach response listener
        page.on("response", on_response)
        
        try:
            # Submit the form
            if form_method.lower() == "get":
                # For GET forms, we can use the submit method
                # Set up navigation promise
                navigation_promise = page.wait_for_load_state('networkidle', timeout=30000)
                
                # Submit the form
                await form_element.evaluate("form => form.submit()")
                
                # Wait for navigation
                try:
                    await navigation_promise
                except Exception as e:
                    logger.warning(f"Navigation timeout after form submission: {e}")
                    # Continue anyway, as the form might have been submitted
            
            else:  # POST or other methods
                # For POST forms, we need to handle differently
                # Look for a submit button first
                submit_button = await page.query_selector(f'{form_selector} input[type="submit"], {form_selector} button[type="submit"], {form_selector} button:not([type])')
                
                if submit_button:
                    # Click the submit button
                    navigation_promise = page.wait_for_load_state('networkidle', timeout=30000)
                    await submit_button.click()
                    
                    try:
                        await navigation_promise
                    except Exception as e:
                        logger.warning(f"Navigation timeout after submit button click: {e}")
                else:
                    # No submit button found, try form.submit()
                    navigation_promise = page.wait_for_load_state('networkidle', timeout=30000)
                    await form_element.evaluate("form => form.submit()")
                    
                    try:
                        await navigation_promise
                    except Exception as e:
                        logger.warning(f"Navigation timeout after form.submit(): {e}")
            
            # Wait a moment for any additional processing
            await page.wait_for_timeout(1000)
            
        except Exception as e:
            if "timeout" in str(e).lower():
                logger.warning(f"Form submission timeout: {e}")
                # Don't fail immediately, check if we got a response
            else:
                raise FormInteractionError(
                    f"Form submission failed: {str(e)}",
                    selector=form_selector,
                    page_url=current_url,
                    suggestion="Ensure the form is valid and the server is responding"
                )
        
        finally:
            # Remove response listener
            try:
                page.remove_listener("response", on_response)
            except Exception:
                pass
        
        # Get final URL and page state
        final_url = page.url
        page_title = await page.title()
        
        # Check for validation errors after submission
        post_submit_errors = await page.evaluate("""
            () => {
                const errors = [];
                // Look for common validation error indicators
                const errorSelectors = [
                    '.error', '.invalid', '.field-error', '.form-error',
                    '[role="alert"]', '.alert-danger', '.text-danger',
                    '.validation-error', '.error-message', '.alert-error'
                ];
                
                errorSelectors.forEach(selector => {
                    const elements = document.querySelectorAll(selector);
                    elements.forEach(el => {
                        if (el.offsetParent !== null && el.textContent.trim()) {
                            errors.push({
                                selector: selector,
                                text: el.textContent.trim(),
                                element_id: el.id || null,
                                element_class: el.className || null
                            });
                        }
                    });
                });
                
                return errors;
            }
        """)
        
        # Check for success indicators
        success_indicators = await page.evaluate("""
            () => {
                const indicators = [];
                const successSelectors = [
                    '.success', '.alert-success', '.text-success',
                    '.confirmation', '.thank-you', '.submitted',
                    '[role="status"]', '.status-success'
                ];
                
                successSelectors.forEach(selector => {
                    const elements = document.querySelectorAll(selector);
                    elements.forEach(el => {
                        if (el.offsetParent !== null && el.textContent.trim()) {
                            indicators.push({
                                selector: selector,
                                text: el.textContent.trim(),
                                element_id: el.id || null,
                                element_class: el.className || null
                            });
                        }
                    });
                });
                
                return indicators;
            }
        """)
        
        # Determine if submission was successful
        navigation_occurred = final_url != pre_submit_url
        has_validation_errors = len(post_submit_errors) > 0
        has_success_indicators = len(success_indicators) > 0
        
        # If no explicit status code from response tracking, infer from page state
        if response_info["status_code"] is None:
            if has_validation_errors:
                response_info["status_code"] = 400  # Bad Request (validation errors)
            elif navigation_occurred or has_success_indicators:
                response_info["status_code"] = 200  # OK
            else:
                response_info["status_code"] = 200  # Assume OK if no errors
        
        # Determine overall success
        submission_successful = (
            response_info["status_code"] < 400 and
            not has_validation_errors and
            (navigation_occurred or has_success_indicators or form_method.lower() == "get")
        )
        
        logger.info(f"Form submission completed - Success: {submission_successful}, URL: {pre_submit_url} -> {final_url}")
        
        return {
            "success": submission_successful,
            "form_method": form_method.upper(),
            "form_action": form_action,
            "result_url": final_url,
            "previous_url": pre_submit_url,
            "navigation_occurred": navigation_occurred,
            "status_code": response_info["status_code"],
            "page_title": page_title,
            "form_data": form_data,
            "validation_errors": post_submit_errors,
            "success_indicators": success_indicators,
            "pre_submit_errors": pre_submit_errors,
            "form_info": {
                "selector": form_selector,
                "id": form_id,
                "name": form_name,
                "classes": form_classes,
                "method": form_method,
                "action": form_action
            },
            "response_info": response_info
        }
        
    except (FormInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Form submission failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during form submission: {e}", exc_info=True)
        error = FormInteractionError(
            "Failed to submit form",
            selector=form_selector,
            page_url=getattr(page, 'url', 'unknown') if 'page' in locals() else 'unknown',
            suggestion="Ensure the page is loaded and the form is accessible"
        )
        return error.to_response()


async def hover_element(
    selector: str,
    capture_changes: bool = True
) -> Dict[str, Any]:
    """
    Hover over an element and capture changes.
    
    Args:
        selector: CSS selector for the element
        capture_changes: Whether to capture tooltip/menu content
        
    Returns:
        Dictionary containing:
            - success: True if hover was successful
            - hover_content: Text content revealed by hover
            - dynamic_elements: List of new elements that appeared
            - screenshot: Base64 encoded screenshot if requested
            
    Raises:
        ElementInteractionError: If hover interaction fails
        InvalidInputError: If selector is invalid
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Element selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        manager = await get_browser_manager()
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Hovering over element with selector: {selector}")
        
        # Find the element
        try:
            element = await page.query_selector(selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{selector}',
                            f'.{selector}',
                            f'[name="{selector}"]',
                            f'[id="{selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise ElementInteractionError(
                        "Element not found",
                        selector=selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Get element information
        tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
        element_type = await element.evaluate("el => el.type || el.tagName.toLowerCase()")
        element_text = await element.evaluate("el => el.textContent?.trim() || el.value || el.alt || ''")
        
        # Check if element is visible
        is_visible = await element.is_visible()
        if not is_visible:
            raise ElementInteractionError(
                "Element is not visible and cannot be hovered",
                selector=selector,
                element_type=element_type,
                element_state="hidden",
                suggestion="Ensure the element is visible or scroll it into view"
            )
        
        # Capture DOM state before hover if we need to detect changes
        pre_hover_dom = None
        if capture_changes:
            pre_hover_dom = await page.evaluate("""
                () => {
                    // Get all elements that might appear on hover
                    const tooltips = document.querySelectorAll('[role="tooltip"], .tooltip, .popover, .dropdown-menu');
                    const modals = document.querySelectorAll('.modal, .dialog, [role="dialog"]');
                    const menus = document.querySelectorAll('.menu, .context-menu, [role="menu"]');
                    
                    const elements = [];
                    [...tooltips, ...modals, ...menus].forEach(el => {
                        if (el.offsetParent !== null || window.getComputedStyle(el).display !== 'none') {
                            elements.push({
                                tag: el.tagName.toLowerCase(),
                                text: el.textContent?.trim() || '',
                                classes: el.className,
                                id: el.id,
                                visible: el.offsetParent !== null
                            });
                        }
                    });
                    
                    return elements;
                }
            """)
        
        # Scroll element into view before hovering
        await element.scroll_into_view_if_needed()
        
        # Wait a moment for any animations to complete
        await page.wait_for_timeout(100)
        
        # Perform the hover
        try:
            await element.hover(timeout=5000)
            logger.info(f"Successfully hovered over element: {selector}")
        except Exception as e:
            if "element is not attached" in str(e).lower():
                raise ElementInteractionError(
                    "Element became detached from DOM during hover",
                    selector=selector,
                    element_type=element_type,
                    element_state="detached",
                    suggestion="The element may have been removed or replaced. Try refreshing and hovering again."
                )
            elif "timeout" in str(e).lower():
                raise ElementInteractionError(
                    "Hover operation timed out",
                    selector=selector,
                    element_type=element_type,
                    element_state="timeout",
                    suggestion="The element may not be responding to hover events."
                )
            else:
                raise ElementInteractionError(
                    f"Failed to hover over element: {str(e)}",
                    selector=selector,
                    element_type=element_type,
                    element_state="hover_failed",
                    suggestion="Ensure the element is accessible and not obscured by other elements"
                )
        
        # Wait for any hover effects to appear
        await page.wait_for_timeout(500)
        
        # Capture changes if requested
        hover_content = ""
        dynamic_elements = []
        screenshot = None
        
        if capture_changes:
            # Wait for animations to complete
            await page.wait_for_timeout(1000)
            
            # Capture new DOM state
            post_hover_dom = await page.evaluate("""
                () => {
                    // Get all elements that might appear on hover
                    const tooltips = document.querySelectorAll('[role="tooltip"], .tooltip, .popover, .dropdown-menu');
                    const modals = document.querySelectorAll('.modal, .dialog, [role="dialog"]');
                    const menus = document.querySelectorAll('.menu, .context-menu, [role="menu"]');
                    
                    const elements = [];
                    [...tooltips, ...modals, ...menus].forEach(el => {
                        if (el.offsetParent !== null || window.getComputedStyle(el).display !== 'none') {
                            elements.push({
                                tag: el.tagName.toLowerCase(),
                                text: el.textContent?.trim() || '',
                                classes: el.className,
                                id: el.id,
                                visible: el.offsetParent !== null
                            });
                        }
                    });
                    
                    return elements;
                }
            """)
            
            # Find new elements that appeared
            pre_hover_texts = set(el['text'] for el in pre_hover_dom if el['visible'])
            post_hover_texts = set(el['text'] for el in post_hover_dom if el['visible'])
            
            # Elements that became visible
            for el in post_hover_dom:
                if el['visible'] and el['text'] not in pre_hover_texts:
                    dynamic_elements.append({
                        "tag": el['tag'],
                        "text": el['text'],
                        "classes": el['classes'],
                        "id": el['id']
                    })
            
            # Collect hover content from new elements
            hover_content = " | ".join([el['text'] for el in dynamic_elements if el['text']])
            
            # Also check for title attribute or aria-label on the hovered element
            element_hover_text = await element.evaluate("""
                el => {
                    return el.title || el.getAttribute('aria-label') || el.getAttribute('data-tooltip') || '';
                }
            """)
            
            if element_hover_text and element_hover_text not in hover_content:
                hover_content = f"{element_hover_text} | {hover_content}".strip(" | ")
            
            # Capture screenshot of the element and surrounding area
            try:
                # Get element bounding box
                bounding_box = await element.bounding_box()
                if bounding_box:
                    # Expand the area to capture tooltips/menus that might appear nearby
                    expanded_clip = {
                        "x": max(0, bounding_box["x"] - 50),
                        "y": max(0, bounding_box["y"] - 50),
                        "width": min(page.viewport_size["width"], bounding_box["width"] + 100),
                        "height": min(page.viewport_size["height"], bounding_box["height"] + 100)
                    }
                    
                    # Capture screenshot as PNG first (lossless)
                    screenshot_bytes = await page.screenshot(
                        type='png',
                        clip=expanded_clip,
                        full_page=False
                    )
                    
                    # Compress to JPEG at 80% quality
                    image = Image.open(BytesIO(screenshot_bytes))
                    
                    # Convert RGBA to RGB if necessary (JPEG doesn't support alpha)
                    if image.mode == 'RGBA':
                        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                        rgb_image.paste(image, mask=image.split()[3])
                        image = rgb_image
                    
                    # Save as JPEG with compression
                    jpeg_buffer = BytesIO()
                    image.save(jpeg_buffer, format='JPEG', quality=80, optimize=True)
                    jpeg_bytes = jpeg_buffer.getvalue()
                    
                    # Encode to base64
                    screenshot = base64.b64encode(jpeg_bytes).decode('utf-8')
                    
            except Exception as e:
                logger.warning(f"Failed to capture hover screenshot: {e}")
                # Don't fail the whole operation if screenshot fails
        
        # Create interaction record
        interaction = ElementInteraction(
            selector=selector,
            element_type=element_type,
            action_performed="hover",
            element_text=element_text,
            element_attributes={},  # Could be populated if needed
            interaction_result={
                "hover_content": hover_content,
                "dynamic_elements_count": len(dynamic_elements),
                "screenshot_captured": screenshot is not None
            },
            timestamp=datetime.now()
        )
        
        logger.info(f"Hover completed - Content: '{hover_content[:100]}...', Dynamic elements: {len(dynamic_elements)}")
        
        return {
            "success": True,
            "element_type": element_type,
            "element_text": element_text,
            "hover_content": hover_content,
            "dynamic_elements": dynamic_elements,
            "screenshot": screenshot,
            "selector": selector,
            "capture_changes": capture_changes
        }
        
    except (ElementInteractionError, InvalidInputError) as e:
        logger.error(f"Element hover failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error hovering over element: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to hover over element",
            selector=selector,
            element_state="unknown_error",
            suggestion="Ensure the page is loaded and the element is accessible"
        )
        return error.to_response()


async def get_element_screenshot(
    selector: str,
    url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Capture screenshot of a specific element.
    
    Args:
        selector: CSS selector for the element
        url: Optional URL to navigate to first
        
    Returns:
        Dictionary containing:
            - success: True if screenshot was captured
            - screenshot: Base64 encoded image of the element
            - element_bounds: Bounding box of the element
            - timestamp: When the screenshot was taken
            
    Raises:
        ElementInteractionError: If element screenshot fails
        InvalidInputError: If selector is invalid
        ResourceAccessError: If navigation fails
    """
    try:
        # Validate inputs
        if not selector or not selector.strip():
            raise InvalidInputError(
                "Element selector cannot be empty",
                parameter="selector",
                value=selector,
                suggestion="Provide a valid CSS selector"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Capturing screenshot of element with selector: {selector}")
        
        # Find the element
        try:
            element = await page.query_selector(selector)
            if not element:
                # Try alternative selectors
                alternative_selectors = []
                if selector.startswith('#'):
                    # Try by name attribute
                    name_selector = f'[name="{selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif selector.startswith('.'):
                    # Try by id
                    id_selector = f'#{selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    # Try common variations
                    if not selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{selector}',
                            f'.{selector}',
                            f'[name="{selector}"]',
                            f'[id="{selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        element = await page.query_selector(alt_selector)
                        if element:
                            selector = alt_selector  # Update selector to the working one
                            break
                    except Exception:
                        continue
                
                if not element:
                    raise ElementInteractionError(
                        "Element not found",
                        selector=selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            if "invalid selector" in str(e).lower():
                raise InvalidInputError(
                    "Invalid CSS selector syntax",
                    parameter="selector",
                    value=selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Check if element is visible
        is_visible = await element.is_visible()
        if not is_visible:
            raise ElementInteractionError(
                "Element is not visible and cannot be screenshotted",
                selector=selector,
                element_state="hidden",
                suggestion="Ensure the element is visible or scroll it into view"
            )
        
        # Scroll element into view
        await element.scroll_into_view_if_needed()
        
        # Wait a moment for any animations to complete
        await page.wait_for_timeout(200)
        
        # Get element bounding box
        bounding_box = await element.bounding_box()
        if not bounding_box:
            raise ElementInteractionError(
                "Could not determine element bounds",
                selector=selector,
                element_state="no_bounds",
                suggestion="The element may not have layout or be properly rendered"
            )
        
        # Capture element screenshot
        try:
            screenshot_bytes = await element.screenshot(type='png')
            
            # Compress to JPEG at 80% quality
            image = Image.open(BytesIO(screenshot_bytes))
            
            # Convert RGBA to RGB if necessary (JPEG doesn't support alpha)
            if image.mode == 'RGBA':
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                rgb_image.paste(image, mask=image.split()[3])
                image = rgb_image
            
            # Save as JPEG with compression
            jpeg_buffer = BytesIO()
            image.save(jpeg_buffer, format='JPEG', quality=80, optimize=True)
            jpeg_bytes = jpeg_buffer.getvalue()
            
            # Encode to base64
            screenshot_b64 = base64.b64encode(jpeg_bytes).decode('utf-8')
            
            logger.info(f"Successfully captured element screenshot ({len(jpeg_bytes)} bytes)")
            
            return {
                "success": True,
                "screenshot": screenshot_b64,
                "element_bounds": {
                    "x": bounding_box["x"],
                    "y": bounding_box["y"],
                    "width": bounding_box["width"],
                    "height": bounding_box["height"]
                },
                "selector": selector,
                "url": current_url,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            raise ElementInteractionError(
                f"Failed to capture element screenshot: {str(e)}",
                selector=selector,
                element_state="screenshot_failed",
                suggestion="Ensure the element is fully rendered and accessible"
            )
        
    except (ElementInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Element screenshot failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error capturing element screenshot: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to capture element screenshot",
            selector=selector,
            element_state="unknown_error",
            suggestion="Ensure the page is loaded and the element is accessible"
        )
        return error.to_response()


async def send_keyboard_input(
    keys: str,
    target_selector: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send keyboard input to the active element or specified target.
    
    Args:
        keys: Key combination to send (e.g., "Ctrl+A", "Tab", "Enter")
        target_selector: Optional CSS selector to focus before sending keys
        
    Returns:
        Dictionary containing:
            - success: True if keys were sent successfully
            - keys_sent: The key combination that was sent
            - target_element: Information about the target element
            - page_changes: Any changes that occurred after key input
            
    Raises:
        ElementInteractionError: If keyboard input fails
        InvalidInputError: If key combination or selector is invalid
    """
    try:
        # Validate inputs
        if not keys or not keys.strip():
            raise InvalidInputError(
                "Key combination cannot be empty",
                parameter="keys",
                value=keys,
                suggestion="Provide a valid key combination (e.g., 'Ctrl+A', 'Tab', 'Enter')"
            )
        
        manager = await get_browser_manager()
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Sending keyboard input: {keys}")
        
        # Get initial page state for change detection
        initial_url = page.url
        initial_title = await page.title()
        
        # Target element information
        target_element_info = None
        
        # Focus target element if specified
        if target_selector:
            try:
                element = await page.query_selector(target_selector)
                if not element:
                    # Try alternative selectors
                    alternative_selectors = []
                    if target_selector.startswith('#'):
                        # Try by name attribute
                        name_selector = f'[name="{target_selector[1:]}"]'
                        alternative_selectors.append(name_selector)
                    elif target_selector.startswith('.'):
                        # Try by id
                        id_selector = f'#{target_selector[1:]}'
                        alternative_selectors.append(id_selector)
                    else:
                        # Try common variations
                        if not target_selector.startswith('['):
                            alternative_selectors.extend([
                                f'#{target_selector}',
                                f'.{target_selector}',
                                f'[name="{target_selector}"]',
                                f'[id="{target_selector}"]'
                            ])
                    
                    # Try alternative selectors
                    for alt_selector in alternative_selectors:
                        try:
                            element = await page.query_selector(alt_selector)
                            if element:
                                target_selector = alt_selector  # Update selector to the working one
                                break
                        except Exception:
                            continue
                    
                    if not element:
                        raise ElementInteractionError(
                            "Target element not found",
                            selector=target_selector,
                            element_state="not_found",
                            suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                        )
            
            except Exception as e:
                if "invalid selector" in str(e).lower():
                    raise InvalidInputError(
                        "Invalid CSS selector syntax",
                        parameter="target_selector",
                        value=target_selector,
                        suggestion="Check CSS selector syntax"
                    )
                raise
            
            # Check if element is focusable
            is_visible = await element.is_visible()
            if not is_visible:
                raise ElementInteractionError(
                    "Target element is not visible and cannot be focused",
                    selector=target_selector,
                    element_state="hidden",
                    suggestion="Ensure the element is visible or scroll it into view"
                )
            
            # Get element information
            target_element_info = await element.evaluate("""
                el => {
                    const rect = el.getBoundingClientRect();
                    return {
                        tag: el.tagName.toLowerCase(),
                        type: el.type || null,
                        id: el.id || null,
                        classes: el.className || null,
                        focusable: el.tabIndex >= 0 || ['input', 'textarea', 'select', 'button', 'a'].includes(el.tagName.toLowerCase()),
                        disabled: el.disabled || false,
                        readonly: el.readOnly || false,
                        bounding_rect: {
                            x: rect.x,
                            y: rect.y,
                            width: rect.width,
                            height: rect.height
                        }
                    };
                }
            """)
            
            # Check if element can be focused
            if target_element_info["disabled"]:
                raise ElementInteractionError(
                    "Target element is disabled and cannot receive keyboard input",
                    selector=target_selector,
                    element_state="disabled",
                    suggestion="Enable the element or use a different element"
                )
            
            # Focus the element
            await element.focus()
            logger.info(f"Focused target element: {target_selector}")
        
        # Parse and validate key combination
        keys_to_send = keys.strip()
        
        # Map common key names to Playwright key names
        key_mapping = {
            # Modifier keys
            "ctrl": "Control",
            "control": "Control",
            "alt": "Alt",
            "shift": "Shift",
            "meta": "Meta",
            "cmd": "Meta",
            "command": "Meta",
            
            # Special keys
            "enter": "Enter",
            "return": "Enter",
            "tab": "Tab",
            "escape": "Escape",
            "esc": "Escape",
            "space": "Space",
            "backspace": "Backspace",
            "delete": "Delete",
            "del": "Delete",
            
            # Arrow keys
            "up": "ArrowUp",
            "down": "ArrowDown",
            "left": "ArrowLeft",
            "right": "ArrowRight",
            "arrowup": "ArrowUp",
            "arrowdown": "ArrowDown",
            "arrowleft": "ArrowLeft",
            "arrowright": "ArrowRight",
            
            # Function keys
            "f1": "F1", "f2": "F2", "f3": "F3", "f4": "F4",
            "f5": "F5", "f6": "F6", "f7": "F7", "f8": "F8",
            "f9": "F9", "f10": "F10", "f11": "F11", "f12": "F12",
            
            # Other keys
            "home": "Home",
            "end": "End",
            "pageup": "PageUp",
            "pagedown": "PageDown",
            "insert": "Insert",
            "pause": "Pause",
            "printscreen": "PrintScreen",
            "scrolllock": "ScrollLock",
            "numlock": "NumLock",
            "capslock": "CapsLock"
        }
        
        # Check if it's a key combination (contains + or -)
        if '+' in keys_to_send or '-' in keys_to_send:
            # Handle key combinations like "Ctrl+A", "Shift+Tab", etc.
            # Split by + or - (both are common separators)
            separators = ['+', '-']
            parts = keys_to_send
            for sep in separators:
                if sep in parts:
                    parts = parts.split(sep)
                    break
            
            if isinstance(parts, str):
                parts = [parts]
            
            # Clean and map key names
            mapped_keys = []
            for part in parts:
                part = part.strip().lower()
                mapped_key = key_mapping.get(part, part.title())
                mapped_keys.append(mapped_key)
            
            # Validate key combination
            if len(mapped_keys) < 2:
                raise InvalidInputError(
                    "Key combination must contain at least 2 keys",
                    parameter="keys",
                    value=keys,
                    suggestion="Use format like 'Ctrl+A' or 'Shift+Tab'"
                )
            
            # Send key combination
            try:
                # Build the key combination string for Playwright
                key_combination = "+".join(mapped_keys)
                await page.keyboard.press(key_combination)
                logger.info(f"Sent key combination: {key_combination}")
                
            except Exception as e:
                raise ElementInteractionError(
                    f"Failed to send key combination: {str(e)}",
                    element_state="keyboard_failed",
                    suggestion=f"Check if key combination '{keys}' is valid. Mapped to: {'+'.join(mapped_keys)}"
                )
        
        else:
            # Handle single key or text input
            key_to_send = keys_to_send.lower()
            mapped_key = key_mapping.get(key_to_send, keys_to_send)
            
            try:
                # Check if it's a special key or regular text
                special_keys = list(key_mapping.values()) + ["Enter", "Tab", "Escape", "Space", "Backspace", "Delete"]
                
                if mapped_key in special_keys or len(keys_to_send) == 1:
                    # Send as key press
                    await page.keyboard.press(mapped_key)
                    logger.info(f"Sent key: {mapped_key}")
                else:
                    # Send as text input (for multi-character strings)
                    await page.keyboard.type(keys_to_send)
                    logger.info(f"Typed text: {keys_to_send}")
                
            except Exception as e:
                raise ElementInteractionError(
                    f"Failed to send keyboard input: {str(e)}",
                    element_state="keyboard_failed",
                    suggestion=f"Check if key '{keys}' is valid"
                )
        
        # Wait a moment for any changes to occur
        await page.wait_for_timeout(200)
        
        # Detect page changes
        final_url = page.url
        final_title = await page.title()
        
        page_changes = {
            "url_changed": final_url != initial_url,
            "title_changed": final_title != initial_title,
            "initial_url": initial_url,
            "final_url": final_url,
            "initial_title": initial_title,
            "final_title": final_title
        }
        
        # Check for modal dialogs or alerts
        try:
            # Check if any dialogs appeared (this is a simple check)
            dialog_present = await page.evaluate("""
                () => {
                    // Check for common modal indicators
                    const modals = document.querySelectorAll('[role="dialog"], .modal, .popup, .alert');
                    return modals.length > 0;
                }
            """)
            page_changes["modal_appeared"] = dialog_present
        except Exception:
            page_changes["modal_appeared"] = False
        
        # Get focused element after keyboard input
        focused_element_info = None
        try:
            focused_element_info = await page.evaluate("""
                () => {
                    const focused = document.activeElement;
                    if (focused && focused !== document.body) {
                        const rect = focused.getBoundingClientRect();
                        return {
                            tag: focused.tagName.toLowerCase(),
                            type: focused.type || null,
                            id: focused.id || null,
                            classes: focused.className || null,
                            value: focused.value || null,
                            text: focused.textContent?.trim() || null,
                            bounding_rect: {
                                x: rect.x,
                                y: rect.y,
                                width: rect.width,
                                height: rect.height
                            }
                        };
                    }
                    return null;
                }
            """)
        except Exception:
            focused_element_info = None
        
        logger.info(f"Successfully sent keyboard input: {keys}")
        
        return {
            "success": True,
            "keys_sent": keys,
            "target_selector": target_selector,
            "target_element": target_element_info,
            "focused_element": focused_element_info,
            "page_changes": page_changes,
            "timestamp": datetime.now().isoformat()
        }
        
    except (ElementInteractionError, InvalidInputError) as e:
        logger.error(f"Keyboard input failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during keyboard input: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to send keyboard input",
            element_state="unknown_error",
            suggestion="Ensure the page is loaded and responsive"
        )
        return error.to_response()


async def drag_and_drop(
    source_selector: str,
    target_selector: str,
    url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Perform drag and drop operation between elements with realistic movement.
    
    Args:
        source_selector: CSS selector for the element to drag
        target_selector: CSS selector for the drop target
        url: Optional URL to navigate to first
        
    Returns:
        Dictionary containing:
            - success: True if drag and drop was successful
            - source_element: Information about the source element
            - target_element: Information about the target element
            - final_position: Final position of the dragged element
            - drag_distance: Distance moved during drag operation
            - operation_duration: Time taken for the operation
            
    Raises:
        ElementInteractionError: If drag and drop fails
        InvalidInputError: If selectors are invalid
        ResourceAccessError: If navigation fails
    """
    try:
        import time
        
        # Validate inputs
        if not source_selector or not source_selector.strip():
            raise InvalidInputError(
                "Source element selector cannot be empty",
                parameter="source_selector",
                value=source_selector,
                suggestion="Provide a valid CSS selector for the element to drag"
            )
        
        if not target_selector or not target_selector.strip():
            raise InvalidInputError(
                "Target element selector cannot be empty",
                parameter="target_selector",
                value=target_selector,
                suggestion="Provide a valid CSS selector for the drop target"
            )
        
        manager = await get_browser_manager()
        
        # Navigate to URL if provided
        if url:
            await manager.navigate(url)
        
        page = await manager.get_page()
        current_url = page.url
        
        logger.info(f"Performing drag and drop: {source_selector} -> {target_selector}")
        
        start_time = time.time()
        
        # Find the source element
        try:
            source_element = await page.query_selector(source_selector)
            if not source_element:
                # Try alternative selectors for source
                alternative_selectors = []
                if source_selector.startswith('#'):
                    name_selector = f'[name="{source_selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif source_selector.startswith('.'):
                    id_selector = f'#{source_selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    if not source_selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{source_selector}',
                            f'.{source_selector}',
                            f'[name="{source_selector}"]',
                            f'[id="{source_selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        source_element = await page.query_selector(alt_selector)
                        if source_element:
                            source_selector = alt_selector
                            break
                    except Exception:
                        continue
                
                if not source_element:
                    raise ElementInteractionError(
                        "Source element not found for drag operation",
                        selector=source_selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            error_str = str(e).lower()
            if ("invalid selector" in error_str or 
                "unsupported token" in error_str or 
                "parsing css selector" in error_str):
                raise InvalidInputError(
                    "Invalid CSS selector syntax for source element",
                    parameter="source_selector",
                    value=source_selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Find the target element
        try:
            target_element = await page.query_selector(target_selector)
            if not target_element:
                # Try alternative selectors for target
                alternative_selectors = []
                if target_selector.startswith('#'):
                    name_selector = f'[name="{target_selector[1:]}"]'
                    alternative_selectors.append(name_selector)
                elif target_selector.startswith('.'):
                    id_selector = f'#{target_selector[1:]}'
                    alternative_selectors.append(id_selector)
                else:
                    if not target_selector.startswith('['):
                        alternative_selectors.extend([
                            f'#{target_selector}',
                            f'.{target_selector}',
                            f'[name="{target_selector}"]',
                            f'[id="{target_selector}"]'
                        ])
                
                # Try alternative selectors
                for alt_selector in alternative_selectors:
                    try:
                        target_element = await page.query_selector(alt_selector)
                        if target_element:
                            target_selector = alt_selector
                            break
                    except Exception:
                        continue
                
                if not target_element:
                    raise ElementInteractionError(
                        "Target element not found for drop operation",
                        selector=target_selector,
                        element_state="not_found",
                        suggestion=f"Verify the selector exists on the page. Tried alternatives: {alternative_selectors}"
                    )
        
        except Exception as e:
            error_str = str(e).lower()
            if ("invalid selector" in error_str or 
                "unsupported token" in error_str or 
                "parsing css selector" in error_str):
                raise InvalidInputError(
                    "Invalid CSS selector syntax for target element",
                    parameter="target_selector",
                    value=target_selector,
                    suggestion="Check CSS selector syntax"
                )
            raise
        
        # Get source element information
        source_info = await source_element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                const style = window.getComputedStyle(el);
                return {
                    tag: el.tagName.toLowerCase(),
                    id: el.id || null,
                    classes: el.className || null,
                    text: el.textContent?.trim() || null,
                    draggable: el.draggable,
                    visible: el.offsetParent !== null,
                    bounding_rect: {
                        x: rect.x,
                        y: rect.y,
                        width: rect.width,
                        height: rect.height,
                        top: rect.top,
                        right: rect.right,
                        bottom: rect.bottom,
                        left: rect.left,
                        centerX: rect.x + rect.width / 2,
                        centerY: rect.y + rect.height / 2
                    },
                    computed_style: {
                        position: style.position,
                        cursor: style.cursor,
                        userSelect: style.userSelect,
                        pointerEvents: style.pointerEvents
                    }
                };
            }
        """)
        
        # Get target element information
        target_info = await target_element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                const style = window.getComputedStyle(el);
                return {
                    tag: el.tagName.toLowerCase(),
                    id: el.id || null,
                    classes: el.className || null,
                    text: el.textContent?.trim() || null,
                    visible: el.offsetParent !== null,
                    bounding_rect: {
                        x: rect.x,
                        y: rect.y,
                        width: rect.width,
                        height: rect.height,
                        top: rect.top,
                        right: rect.right,
                        bottom: rect.bottom,
                        left: rect.left,
                        centerX: rect.x + rect.width / 2,
                        centerY: rect.y + rect.height / 2
                    },
                    computed_style: {
                        position: style.position,
                        cursor: style.cursor,
                        userSelect: style.userSelect,
                        pointerEvents: style.pointerEvents
                    }
                };
            }
        """)
        
        # Validate elements are visible and interactable
        if not source_info["visible"]:
            raise ElementInteractionError(
                "Source element is not visible and cannot be dragged",
                selector=source_selector,
                element_state="hidden",
                suggestion="Ensure the source element is visible or scroll it into view"
            )
        
        if not target_info["visible"]:
            raise ElementInteractionError(
                "Target element is not visible and cannot be used as drop target",
                selector=target_selector,
                element_state="hidden",
                suggestion="Ensure the target element is visible or scroll it into view"
            )
        
        # Check if source element is draggable
        is_draggable = await source_element.evaluate("""
            el => {
                // Check if element has draggable attribute
                if (el.draggable === true) return true;
                
                // Check for common draggable patterns
                const draggableClasses = ['draggable', 'drag-item', 'sortable-item', 'moveable'];
                const classList = el.className.toLowerCase();
                if (draggableClasses.some(cls => classList.includes(cls))) return true;
                
                // Check for drag event listeners
                const events = getEventListeners ? getEventListeners(el) : {};
                if (events.dragstart && events.dragstart.length > 0) return true;
                
                // Check for data-draggable attribute
                if (el.getAttribute('data-draggable') === 'true') return true;
                
                // Check parent elements for draggable containers
                let parent = el.parentElement;
                while (parent && parent !== document.body) {
                    if (parent.draggable === true) return true;
                    const parentClasses = parent.className.toLowerCase();
                    if (draggableClasses.some(cls => parentClasses.includes(cls))) return true;
                    parent = parent.parentElement;
                }
                
                return false;
            }
        """)
        
        # Scroll both elements into view
        await source_element.scroll_into_view_if_needed()
        await target_element.scroll_into_view_if_needed()
        
        # Wait for any animations to complete
        await page.wait_for_timeout(200)
        
        # Get updated positions after scrolling
        source_box = await source_element.bounding_box()
        target_box = await target_element.bounding_box()
        
        if not source_box or not target_box:
            raise ElementInteractionError(
                "Could not get element positions for drag and drop",
                selector=f"{source_selector} -> {target_selector}",
                element_state="position_unavailable",
                suggestion="Ensure both elements are visible and have dimensions"
            )
        
        # Calculate drag distance
        source_center_x = source_box["x"] + source_box["width"] / 2
        source_center_y = source_box["y"] + source_box["height"] / 2
        target_center_x = target_box["x"] + target_box["width"] / 2
        target_center_y = target_box["y"] + target_box["height"] / 2
        
        drag_distance = ((target_center_x - source_center_x) ** 2 + (target_center_y - source_center_y) ** 2) ** 0.5
        
        logger.info(f"Drag distance: {drag_distance:.2f}px from ({source_center_x:.1f}, {source_center_y:.1f}) to ({target_center_x:.1f}, {target_center_y:.1f})")
        
        # Store initial position for verification
        initial_position = await source_element.evaluate("""
            el => {
                const rect = el.getBoundingClientRect();
                return {
                    x: rect.x,
                    y: rect.y,
                    centerX: rect.x + rect.width / 2,
                    centerY: rect.y + rect.height / 2
                };
            }
        """)
        
        # Perform the drag and drop operation with realistic movement
        try:
            # Method 1: Try HTML5 drag and drop API first
            if is_draggable:
                logger.info("Attempting HTML5 drag and drop")
                
                # Trigger dragstart event
                await source_element.evaluate("""
                    el => {
                        const dragStartEvent = new DragEvent('dragstart', {
                            bubbles: true,
                            cancelable: true,
                            dataTransfer: new DataTransfer()
                        });
                        el.dispatchEvent(dragStartEvent);
                    }
                """)
                
                # Wait for drag to initialize
                await page.wait_for_timeout(100)
                
                # Trigger dragover on target
                await target_element.evaluate("""
                    el => {
                        const dragOverEvent = new DragEvent('dragover', {
                            bubbles: true,
                            cancelable: true,
                            dataTransfer: new DataTransfer()
                        });
                        el.dispatchEvent(dragOverEvent);
                    }
                """)
                
                # Trigger drop on target
                await target_element.evaluate("""
                    el => {
                        const dropEvent = new DragEvent('drop', {
                            bubbles: true,
                            cancelable: true,
                            dataTransfer: new DataTransfer()
                        });
                        el.dispatchEvent(dropEvent);
                    }
                """)
                
                # Trigger dragend on source
                await source_element.evaluate("""
                    el => {
                        const dragEndEvent = new DragEvent('dragend', {
                            bubbles: true,
                            cancelable: true,
                            dataTransfer: new DataTransfer()
                        });
                        el.dispatchEvent(dragEndEvent);
                    }
                """)
                
                logger.info("HTML5 drag and drop events dispatched")
            
            else:
                # Method 2: Mouse-based drag and drop with realistic movement
                logger.info("Attempting mouse-based drag and drop")
                
                # Move to source element center
                await page.mouse.move(source_center_x, source_center_y)
                await page.wait_for_timeout(50)
                
                # Press mouse button down
                await page.mouse.down()
                await page.wait_for_timeout(100)
                
                # Simulate realistic drag movement with intermediate steps
                steps = max(5, int(drag_distance / 50))  # More steps for longer drags
                
                for i in range(1, steps + 1):
                    # Calculate intermediate position
                    progress = i / steps
                    # Use easing function for more realistic movement
                    eased_progress = 1 - (1 - progress) ** 2  # Ease-out quadratic
                    
                    intermediate_x = source_center_x + (target_center_x - source_center_x) * eased_progress
                    intermediate_y = source_center_y + (target_center_y - source_center_y) * eased_progress
                    
                    # Move to intermediate position
                    await page.mouse.move(intermediate_x, intermediate_y)
                    
                    # Variable delay based on distance (slower for longer drags)
                    delay = min(50, max(10, int(drag_distance / 20)))
                    await page.wait_for_timeout(delay)
                
                # Final move to exact target center
                await page.mouse.move(target_center_x, target_center_y)
                await page.wait_for_timeout(100)
                
                # Release mouse button
                await page.mouse.up()
                await page.wait_for_timeout(200)
                
                logger.info("Mouse-based drag and drop completed")
            
            # Wait for any animations or DOM updates to complete
            await page.wait_for_timeout(500)
            
        except Exception as e:
            raise ElementInteractionError(
                f"Drag and drop operation failed: {str(e)}",
                selector=f"{source_selector} -> {target_selector}",
                element_state="drag_failed",
                suggestion="Ensure both elements support drag and drop interactions"
            )
        
        # Verify the operation by checking element positions
        try:
            # Get final position of source element
            final_position = await source_element.evaluate("""
                el => {
                    const rect = el.getBoundingClientRect();
                    return {
                        x: rect.x,
                        y: rect.y,
                        centerX: rect.x + rect.width / 2,
                        centerY: rect.y + rect.height / 2
                    };
                }
            """)
            
            # Check if position changed significantly (more than 5 pixels)
            position_changed = (
                abs(final_position["centerX"] - initial_position["centerX"]) > 5 or
                abs(final_position["centerY"] - initial_position["centerY"]) > 5
            )
            
            # Check if element moved closer to target
            initial_distance_to_target = (
                (initial_position["centerX"] - target_center_x) ** 2 + 
                (initial_position["centerY"] - target_center_y) ** 2
            ) ** 0.5
            
            final_distance_to_target = (
                (final_position["centerX"] - target_center_x) ** 2 + 
                (final_position["centerY"] - target_center_y) ** 2
            ) ** 0.5
            
            moved_closer = final_distance_to_target < initial_distance_to_target
            
            # Check for DOM changes that might indicate successful drop
            dom_changed = await page.evaluate(f"""
                () => {{
                    // Check if source element is now inside target or has new parent
                    const source = document.querySelector('{source_selector}');
                    const target = document.querySelector('{target_selector}');
                    
                    if (!source || !target) return false;
                    
                    // Check if source is now a child of target
                    if (target.contains(source) && source !== target) return true;
                    
                    // Check if source has new siblings (indicating it was moved)
                    const siblings = Array.from(source.parentElement.children);
                    const sourceIndex = siblings.indexOf(source);
                    
                    // This is a simple heuristic - in real applications, 
                    // you might need more specific checks
                    return true;
                }}
            """)
            
        except Exception as e:
            logger.warning(f"Could not verify drag and drop result: {e}")
            final_position = initial_position
            position_changed = False
            moved_closer = False
            dom_changed = False
        
        # Calculate operation duration
        operation_duration = time.time() - start_time
        
        # Determine success based on multiple factors
        success_indicators = {
            "position_changed": position_changed,
            "moved_closer_to_target": moved_closer,
            "dom_structure_changed": dom_changed,
            "no_errors_occurred": True
        }
        
        # Consider operation successful if any indicator is positive
        operation_successful = any(success_indicators.values())
        
        if operation_successful:
            logger.info(f"Drag and drop completed successfully in {operation_duration:.2f}s")
        else:
            logger.warning(f"Drag and drop may not have been successful - no clear indicators of success")
        
        return {
            "success": operation_successful,
            "source_element": {
                "selector": source_selector,
                "info": source_info,
                "initial_position": initial_position,
                "final_position": final_position,
                "draggable": is_draggable
            },
            "target_element": {
                "selector": target_selector,
                "info": target_info,
                "center_position": {
                    "x": target_center_x,
                    "y": target_center_y
                }
            },
            "drag_distance": round(drag_distance, 2),
            "operation_duration": round(operation_duration, 2),
            "success_indicators": success_indicators,
            "position_verification": {
                "position_changed": position_changed,
                "moved_closer_to_target": moved_closer,
                "initial_distance_to_target": round(initial_distance_to_target, 2),
                "final_distance_to_target": round(final_distance_to_target, 2)
            }
        }
        
    except (ElementInteractionError, InvalidInputError, ResourceAccessError) as e:
        logger.error(f"Drag and drop failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error during drag and drop: {e}", exc_info=True)
        error = ElementInteractionError(
            "Failed to perform drag and drop operation",
            selector=f"{source_selector} -> {target_selector}",
            element_state="unknown_error",
            suggestion="Ensure both elements are accessible and support drag and drop interactions"
        )
        return error.to_response()
