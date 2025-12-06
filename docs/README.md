# You Are My Eyes - Documentation Index

This directory contains comprehensive documentation for the You Are My Eyes MCP server, including implementation details, troubleshooting guides, and performance characteristics.

## Core Documentation

### Implementation Guides
- **[Browser Tools Implementation](browser_tools_implementation.md)** - Original browser tools implementation details
- **[Network Monitoring Implementation](network_monitoring_implementation.md)** - Network request capture and filtering
- **[Remote Log Access Implementation](remote_log_access_implementation.md)** - SSH-based remote log access

### Enhanced Browser Tools (NEW!)
- **[Enhanced Browser Troubleshooting](enhanced_browser_troubleshooting.md)** - Comprehensive troubleshooting guide for form interactions, element manipulation, and advanced browser automation
- **[Enhanced Browser Performance](enhanced_browser_performance.md)** - Performance characteristics, optimization strategies, and scalability considerations

## Quick Reference

### Original Tools (15 total)
1. **Browser Context Capture (4 tools)**
   - `capture_browser_screenshot` - Screenshot capture with compression
   - `get_page_dom` - DOM structure extraction
   - `get_accessibility_tree` - Accessibility tree analysis
   - `query_elements` - Element querying with CSS selectors

2. **Network Monitoring (4 tools)**
   - `enable_network_monitoring` - Start request capture
   - `disable_network_monitoring` - Stop request capture
   - `get_network_requests` - Retrieve captured requests
   - `clear_network_requests` - Clear request history

3. **Document Tools (2 tools)**
   - `read_pdf` - PDF text extraction with page ranges
   - `get_pdf_info` - PDF metadata extraction

4. **Log Tools (4 tools)**
   - `read_local_log` - Local log file reading
   - `tail_local_log` - Monitor log files for new entries
   - `filter_logs_by_time` - Time-based log filtering
   - `read_remote_log` - SSH-based remote log access

5. **System Tools (1 tool)**
   - `get_clipboard` - Clipboard content access

### Enhanced Browser Tools (13 additional tools)

6. **Form Interaction Tools (4 tools)**
   - `fill_form_field` - Fill input fields with validation
   - `select_dropdown_option` - Dropdown selection by text/value/index
   - `upload_file` - File upload with validation
   - `submit_form` - Form submission with result capture

7. **Element Interaction Tools (5 tools)**
   - `click_element` - Element clicking with state verification
   - `hover_element` - Hover interactions with content capture
   - `get_element_screenshot` - Element-specific screenshots
   - `send_keyboard_input` - Keyboard events and shortcuts
   - `drag_and_drop` - Drag and drop operations

8. **Navigation & Control Tools (4 tools)**
   - `navigate_back` / `navigate_forward` - Browser history navigation
   - `refresh_page` - Page reload with state capture
   - `scroll_to_element` - Element scrolling with visibility verification
   - `wait_for_element` - Element waiting with multiple conditions

## Getting Started

### For Developers
1. **Start with the main [README.md](../README.md)** for project overview and setup
2. **Review [browser_tools_implementation.md](browser_tools_implementation.md)** for original tools
3. **Check [enhanced_browser_troubleshooting.md](enhanced_browser_troubleshooting.md)** for common issues

### For Users
1. **Run the demos** in the `examples/` directory:
   ```bash
   python examples/demo.py                    # Original tools demo
   python examples/enhanced_browser_demo.py   # Enhanced tools demo
   python examples/workflow_examples.py       # Complex workflows
   ```

2. **Check performance characteristics** in [enhanced_browser_performance.md](enhanced_browser_performance.md)

### For Troubleshooting
1. **Common issues**: [enhanced_browser_troubleshooting.md](enhanced_browser_troubleshooting.md)
2. **Performance problems**: [enhanced_browser_performance.md](enhanced_browser_performance.md)
3. **Network issues**: [network_monitoring_implementation.md](network_monitoring_implementation.md)

## Architecture Overview

```mermaid
graph TB
    subgraph "AI Assistant"
        A[GitHub Copilot / Kiro]
    end
    
    subgraph "MCP Server"
        B[FastMCP Handler]
        B --> C[Tool Registry]
    end
    
    subgraph "Tool Categories"
        C --> D[Browser Tools]
        C --> E[Enhanced Browser Tools]
        C --> F[Document Tools]
        C --> G[Log Tools]
        C --> H[System Tools]
    end
    
    subgraph "Browser Engine"
        D --> I[Playwright]
        E --> I
        I --> J[Chromium Browser]
    end
    
    subgraph "External Resources"
        F --> K[PDF Files]
        G --> L[Log Files]
        G --> M[Remote Servers]
        H --> N[System Clipboard]
    end
    
    A <-->|MCP Protocol| B
```

## Testing Documentation

### Test Coverage
- **Unit Tests**: 63 tests covering all tools
- **Property-Based Tests**: Hypothesis-based correctness validation
- **Integration Tests**: End-to-end workflow testing
- **Performance Tests**: Response time and resource usage validation

### Running Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test categories
pytest tests/test_browser_tools.py
pytest -k "property" -v  # Property-based tests only
```

## Contributing

### Documentation Standards
- Use clear, actionable headings
- Include code examples for all procedures
- Provide troubleshooting steps for common issues
- Link related documentation sections
- Keep examples up-to-date with current API

### Adding New Documentation
1. Create markdown files in the `docs/` directory
2. Update this index with links and descriptions
3. Include relevant code examples
4. Add troubleshooting sections where appropriate
5. Update the main README.md if needed

## Support

### Getting Help
1. **Check the troubleshooting guides** first
2. **Run the validation script**: `python validate_deployment.py`
3. **Review the examples** for working patterns
4. **Check the logs** for detailed error information

### Reporting Issues
When reporting issues, include:
- Tool name and parameters used
- Error messages and stack traces
- Browser page URL (if applicable)
- Steps to reproduce
- Expected vs actual behavior

This helps diagnose and resolve issues quickly.

## Version History

### v1.0 - Original Release
- 15 core tools across 5 categories
- Browser context capture and network monitoring
- Document reading and log access
- System integration tools

### v1.1 - Enhanced Browser Interactions
- 13 additional browser automation tools
- Form filling and element interaction
- Advanced navigation and control
- Drag and drop functionality
- Comprehensive error handling and performance optimization

---

**Total Tools**: 28 (15 original + 13 enhanced)
**Test Coverage**: 95%+
**Documentation**: Comprehensive guides and troubleshooting
**Status**: Production Ready