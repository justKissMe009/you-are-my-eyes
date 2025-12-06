# Design Document

## Overview

The "you-are-my-eyes" MCP server is a Python-based Model Context Protocol implementation that provides AI assistants with access to visual and contextual information from corporate environments. The server exposes a set of MCP tools that enable browser automation, document parsing, log retrieval, and system monitoring capabilities. The architecture prioritizes simplicity, minimal dependencies, and hackathon-friendly implementation speed while maintaining production-ready error handling and security practices.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "AI Assistant Environment"
        A[GitHub Copilot / Kiro]
    end
    
    subgraph "MCP Server"
        B[MCP Protocol Handler]
        B --> C[Tool Registry]
        C --> D[Browser Tools]
        C --> E[Document Tools]
        C --> F[Log Tools]
        C --> G[System Tools]
    end
    
    subgraph "External Resources"
        H[Web Browser]
        I[PDF Files]
        J[Local Logs]
        K[Remote Servers]
        L[System Clipboard]
    end
    
    A <-->|MCP Protocol| B
    D <--> H
    E <--> I
    F <--> J
    F <--> K
    G <--> L
```

### Technology Stack

- **Language**: Python 3.10+ (widely available in corporate environments)
- **MCP Framework**: `fastmcp` - Simplified MCP framework with decorator-based tool registration
- **Browser Automation**: Playwright (headless browser control)
- **PDF Processing**: PyPDF2 (text extraction)
- **SSH Access**: paramiko (remote log retrieval)
- **Clipboard**: pyperclip (cross-platform clipboard access)
- **Image Processing**: Pillow (screenshot compression)
- **Testing**: Hypothesis (property-based testing) + pytest (unit testing)

### Deployment Model

The MCP server runs as a standalone process that communicates with the AI assistant via stdio (standard input/output). This approach:
- Requires no network configuration
- Works in restricted environments
- Follows MCP standard patterns
- Enables easy debugging

## Components and Interfaces

### 1. MCP Server Core

**Responsibility**: Handle MCP protocol communication and tool registration

**Interface**:
```python
class YouAreMyEyesMCPServer:
    def __init__(self):
        """Initialize MCP server with tool registry"""
        
    async def run(self):
        """Start the MCP server and listen for requests"""
        
    def register_tool(self, name: str, handler: Callable):
        """Register a tool handler function"""
```

### 2. Browser Tools Module

**Responsibility**: Capture browser state, screenshots, and network activity

**Tools**:
- `capture_browser_screenshot`: Take screenshot of current browser tab
- `get_page_dom`: Extract DOM structure as JSON
- `get_accessibility_tree`: Extract semantic UI structure
- `query_elements`: Find elements by CSS selector
- `navigate_to_url`: Open URL and capture state
- `get_network_requests`: Retrieve captured HTTP requests

**Interface**:
```python
async def capture_browser_screenshot(url: Optional[str] = None) -> dict:
    """
    Capture screenshot of browser content
    
    Args:
        url: Optional URL to navigate to before capture
        
    Returns:
        {
            "screenshot": "base64_encoded_image",
            "url": "current_url",
            "title": "page_title",
            "timestamp": "iso_timestamp"
        }
    """

async def get_page_dom(url: Optional[str] = None, selector: Optional[str] = None) -> dict:
    """
    Extract DOM structure from current page
    
    Args:
        url: Optional URL to navigate to
        selector: Optional CSS selector to limit extraction
        
    Returns:
        {
            "dom": {...},  # Simplified DOM tree
            "text_content": "extracted_text",
            "url": "current_url"
        }
    """
```

### 3. Document Tools Module

**Responsibility**: Extract content from PDF and other document formats

**Tools**:
- `read_pdf`: Extract text from PDF file
- `read_pdf_page`: Extract text from specific page
- `get_pdf_info`: Get PDF metadata (page count, etc.)

**Interface**:
```python
def read_pdf(file_path: str, start_page: int = 1, end_page: Optional[int] = None) -> dict:
    """
    Extract text content from PDF
    
    Args:
        file_path: Path to PDF file
        start_page: Starting page number (1-indexed)
        end_page: Ending page number (inclusive)
        
    Returns:
        {
            "content": "extracted_text",
            "pages": 10,
            "file_path": "path/to/file.pdf"
        }
    """
