# Quick Start Guide

## 5-Minute Setup

### 1. Install (2 minutes)
```bash
# Clone or download the project
cd you-are-my-eyes

# Run setup script
chmod +x setup_venv.sh
./setup_venv.sh
```

### 2. Validate (1 minute)
```bash
source venv/bin/activate
python validate_deployment.py
```

Expected output: `✓ All validation tests passed!`

### 3. Configure MCP (2 minutes)

Edit `~/.kiro/settings/mcp.json` (or VS Code/Claude Desktop config):

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "python",
      "args": ["-m", "you_are_my_eyes.server_fastmcp"],
      "cwd": "/FULL/PATH/TO/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/FULL/PATH/TO/you-are-my-eyes/src"
      }
    }
  }
}
```

**Note:** Uses FastMCP for better VS Code integration!

**Replace `/FULL/PATH/TO/you-are-my-eyes` with your actual path!**

Get your path:
```bash
pwd
```

### 4. Restart & Test

1. Restart Kiro or Claude Desktop
2. Ask: "What MCP tools do you have?"
3. You should see 15 tools from you-are-my-eyes

## Quick Test Commands

### Test Clipboard
```
Copy some text, then ask:
"What's in my clipboard?"
```

### Test PDF Reading
```
"Read examples/test_document.pdf and summarize it"
```

### Test Log Reading
```
"Show me the last 10 lines from examples/test_app.log"
```

### Test Browser Screenshot
```
"Take a screenshot of https://example.com"
```

## Available Tools (15 total)

### Browser (8 tools)
- `capture_browser_screenshot` - Screenshot any webpage
- `get_page_dom` - Extract page structure
- `get_accessibility_tree` - Get semantic UI structure
- `query_elements` - Find specific elements
- `enable_network_monitoring` - Start capturing requests
- `disable_network_monitoring` - Stop capturing
- `get_network_requests` - View captured requests
- `clear_network_requests` - Clear request history

### Documents (2 tools)
- `read_pdf` - Extract text from PDFs
- `get_pdf_info` - Get PDF metadata

### Logs (4 tools)
- `read_local_log` - Read local log files
- `tail_local_log` - Monitor log changes
- `filter_logs_by_time` - Filter by time range
- `read_remote_log` - Access remote logs via SSH

### System (1 tool)
- `get_clipboard` - Get clipboard content

## Troubleshooting

### Tools don't appear
1. Check config file path is correct
2. Verify `cwd` and `PYTHONPATH` are absolute paths
3. Check logs: `~/Library/Logs/Claude/mcp*.log` (Claude) or Kiro console
4. Test manually: `python -m you_are_my_eyes.server`

### Browser tools fail
```bash
playwright install chromium
```

### Import errors
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Performance

- Startup: 0.2s (requirement: < 5s) ✓
- Screenshot: ~2-5s
- PDF read: ~1s
- Log read: ~0.1s

## Security Notes

- All operations run locally on your machine
- No data sent to external servers
- SSH credentials not logged
- File access validated to prevent directory traversal

## Next Steps

1. ✓ Setup complete
2. ✓ Validation passed
3. ✓ MCP configured
4. → Try real-world use cases
5. → Read full docs in README.md
6. → Check DEPLOYMENT_CHECKLIST.md for production

## Support Files

- `README.md` - Full documentation
- `DEPLOYMENT_CHECKLIST.md` - Complete deployment guide
- `DEPLOYMENT_SUMMARY.md` - Validation results
- `test_mcp_integration.md` - Integration testing guide
- `validate_deployment.py` - Validation script
- `examples/` - Example files for testing

## Example Workflow

**Debugging a UI issue:**

1. "Take a screenshot of https://myapp.com/dashboard"
2. "Show me the DOM structure for the login form"
3. "Check the network requests - any failed API calls?"
4. "Read the last 50 lines from /var/log/myapp.log"

The AI can now see what you see and help debug faster!

---

**Ready to code?** Start asking your AI assistant to use these tools! 🚀
