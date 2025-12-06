# Examples Directory

This directory contains example scripts and test files for demonstrating the You Are My Eyes MCP server functionality.

## Demo Scripts

### `demo.py`
Comprehensive demonstration of all MCP server tools:
- Browser tools (screenshots, DOM, accessibility)
- Document tools (PDF reading)
- Log tools (local log reading and filtering)
- System tools (clipboard access)
- Network monitoring

**Usage:**
```bash
python examples/demo.py
```

### `test_browser_tools_demo.py`
Focused demonstration of browser automation tools with error handling examples.

**Usage:**
```bash
python examples/test_browser_tools_demo.py
```

### `enhanced_browser_demo.py`
Comprehensive demonstration of all enhanced browser interaction tools including:
- Form field filling and validation
- Element clicking and interaction
- Dropdown selection and file uploads
- Form submission with result capture
- Advanced navigation (back/forward/refresh)
- Element scrolling and waiting
- Hover interactions and element screenshots
- Keyboard input and shortcuts
- Drag and drop operations
- Timeout configuration management

**Usage:**
```bash
python examples/enhanced_browser_demo.py
```

### `workflow_examples.py`
Real-world workflow examples combining multiple enhanced browser tools:
- Complete form submission workflows
- Multi-page navigation and data collection
- Interactive element testing
- Error handling and validation testing

**Usage:**
```bash
python examples/workflow_examples.py
```

### `network_monitoring_demo.py`
Detailed demonstration of network request capture and filtering capabilities.

**Usage:**
```bash
python examples/network_monitoring_demo.py
```

## Test Files

### `test_page.html`
A sample HTML page with various elements for testing browser tools:
- Interactive buttons and forms
- Navigation links
- Nested content structure
- Multiple sections for DOM extraction testing

**Usage:**
To test with this file, you need to serve it via HTTP (file:// URLs are not supported):

```bash
# Option 1: Python's built-in HTTP server
cd examples
python -m http.server 8000
# Then navigate to http://localhost:8000/test_page.html
```

### `test_enhanced_form.html`
Comprehensive form for testing enhanced browser interaction tools:
- Multiple input types (text, email, password, number, textarea)
- Dropdown selections (single and multi-select)
- Radio buttons and checkboxes
- File upload functionality
- Form validation and submission
- Responsive design with visual feedback

### `test_form.html`
Basic form with various input types for testing form interaction tools.

### `test_drag_drop.html`
Interactive page for testing drag and drop functionality:
- Draggable items with visual feedback
- Multiple drop zones
- Sortable list elements
- Animation and hover effects

### `test_document.pdf`
A 3-page PDF document for testing document reading capabilities:
- Page 1: Introduction and features
- Page 2: Technical implementation details
- Page 3: Use cases and applications

**Usage:**
The PDF is automatically used by `demo.py`. You can also test it manually:

```python
from you_are_my_eyes.document_tools import read_pdf, get_pdf_info

# Read entire PDF
result = read_pdf("examples/test_document.pdf")
print(result["content"])

# Read specific pages
result = read_pdf("examples/test_document.pdf", start_page=1, end_page=1)
print(result["content"])

# Get PDF info
info = get_pdf_info("examples/test_document.pdf")
print(f"Pages: {info['pages']}")
```

### `test_app.log`
A sample application log file with various log levels and timestamps:
- INFO, WARNING, and ERROR entries
- Timestamps in ISO format
- Various application events (requests, errors, health checks)

**Usage:**
The log file is automatically used by `demo.py`. You can also test it manually:

```python
from you_are_my_eyes.log_tools import read_local_log, tail_local_log

# Read entire log
result = read_local_log("examples/test_app.log")
print(result["content"])

# Read last 10 lines
result = tail_local_log("examples/test_app.log", lines=10)
print(result["content"])

# Filter by pattern
result = read_local_log("examples/test_app.log", pattern="ERROR")
print(result["content"])
```

### `test_upload_file.txt`
Sample text file for testing file upload functionality in enhanced browser tools.

### `sample_document.pdf`
Sample PDF document for testing file upload with different file types.

## Generating Test Files

### Regenerate PDF
If you need to regenerate the test PDF:

```bash
bash examples/create_simple_pdf.sh
```

This script uses system tools (cupsfilter or enscript+ps2pdf) to create a PDF from text content.

## Notes

- **Browser Tools**: Only support http:// and https:// URLs. For local HTML testing, use a local web server.
- **Network Monitoring**: Requires enabling monitoring before capturing requests.
- **Clipboard Access**: Requires clipboard content to be present for testing.
- **Remote Logs**: Not demonstrated in these examples (requires SSH access to remote servers).

## Running All Demos

To run all demos in sequence:

```bash
# Run comprehensive demo (original tools)
python examples/demo.py

# Run enhanced browser interactions demo
python examples/enhanced_browser_demo.py

# Run workflow examples (complex scenarios)
python examples/workflow_examples.py

# Run browser-specific demo
python examples/test_browser_tools_demo.py

# Run individual enhanced demos
python examples/form_interaction_demo.py
python examples/drag_drop_demo.py
python examples/file_upload_form_demo.py

# Run network monitoring demo
python examples/network_monitoring_demo.py
```

## Troubleshooting

### Playwright Not Installed
If you get errors about Playwright:
```bash
pip install playwright
playwright install chromium
```

### PDF Reading Errors
If you get errors reading PDFs:
```bash
pip install PyPDF2
```

### Log File Not Found
Make sure you're running commands from the project root directory, or use absolute paths to the test files.