```

### 4. Log Tools Module

**Responsibility**: Access local and remote application logs

**Tools**:
- `read_local_log`: Read local log file
- `tail_local_log`: Get recent lines from log file
- `read_remote_log`: Fetch logs from remote server via SSH
- `filter_logs`: Filter log entries by pattern or time range

**Interface**:
```python
def read_local_log(file_path: str, lines: Optional[int] = None, pattern: Optional[str] = None) -> dict:
    """
    Read local log file
    
    Args:
        file_path: Path to log file
        lines: Number of recent lines to read (None = all)
        pattern: Regex pattern to filter entries
        
    Returns:
        {
            "content": "log_content",
            "lines_returned": 100,
            "file_path": "path/to/log"
        }
    """

async def read_remote_log(
    host: str,
    username: str,
    log_path: str,
    password: Optional[str] = None,
    key_file: Optional[str] = None,
    lines: Optional[int] = None
) -> dict:
    """
    Read log file from remote server
    
    Args:
        host: Remote server hostname/IP
        username: SSH username
        log_path: Path to log file on remote server
        password: SSH password (optional)
        key_file: Path to SSH private key (optional)
        lines: Number of recent lines to read
        
    Returns:
        {
            "content": "log_content",
            "host": "server_hostname",
            "log_path": "remote_path"
        }
    """
```

### 5. System Tools Module

**Responsibility**: Access system-level information

**Tools**:
- `get_clipboard`: Retrieve clipboard content
- `list_processes`: List running processes (for finding app PIDs)

**Interface**:
```python
def get_clipboard() -> dict:
    """
    Get current clipboard content
    
    Returns:
        {
            "content": "clipboard_text",
            "content_type": "text",
            "timestamp": "iso_timestamp"
        }
    """
```

## Data Models

### BrowserCapture

```python
@dataclass
class BrowserCapture:
    url: str
    title: str
    screenshot: str  # base64 encoded
    dom: Optional[dict]
    accessibility_tree: Optional[dict]
    timestamp: datetime
    viewport_size: tuple[int, int]
```

### LogEntry

```python
@dataclass
class LogEntry:
    timestamp: Optional[datetime]
    level: Optional[str]  # INFO, ERROR, etc.
    message: str
    source: str  # file path or hostname
    line_number: int
```

### DocumentContent

```python
@dataclass
class DocumentContent:
    file_path: str
    content: str
    page_count: Optional[int]
    extracted_pages: tuple[int, int]
    metadata: dict
```

### NetworkRequest

```python
@dataclass
class NetworkRequest:
    url: str
    method: str
    status_code: int
    request_headers: dict
    response_headers: dict
    request_body: Optional[str]
    response_body: Optional[str]
    timestamp: datetime
    duration_ms: float
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property Reflection

After reviewing all testable properties from the prework, several can be consolidated:

**Consolidations:**
- Properties 1.1, 1.2, and 2.1 all relate to capture completeness - can be combined into one comprehensive property
- Properties 2.2, 2.3, 2.4 all relate to element extraction - can be combined
- Properties 7.2, 7.3, 7.5 all relate to network request data completeness - can be combined
- Properties 4.2 and 4.3 both relate to log filtering - can be combined into one property about filtering correctness

**Redundancies to Remove:**
- Property 1.4 is not testable (API design requirement)
- Properties 3.4, 3.5 are too vague to test definitively
- Properties 5.2, 5.3, 5.5 are feature requirements, not testable properties
- Properties 8.1, 8.2, 8.4 are performance requirements that are environment-dependent
- Property 10.1, 10.2, 10.5 are design constraints, not runtime properties

### Browser Capture Properties

**Property 1: Complete browser capture**
*For any* valid URL, when capturing browser state, the returned data should contain a valid screenshot (base64 encoded image), DOM structure (non-empty object), and accessibility tree (non-empty object).
**Validates: Requirements 1.1, 1.2, 2.1**

**Property 2: URL navigation accuracy**
*For any* valid URL provided to the capture function, the returned capture data should indicate the current URL matches the requested URL.
**Validates: Requirements 1.3**

**Property 3: Re-capture detects changes**
*For any* page that is modified between captures, the second capture should produce a different screenshot than the first capture.
**Validates: Requirements 1.5**

