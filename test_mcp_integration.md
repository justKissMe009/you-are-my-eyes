# MCP Integration Testing Guide

## Testing with Kiro/Claude Desktop

This guide helps you test the you-are-my-eyes MCP server with an actual AI assistant.

### Step 1: Configure MCP Server

#### For Kiro

Create or update `~/.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/absolute/path/to/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/absolute/path/to/you-are-my-eyes/src",
        "VIRTUAL_ENV": "/absolute/path/to/you-are-my-eyes/venv"
      }
    }
  }
}
```

**Important:** Replace `/absolute/path/to/you-are-my-eyes` with the actual absolute path to this project directory.

To get the absolute path, run:
```bash
pwd
```

#### For Claude Desktop

Create or update `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "/absolute/path/to/you-are-my-eyes/venv/bin/python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/absolute/path/to/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/absolute/path/to/you-are-my-eyes/src"
      }
    }
  }
}
```

### Step 2: Restart AI Assistant

- **Kiro**: Restart Kiro or reload the MCP configuration
- **Claude Desktop**: Quit and restart Claude Desktop completely

### Step 3: Verify MCP Server is Loaded

In your AI assistant, ask:
```
What MCP tools do you have available?
```

You should see 15 tools from you-are-my-eyes:
- capture_browser_screenshot
- get_page_dom
- get_accessibility_tree
- query_elements
- enable_network_monitoring
- disable_network_monitoring
- get_network_requests
- clear_network_requests
- read_pdf
- get_pdf_info
- read_local_log
- tail_local_log
- filter_logs_by_time
- read_remote_log
- get_clipboard

### Step 4: Test Basic Functionality

#### Test 1: Clipboard Access
1. Copy some text to your clipboard
2. Ask the AI: "What's in my clipboard?"
3. The AI should use `get_clipboard` and show you the content

#### Test 2: PDF Reading
Ask the AI:
```
Read the PDF at examples/test_document.pdf and summarize it
```

#### Test 3: Log Reading
Ask the AI:
```
Read the last 10 lines from examples/test_app.log
```

#### Test 4: Browser Screenshot
Ask the AI:
```
Take a screenshot of https://example.com
```

### Step 5: Test Advanced Features

#### Test Network Monitoring
```
1. Enable network monitoring
2. Take a screenshot of https://httpbin.org/get
3. Show me the network requests that were captured
```

#### Test Remote Logs (if you have SSH access)
```
Read the last 50 lines from /var/log/syslog on server.example.com using SSH
Username: myuser
```

### Step 6: Verify Offline Functionality

1. Disconnect from the internet
2. Test local features:
   - Read local PDF
   - Read local log file
   - Get clipboard content
3. All should work without internet

### Troubleshooting

#### Server Not Appearing in Tools List

**Check logs:**
- Kiro: Check the Kiro console/logs
- Claude Desktop: Check `~/Library/Logs/Claude/mcp*.log`

**Common issues:**
1. **Wrong Python path**: Make sure you're using the venv Python
2. **Wrong working directory**: Ensure `cwd` points to project root
3. **Missing PYTHONPATH**: Must include `src` directory
4. **MCP SDK not installed**: The server requires the MCP SDK (may need separate installation)

**Verify manually:**
```bash
cd /path/to/you-are-my-eyes
source venv/bin/activate
python -m you_are_my_eyes.server
```

If this fails, check the error message.

#### Tools Fail When Called

**Check:**
1. File paths are absolute (not relative)
2. Playwright browsers are installed: `playwright install chromium`
3. Permissions for file access
4. SSH credentials for remote log access

#### Browser Tools Fail

**Install Playwright browsers:**
```bash
source venv/bin/activate
playwright install chromium
```

**Check headless mode:**
Browser tools run in headless mode by default. If issues occur, check system resources.

### Performance Benchmarks

Expected performance (Requirement 8.1, 8.2):
- Server startup: < 5 seconds ✓
- Screenshot capture: < 10 seconds
- PDF reading: < 10 seconds
- Log reading: < 10 seconds

### Security Checklist

Before using in production:
- [ ] File paths are validated (no directory traversal)
- [ ] SSH credentials are not logged
- [ ] Screenshot size limits prevent memory issues
- [ ] Remote commands are sanitized
- [ ] No sensitive data in logs

### Success Criteria

The integration is successful if:
1. ✓ All 15 tools appear in the AI assistant
2. ✓ Basic tools work (clipboard, PDF, logs)
3. ✓ Browser tools work (screenshot, DOM)
4. ✓ Error messages are clear and helpful
5. ✓ Offline features work without internet
6. ✓ Performance meets requirements

## Example Conversation Flow

Here's an example of how the AI assistant should use the tools:

**User:** "I'm debugging a UI issue. Can you help me see what's on https://example.com?"

**AI:** "I'll capture a screenshot and the DOM structure for you."
- Calls `capture_browser_screenshot` with url="https://example.com"
- Calls `get_page_dom` with url="https://example.com"
- Shows you the screenshot and analyzes the DOM

**User:** "Now check the application logs for any errors"

**AI:** "I'll read the recent log entries."
- Calls `read_local_log` with pattern="ERROR"
- Shows you the error entries and helps debug

This natural flow demonstrates the "vibe coding" experience where the AI can see what you see and help you solve problems faster.
