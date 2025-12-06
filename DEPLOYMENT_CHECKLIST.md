# Deployment Checklist for you-are-my-eyes MCP Server

## Pre-Deployment Validation

### 1. Environment Setup
- [ ] Python 3.10+ installed (3.12 recommended)
- [ ] Virtual environment created and activated
- [ ] All dependencies installed from requirements.txt (including MCP SDK)
- [ ] Playwright browsers installed (`playwright install chromium`)

### 2. Dependency Verification
Run the validation script to check all dependencies:
```bash
python validate_deployment.py
```

Expected dependencies:
- [ ] mcp (v1.22.0+) - MCP SDK ✓ Now available on PyPI
- [ ] playwright - Browser automation
- [ ] PyPDF2 - PDF processing
- [ ] pyperclip - Clipboard access
- [ ] PIL (Pillow) - Image processing
- [ ] paramiko - SSH remote access
- [ ] hypothesis - Property-based testing
- [ ] pytest - Unit testing

### 3. Server Initialization
- [ ] Server initializes in < 5 seconds (Requirement 8.1)
- [ ] No errors during startup
- [ ] All 15 tools registered successfully

### 4. Tool Registration Verification
Verify all tools are registered:

**Browser Tools (8 tools):**
- [ ] capture_browser_screenshot
- [ ] get_page_dom
- [ ] get_accessibility_tree
- [ ] query_elements
- [ ] enable_network_monitoring
- [ ] disable_network_monitoring
- [ ] get_network_requests
- [ ] clear_network_requests

**Document Tools (2 tools):**
- [ ] read_pdf
- [ ] get_pdf_info

**Log Tools (4 tools):**
- [ ] read_local_log
- [ ] tail_local_log
- [ ] filter_logs_by_time
- [ ] read_remote_log

**System Tools (1 tool):**
- [ ] get_clipboard

### 5. Offline Functionality Testing (Requirement 10.3)
Test core features without internet access:
- [ ] PDF reading works with local files
- [ ] Log reading works with local files
- [ ] Clipboard access works (if not headless)
- [ ] Browser tools work with local HTML files

### 6. Error Handling Validation
- [ ] Invalid file paths return proper error responses
- [ ] Missing files return clear error messages
- [ ] Network failures are handled gracefully
- [ ] All errors follow consistent format

### 7. Performance Testing (Requirement 8.1, 8.2)
- [ ] Server startup < 5 seconds
- [ ] Screenshot capture < 10 seconds
- [ ] PDF reading < 10 seconds
- [ ] Log reading < 10 seconds

## MCP Configuration

### 8. Kiro/Claude Desktop Configuration
Create or update `~/.kiro/settings/mcp.json` (or Claude Desktop config):

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/path/to/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/path/to/you-are-my-eyes/src"
      }
    }
  }
}
```

- [ ] Configuration file created/updated
- [ ] Paths are absolute and correct
- [ ] Python environment is correct (use full path if needed)

### 9. Test with AI Assistant
- [ ] Restart Kiro/Claude Desktop
- [ ] Verify MCP server appears in available tools
- [ ] Test basic tool invocation (e.g., get_clipboard)
- [ ] Test browser screenshot capture
- [ ] Test PDF reading
- [ ] Test log reading

## Deployment Package (Requirement 10.4)

### 10. Package Structure
Ensure all necessary files are included:
- [ ] src/you_are_my_eyes/ - All source code
- [ ] tests/ - All test files
- [ ] examples/ - Example files and demos
- [ ] docs/ - Implementation documentation
- [ ] requirements.txt - Python dependencies
- [ ] pyproject.toml - Project metadata
- [ ] README.md - Comprehensive documentation
- [ ] setup_venv.sh - Virtual environment setup script
- [ ] validate_deployment.py - Deployment validation script
- [ ] DEPLOYMENT_CHECKLIST.md - This checklist

### 11. Documentation Verification
- [ ] README.md includes all required sections:
  - [ ] Theme section ("vibe coding for vibe coding")
  - [ ] Problem Statement
  - [ ] Key Features Implemented
  - [ ] Technical Design & Architecture
  - [ ] Setup Instructions
  - [ ] Usage Examples
- [ ] All tools documented with examples
- [ ] Troubleshooting guide included
- [ ] Security considerations documented

### 12. Testing Coverage
- [ ] Unit tests pass: `pytest tests/`
- [ ] Property-based tests implemented for core properties
- [ ] Integration tests pass
- [ ] Example scripts run successfully

## Post-Deployment Validation

### 13. Real-World Testing
Test with actual use cases:
- [ ] Capture screenshot of corporate web app
- [ ] Read PDF document from corporate system
- [ ] Access application logs
- [ ] Monitor network requests
- [ ] Use clipboard to share code snippets

### 14. AI Assistant Integration
- [ ] AI can successfully invoke all tools
- [ ] Tool responses are properly formatted
- [ ] AI can interpret and use tool outputs
- [ ] Error messages are clear to AI

### 15. Security Review
- [ ] File path validation prevents directory traversal
- [ ] SSH credentials are not logged
- [ ] Screenshot size limits prevent memory exhaustion
- [ ] Remote command execution is sanitized
- [ ] No sensitive data in logs

## Troubleshooting

### Common Issues

**Server won't start:**
- Check Python version (3.10+)
- Verify all dependencies installed
- Check for port conflicts
- Review logs for errors

**Browser tools fail:**
- Run `playwright install` to install browsers
- Check for headless environment issues
- Verify sufficient memory for browser

**PDF reading fails:**
- Verify file path is correct
- Check file permissions
- Ensure PDF is not corrupted

**Remote log access fails:**
- Verify SSH credentials
- Check network connectivity
- Ensure remote server allows SSH
- Verify log file path on remote server

**Clipboard access fails:**
- May not work in headless environments
- Check system clipboard permissions
- Try with GUI environment

## Final Sign-Off

- [ ] All validation tests pass
- [ ] All tools tested with AI assistant
- [ ] Documentation is complete
- [ ] Security review completed
- [ ] Performance requirements met
- [ ] Offline functionality verified

**Deployment Date:** _________________

**Deployed By:** _________________

**Notes:**
_________________________________________________________________
_________________________________________________________________
_________________________________________________________________

## Quick Start Command

After completing this checklist, start the MCP server with:

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run validation
python validate_deployment.py

# Start server (for testing)
python -m you_are_my_eyes.server

# Or configure in Kiro/Claude Desktop and restart
```

## Support

For issues or questions:
1. Check the README.md troubleshooting section
2. Review implementation docs in docs/
3. Check example scripts in examples/
4. Review test files for usage patterns