**Property 4: Element extraction completeness**
*For any* CSS selector that matches elements on a page, the extracted element information should include attributes (as object), text content (as string), and position data (as coordinates).
**Validates: Requirements 2.2, 2.3, 2.4**

**Property 5: Hierarchical structure preservation**
*For any* page with nested elements, the extracted DOM structure should preserve parent-child relationships such that traversing the structure matches the original hierarchy.
**Validates: Requirements 2.5**

### Document Processing Properties

**Property 6: PDF text extraction**
*For any* valid PDF file, extracting text content should return a non-empty string when the PDF contains text.
**Validates: Requirements 3.1**

**Property 7: Page range filtering**
*For any* PDF file and valid page range [start, end], the extracted content should only include text from pages within that range, and requesting page N should return different content than requesting page N+1.
**Validates: Requirements 3.2, 3.3**

### Log Processing Properties

**Property 8: Log file reading**
*For any* valid log file path, reading the log should return the complete file content when no line limit is specified.
**Validates: Requirements 4.1**

**Property 9: Log filtering correctness**
*For any* log file and filter criteria (line limit N or regex pattern P), the returned log entries should satisfy the filter: exactly N most recent lines when line limit is specified, or only lines matching pattern P when pattern is specified.
**Validates: Requirements 4.2, 4.3**

**Property 10: Log tailing**
*For any* log file, if new content is appended after an initial read, tailing the log should return the newly appended content.
**Validates: Requirements 4.4**

**Property 11: Time range filtering**
*For any* log file with timestamps and time range [start, end], filtered log entries should only include entries with timestamps within that range.
**Validates: Requirements 4.5**

### System Tools Properties

**Property 12: Clipboard round-trip**
*For any* text content, if that content is placed on the clipboard, then retrieving clipboard content should return the same text with formatting and whitespace preserved.
**Validates: Requirements 6.1, 6.2**

### Network Monitoring Properties

**Property 13: Network request capture**
*For any* HTTP request made while monitoring is active, the captured request data should include URL (non-empty string), method (valid HTTP verb), status code (integer), request headers (object), response headers (object), and body content (when present).
**Validates: Requirements 7.1, 7.2, 7.3, 7.5**

**Property 14: Network request filtering**
*For any* URL pattern filter, the returned network requests should only include requests whose URLs match the specified pattern.
**Validates: Requirements 7.4**

### Performance Properties

**Property 15: Screenshot compression**
*For any* captured screenshot, the image data should be in a compressed format (JPEG or PNG) rather than raw bitmap data, verifiable by the presence of format headers in the base64 decoded data.
**Validates: Requirements 8.3**

## Error Handling

### Error Categories

1. **Invalid Input Errors**
   - Invalid file paths
   - Malformed URLs
   - Invalid CSS selectors
   - Invalid page ranges

2. **Resource Access Errors**
   - File not found
   - Permission denied
   - Network timeouts
   - SSH connection failures

3. **Processing Errors**
   - PDF parsing failures
   - Browser automation failures
   - Screenshot capture failures
   - Log parsing errors

### Error Response Format

All tools should return errors in a consistent format:

```python
{
    "success": False,
    "error": {
        "type": "InvalidInputError",
        "message": "Human-readable error description",
        "details": {
            "parameter": "file_path",
            "value": "/invalid/path",
            "suggestion": "Ensure the file path exists and is readable"
        }
    }
}
```

### Error Handling Strategies

1. **Graceful Degradation**: If screenshot capture fails, still return DOM data if available
2. **Retry Logic**: Implement exponential backoff for network and SSH operations
3. **Timeout Protection**: All operations should have reasonable timeouts (10s for local, 30s for remote)
4. **Clear Error Messages**: Include actionable suggestions for common errors
5. **Logging**: Log all errors with context for debugging

## Testing Strategy

### Unit Testing

The implementation will use **pytest** as the testing framework for Python. Unit tests will cover:

- **Input Validation**: Test that invalid inputs are rejected with appropriate errors
- **Error Handling**: Test that errors are caught and formatted correctly
- **Edge Cases**: Test empty files, empty clipboard, network failures
- **Integration Points**: Test MCP protocol message handling

