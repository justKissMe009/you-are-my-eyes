# Technology Stack & Build System

## Core Technologies
- **Python 3.10+** (3.12 recommended) - Main language
- **FastMCP 2.0+** - Simplified MCP framework with decorator-based tool registration
- **Playwright 1.40+** - Browser automation and screenshot capture
- **PyPDF2 3.0+** - PDF text extraction
- **paramiko 3.4+** - SSH connections for remote log access
- **Hypothesis 6.90+** - Property-based testing framework
- **pytest 7.4+** - Unit testing framework

## Build System
- **setuptools** - Package building via `pyproject.toml`
- **pip** - Dependency management via `requirements.txt`
- **Virtual environments** - Isolated Python environments

## Common Commands

### Environment Setup
```bash
# Quick setup (recommended)
./setup_venv.sh

# Manual setup
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
playwright install chromium
pip install -e .
```

### Testing
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_browser_tools.py

# Run property-based tests only
pytest -v -k "property"
```

### Validation & Deployment
```bash
# Full validation suite
python validate_deployment.py

# Startup performance test
python test_startup_time.py
```

### Running the Server
```bash
# FastMCP server (recommended)
python -m you_are_my_eyes.server_fastmcp

# Legacy MCP server
python -m you_are_my_eyes.server
```

## Development Patterns
- **Async/await** - All I/O operations are async
- **Decorator-based tools** - Use `@mcp.tool()` for FastMCP registration
- **Dataclasses** - Structured data models in `models.py`
- **Custom exceptions** - Error handling via `errors.py`
- **Property-based testing** - Hypothesis for correctness validation
- **Lazy initialization** - Browser and resources created on first use