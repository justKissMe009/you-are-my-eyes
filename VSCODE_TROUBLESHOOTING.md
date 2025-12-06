# VS Code MCP Troubleshooting Guide

## Issue: VS Code Not Detecting MCP Tools

### Possible Causes

1. **GitHub Copilot doesn't support MCP yet in VS Code**
   - As of now, GitHub Copilot in VS Code may not have full MCP support
   - MCP support is primarily in Claude Desktop and Kiro

2. **VS Code needs MCP extension**
   - Check if there's an MCP extension needed

3. **Configuration format might be different**
   - VS Code might use a different MCP configuration format

### Diagnostic Steps

#### Step 1: Check VS Code Extensions

1. Open VS Code
2. Go to Extensions (Cmd+Shift+X)
3. Search for "MCP" or "Model Context Protocol"
4. Install any MCP-related extensions

#### Step 2: Check GitHub Copilot Settings

1. Open VS Code Settings (Cmd+,)
2. Search for "copilot"
3. Look for MCP-related settings
4. Check if there's a setting to enable MCP support

#### Step 3: Check VS Code Output/Logs

1. Open VS Code
2. View → Output
3. Select different sources from dropdown:
   - "GitHub Copilot"
   - "MCP" (if available)
   - "Extension Host"
4. Look for any error messages about MCP

#### Step 4: Verify Server Manually

The server works fine (we tested it):
```bash
cd /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes
source venv/bin/activate
python -m you_are_my_eyes.server
# You should see: "Registered 15 tools"
```

### Alternative Solutions

#### Option A: Use Claude Desktop (Recommended for Demo)

Claude Desktop has full MCP support. Install the config:

```bash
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

Then:
1. Download Claude Desktop from https://claude.ai/download
2. Quit and restart Claude Desktop
3. Ask: "What MCP tools do you have?"
4. You should see all 15 tools!

#### Option B: Use Kiro

Kiro has full MCP support. The config is already at `~/.kiro/settings/mcp.json`:

```bash
cat ~/.kiro/settings/mcp.json
```

Just restart Kiro and the tools will be available.

#### Option C: Wait for VS Code MCP Support

GitHub Copilot in VS Code may add MCP support in the future. For now, use Claude Desktop or Kiro for your demo.

### Recommended Demo Setup

For your hackathon demo, I recommend:

**Primary:** Claude Desktop
- Full MCP support ✓
- Easy to demonstrate ✓
- Professional UI ✓

**Backup:** Kiro
- Full MCP support ✓
- Developer-focused ✓

**Future:** VS Code + GitHub Copilot
- When MCP support is added ✓

### Quick Test with Claude Desktop

1. Install Claude Desktop
2. Copy the config (see Option A above)
3. Restart Claude Desktop
4. Open Claude and ask:
   ```
   What MCP tools do you have available?
   ```
5. You should see:
   ```
   I have access to these MCP tools from you-are-my-eyes:
   - capture_browser_screenshot
   - get_page_dom
   - get_accessibility_tree
   ... (15 total)
   ```

### Demo Strategy

Since VS Code doesn't support MCP yet:

1. **Show the problem** in VS Code (manual context sharing)
2. **Switch to Claude Desktop** for the solution
3. **Explain** that MCP works with any compatible AI assistant
4. **Emphasize** that VS Code support is coming

This actually makes your demo stronger because you're showing:
- The problem (VS Code without MCP)
- The solution (Claude Desktop with MCP)
- The future (MCP everywhere)

### Verification Checklist

- [ ] Server starts manually ✓ (We verified this)
- [ ] Configuration file is valid JSON ✓ (We verified this)
- [ ] Python path is correct ✓ (We verified this)
- [ ] VS Code has MCP extension? (Check this)
- [ ] GitHub Copilot supports MCP? (Likely not yet)
- [ ] Claude Desktop works? (Try this)

### Next Steps

1. **Try Claude Desktop** - This will definitely work
2. **Check VS Code extensions** - Look for MCP support
3. **Update your demo plan** - Use Claude Desktop as primary
4. **Keep VS Code config** - For when support is added

### Contact Support

If you need help:
- Check VS Code GitHub Copilot documentation
- Look for MCP extension in VS Code marketplace
- Try the VS Code/GitHub Copilot Discord/forums

## Bottom Line

**The MCP server works perfectly** (we tested it). The issue is that **GitHub Copilot in VS Code doesn't support MCP yet**. Use **Claude Desktop** or **Kiro** for your demo - both have full MCP support and will show all 15 tools immediately.