Example unit tests:
- Test that invalid file paths raise appropriate errors
- Test that empty PDFs return empty content
- Test that malformed URLs are rejected
- Test that SSH connection failures return clear error messages

### Property-Based Testing

The implementation will use **Hypothesis** for property-based testing in Python. This library will generate random test inputs to verify universal properties.

**Configuration**:
- Each property-based test will run a minimum of 100 iterations
- Tests will use Hypothesis strategies to generate valid test data
- Each test will be tagged with a comment referencing the design document property

**Property Test Tagging Format**:
```python
# Feature: you-are-my-eyes-mcp, Property 1: Complete browser capture
@given(url=st.from_regex(r'https?://[a-z]+\.com', fullmatch=True))
def test_complete_browser_capture(url):
    result = capture_browser_screenshot(url)
    assert "screenshot" in result
    assert "dom" in result
    assert "accessibility_tree" in result
```

**Property Test Coverage**:
- Each correctness property listed above will be implemented as a single property-based test
- Tests will generate random but valid inputs (URLs, file paths, selectors, etc.)
- Tests will verify the universal properties hold across all generated inputs

**Test Data Generation**:
- URLs: Generate valid HTTP/HTTPS URLs with various domains and paths
- File paths: Generate valid file system paths
- CSS selectors: Generate valid CSS selector syntax
- Log patterns: Generate valid regex patterns
- Page ranges: Generate valid integer ranges within document bounds

### Integration Testing

Integration tests will verify end-to-end workflows:
- Start MCP server → Send tool request → Verify response format
- Browser automation: Launch browser → Navigate → Capture → Verify data
- Remote log access: Connect via SSH → Read log → Verify content

### Test Environment Setup

For hackathon speed, tests will use:
- **Mock browser**: Use Playwright in test mode with local HTML files
- **Mock PDFs**: Generate simple test PDFs with known content
- **Mock logs**: Create temporary log files with known patterns
- **Mock SSH**: Use local SSH server or mock SSH responses

## Implementation Phases

### Phase 1: Core MCP Server (30 minutes)
- Set up Python project structure
- Implement MCP protocol handler using `mcp` SDK
- Create tool registry and basic tool scaffolding
- Test MCP communication with simple echo tool

### Phase 2: Browser Tools (45 minutes)
- Integrate Playwright for browser automation
- Implement screenshot capture
- Implement DOM extraction
- Implement accessibility tree extraction
- Add basic error handling

### Phase 3: Document & Log Tools (30 minutes)
- Implement PDF text extraction
- Implement local log file reading
- Add filtering capabilities (lines, patterns)
- Add basic error handling

### Phase 4: System & Network Tools (30 minutes)
- Implement clipboard access
- Implement network request monitoring
- Add SSH remote log access
- Add error handling

### Phase 5: Testing & Documentation (45 minutes)
- Write property-based tests for core properties
- Write unit tests for edge cases
- Create comprehensive README with all required sections
- Add usage examples and setup instructions

## Security Considerations

1. **File System Access**: Validate all file paths to prevent directory traversal attacks
2. **SSH Credentials**: Never log passwords or keys; support key-based auth
3. **Screenshot Data**: Compress and limit screenshot size to prevent memory exhaustion
4. **Remote Execution**: Sanitize all commands executed on remote servers
5. **Network Monitoring**: Respect privacy; only capture when explicitly enabled

## Performance Optimizations

1. **Lazy Browser Initialization**: Only launch browser when first needed
2. **Screenshot Compression**: Use JPEG with 80% quality for screenshots
3. **DOM Simplification**: Remove script tags and style content from DOM extraction
4. **Log Streaming**: Use streaming for large log files instead of loading entirely into memory
5. **Connection Pooling**: Reuse SSH connections for multiple log requests

## Hackathon Success Criteria

To complete within 3 hours:
1. ✅ Core MCP server with at least 3 working tools
2. ✅ Browser screenshot and DOM extraction working
3. ✅ PDF reading working
4. ✅ Local log reading working
5. ✅ Comprehensive README with all required sections
6. ✅ At least 5 property-based tests demonstrating correctness
7. ✅ Working demo showing AI assistant using the tools

**Stretch Goals** (if time permits):
- Remote log access via SSH
- Network request monitoring
- Clipboard access
- Full property test coverage
