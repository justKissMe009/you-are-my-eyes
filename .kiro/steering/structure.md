# Project Structure & Organization

## Directory Layout

```
you-are-my-eyes-mcp/
├── src/you_are_my_eyes/          # Main package source code
│   ├── __init__.py               # Package initialization
│   ├── server.py                 # Legacy MCP server entry point
│   ├── server_fastmcp.py         # FastMCP server (recommended)
│   ├── models.py                 # Data models and dataclasses
│   ├── errors.py                 # Custom exceptions and error handling
│   ├── browser_tools.py          # Browser automation tools (8 tools)
│   ├── document_tools.py         # PDF and document tools (2 tools)
│   ├── log_tools.py              # Log access tools (4 tools)
│   └── system_tools.py           # System utilities (1 tool)
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_browser_tools.py     # Browser tools tests
│   ├── test_document_tools.py    # Document tools tests
│   ├── test_log_tools.py         # Log tools tests
│   └── test_system_tools.py      # System tools tests
├── docs/                         # Implementation documentation
├── examples/                     # Example usage scripts and demos
├── .kiro/                        # Kiro configuration
│   ├── settings/                 # MCP and other settings
│   └── steering/                 # AI assistant guidance (this file)
├── pyproject.toml               # Project metadata and build config
├── requirements.txt             # Python dependencies
├── setup_venv.sh               # Environment setup script
└── validate_deployment.py      # Deployment validation script
```

## Code Organization Patterns

### Tool Modules
Each tool category has its own module:
- **browser_tools.py** - Browser automation (Playwright-based)
- **document_tools.py** - Document processing (PDF extraction)
- **log_tools.py** - Log access (local files + SSH remote)
- **system_tools.py** - System integration (clipboard, etc.)

### Module Structure Pattern
```python
# Standard imports
import asyncio
import logging
from typing import Optional, Dict, Any

# Third-party imports
from playwright.async_api import async_playwright

# Local imports
from .errors import InvalidInputError, ResourceAccessError
from .models import BrowserCapture

# Module-level logger
logger = logging.getLogger(__name__)

# Manager class (if needed for state)
class ToolManager:
    def __init__(self):
        # Lazy initialization pattern
        pass

# Tool functions (async)
async def tool_function(param: str) -> Dict[str, Any]:
    """Tool docstring becomes MCP description."""
    try:
        # Implementation
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

### Server Registration Pattern
```python
# In server_fastmcp.py
from fastmcp import FastMCP
from . import browser_tools

mcp = FastMCP("you-are-my-eyes")

@mcp.tool()
async def tool_name(param: str) -> dict:
    """Tool description from docstring."""
    return await browser_tools.tool_function(param=param)
```

## File Naming Conventions
- **Snake_case** for Python files and functions
- **PascalCase** for classes and dataclasses
- **UPPER_CASE** for constants
- **test_** prefix for test files
- **_** prefix for private/internal functions

## Import Organization
1. Standard library imports
2. Third-party imports
3. Local imports (relative with `.`)

## Error Handling Pattern
- Use custom exceptions from `errors.py`
- Return `{"success": bool, ...}` format consistently
- Log errors with appropriate levels
- Provide helpful error messages with suggestions

## Testing Structure
- One test file per tool module
- Unit tests for specific functionality
- Property-based tests for universal behaviors
- Async test functions with `@pytest.mark.asyncio`
- Test naming: `test_feature_scenario()`