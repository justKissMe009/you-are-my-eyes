# GitHub Copilot Setup Guide

## Quick Setup for GitHub Copilot with MCP

### Step 1: Verify Installation

First, make sure everything is working:

```bash
# Navigate to project directory
cd /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes

# Activate virtual environment
source venv/bin/activate

# Test the server starts
python -m you_are_my_eyes.server
```

You should see:
```
INFO - Initialized YouAreMyEyesMCPServer
INFO - Registered tool: capture_browser_screenshot
... (15 tools total)
INFO - MCP server initialized, starting...
```

Press `Ctrl+C` to stop the server.

### Step 2: Configure MCP for GitHub Copilot

GitHub Copilot uses the same MCP configuration as Claude Desktop. The configuration file location depends on your setup:

**Option A: VS Code with GitHub Copilot**

VS Code doesn't natively support MCP yet, but you can use it with the MCP extension or configure it for Claude Desktop/Kiro.

**Option B: Use with Kiro (Recommended)**

Create or edit `~/.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/venv/bin/python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/src"
      }
    }
  }
}
```

**Option C: Claude Desktop**

Create or edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/venv/bin/python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/src"
      }
    }
  }
}
```

### Step 3: Create the Configuration File

I'll create a ready-to-use configuration file for you:

```bash
# For Kiro
mkdir -p ~/.kiro/settings
cat > ~/.kiro/settings/mcp.json << 'EOF'
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/venv/bin/python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/src"
      }
    }
  }
}
EOF

# For Claude Desktop
mkdir -p ~/Library/Application\ Support/Claude
cat > ~/Library/Application\ Support/Claude/claude_desktop_config.json << 'EOF'
{
  "mcpServers": {
    "you-are-my-eyes": {
      "command": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/venv/bin/python",
      "args": ["-m", "you_are_my_eyes.server"],
      "cwd": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes",
      "env": {
        "PYTHONPATH": "/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/src"
      }
    }
  }
}
EOF
```

### Step 4: Restart Your AI Assistant

- **Kiro:** Restart Kiro or reload the MCP configuration
- **Claude Desktop:** Quit and restart Claude Desktop completely

### Step 5: Test the Integration

Once restarted, ask your AI assistant:

```
What MCP tools do you have available?
```

You should see 15 tools from "you-are-my-eyes":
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

### Step 6: Try It Out!

**Test 1: Clipboard**
```
Copy some text, then ask:
"What's in my clipboard?"
```

**Test 2: PDF Reading**
```
"Read the PDF at /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/examples/test_document.pdf"
```

**Test 3: Log Reading**
```
"Show me the last 10 lines from /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/examples/test_app.log"
```

**Test 4: Browser Screenshot**
```
"Take a screenshot of https://example.com"
```

## Troubleshooting

### Server Not Appearing

**Check if config file exists:**
```bash
# For Kiro
cat ~/.kiro/settings/mcp.json

# For Claude Desktop
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Test server manually:**
```bash
cd /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes
source venv/bin/activate
python -m you_are_my_eyes.server
```

If this fails, check the error message.

### Tools Not Working

**Check logs:**
- Kiro: Check the Kiro console
- Claude Desktop: Check `~/Library/Logs/Claude/mcp*.log`

**Common issues:**
1. Wrong Python path - make sure you're using the venv Python
2. Wrong working directory - must be project root
3. Missing PYTHONPATH - must include src directory

### Browser Tools Fail

Make sure Playwright browsers are installed:
```bash
source venv/bin/activate
playwright install chromium
```

## GitHub Copilot Specific Notes

**Important:** As of now, GitHub Copilot in VS Code doesn't natively support MCP servers. However, you have these options:

1. **Use Kiro IDE** (recommended) - Full MCP support
2. **Use Claude Desktop** - Full MCP support
3. **Wait for VS Code MCP Extension** - Coming soon
4. **Use GitHub Copilot Chat API** - Requires custom integration

For the best experience with this MCP server, I recommend using **Kiro** or **Claude Desktop**, both of which have full MCP support.

## Next Steps

Once configured, you can:

1. **Debug UI issues** - Take screenshots and analyze DOM
2. **Read logs** - Access local or remote application logs
3. **Analyze documents** - Extract text from PDFs
4. **Monitor network** - Capture HTTP requests
5. **Share clipboard** - Quickly share copied content

The AI can now "see" what you're working with and provide better assistance!

## Support

If you encounter issues:
1. Check `validate_deployment.py` output
2. Review `test_mcp_integration.md` for detailed troubleshooting
3. Check the logs in your AI assistant
4. Verify all paths are absolute and correct
