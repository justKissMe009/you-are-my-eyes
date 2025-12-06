# Network Monitoring Implementation

## Overview

This document describes the network monitoring functionality implemented for the you-are-my-eyes MCP server. Network monitoring allows capturing and analyzing HTTP requests and responses made by the browser during page navigation.

## Features Implemented

### 1. Network Request Capture (Task 8.1)

The `BrowserManager` class now includes network monitoring capabilities:

- **Request/Response Listeners**: Automatically captures all HTTP requests and responses
- **Request Metadata**: Captures URL, method, status code, headers, and timing information
- **In-Memory Storage**: Stores captured requests in a list for later retrieval
- **Duration Tracking**: Calculates request duration in milliseconds

### 2. Network Request Retrieval (Task 8.2)

Four new functions were added to `browser_tools.py`:

#### `enable_network_monitoring()`
Enables network request monitoring for the browser. Must be called before navigating to pages if you want to capture network activity.

**Returns:**
```python
{
    "success": True,
    "message": "Network monitoring enabled"
}
```

#### `disable_network_monitoring()`
Disables network request monitoring.

**Returns:**
```python
{
    "success": True,
    "message": "Network monitoring disabled"
}
```

#### `get_network_requests(url_pattern=None, clear_after=False)`
Retrieves captured network requests with optional URL pattern filtering.

**Parameters:**
- `url_pattern` (str, optional): Regex pattern to filter requests by URL
- `clear_after` (bool, optional): If True, clears captured requests after retrieval

**Returns:**
```python
{
    "success": True,
    "requests": [
        {
            "url": "https://example.com",
            "method": "GET",
            "status_code": 200,
            "request_headers": {...},
            "response_headers": {...},
            "request_body": None,
            "response_body": None,
            "timestamp": "2024-01-01T12:00:00",
            "duration_ms": 123.45
        },
        ...
    ],
    "count": 10,
    "total_captured": 15
}
```

#### `clear_network_requests()`
Clears all captured network requests from memory.

**Returns:**
```python
{
    "success": True,
    "message": "Captured network requests cleared"
}
```

## Implementation Details

### Event Listeners

The implementation uses Playwright's event system to capture network activity:

```python
def on_request(request):
    """Captures request start time and metadata"""
    request_start_times[request.url] = datetime.now()

def on_response(response):
    """Captures response data and creates NetworkRequest object"""
    # Extract request/response data
    # Calculate duration
    # Store in _network_requests list
```

### Synchronous Event Handlers

The event handlers are **synchronous** (not async) to avoid event loop issues when running multiple tests. This is a Playwright requirement - event handlers must be synchronous.

### Data Model

The `NetworkRequest` dataclass (already defined in `models.py`) stores:
- URL
- HTTP method
- Status code
- Request headers (dict)
- Response headers (dict)
- Request body (optional)
- Response body (optional, not captured in current implementation)
- Timestamp
- Duration in milliseconds

### Limitations

1. **Response Body**: The current implementation does not capture response bodies because Playwright's event handlers are synchronous and cannot await async operations. Response bodies would require async fetching which isn't possible in the event handler context.

2. **Memory Usage**: All captured requests are stored in memory. For long-running sessions with many requests, consider periodically clearing captured requests using `clear_network_requests()`.

3. **Request Headers**: Only the headers available synchronously are captured. Some headers may be added by the browser after the event fires.

## Usage Example

```python
import asyncio
from src.you_are_my_eyes.browser_tools import (
    enable_network_monitoring,
    capture_browser_screenshot,
    get_network_requests,
    clear_network_requests
)

async def monitor_network():
    # Enable monitoring
    await enable_network_monitoring()
    
    # Navigate to a page
    await capture_browser_screenshot(url="https://example.com")
    
    # Get all captured requests
    result = await get_network_requests()
    print(f"Captured {result['count']} requests")
    
    # Filter by URL pattern
    api_requests = await get_network_requests(url_pattern="api")
    print(f"Found {api_requests['count']} API requests")
    
    # Clear captured requests
    await clear_network_requests()

asyncio.run(monitor_network())
```

## Testing

Two test functions were added to `tests/test_browser_tools.py`:

1. **`test_network_monitoring_basic`**: Tests basic network monitoring functionality
   - Enables monitoring
   - Navigates to a page
   - Verifies requests are captured
   - Validates request structure

2. **`test_network_monitoring_url_filtering`**: Tests URL pattern filtering
   - Captures requests from multiple pages
   - Filters by URL pattern
   - Verifies filtered results match the pattern

Both tests pass successfully.

## Demo Script

A demo script is available at `examples/network_monitoring_demo.py` that demonstrates:
- Enabling network monitoring
- Capturing requests from multiple pages
- Filtering requests by URL pattern
- Analyzing requests by domain

Run with: `python examples/network_monitoring_demo.py`

## Requirements Validation

This implementation satisfies the following requirements:

- **Requirement 7.1**: Captures HTTP requests and responses
- **Requirement 7.2**: Provides request URLs, methods, and status codes
- **Requirement 7.3**: Extracts request and response headers
- **Requirement 7.4**: Supports URL pattern filtering
- **Requirement 7.5**: Includes request body content (when available)

## Future Enhancements

Potential improvements for future versions:

1. **Response Body Capture**: Implement async response body fetching using a separate mechanism
2. **Request Filtering**: Add filtering by method, status code, or content type
3. **Request Replay**: Add ability to replay captured requests
4. **Export Functionality**: Export captured requests to HAR format
5. **Streaming**: Stream requests to disk for long-running sessions
6. **Performance Metrics**: Add detailed timing breakdown (DNS, connect, TLS, etc.)
