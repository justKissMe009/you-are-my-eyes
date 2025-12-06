#!/bin/bash
# Install MCP configuration for you-are-my-eyes

set -e

echo "Installing MCP configuration for you-are-my-eyes..."
echo ""

# Get the project directory
PROJECT_DIR="/Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"

# Verify the project exists
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Error: Project directory not found at $PROJECT_DIR"
    exit 1
fi

# Verify the venv Python exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment Python not found at $VENV_PYTHON"
    echo "Please run ./setup_venv.sh first"
    exit 1
fi

echo "Project directory: $PROJECT_DIR"
echo "Python: $VENV_PYTHON"
echo ""

# Ask which AI assistant to configure
echo "Which AI assistant do you want to configure?"
echo "1) Kiro"
echo "2) Claude Desktop"
echo "3) Both"
echo "4) Just show me the config (don't install)"
read -p "Enter choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "Installing for Kiro..."
        mkdir -p ~/.kiro/settings
        cp mcp_config_kiro.json ~/.kiro/settings/mcp.json
        echo "✓ Installed to ~/.kiro/settings/mcp.json"
        echo ""
        echo "Next steps:"
        echo "1. Restart Kiro"
        echo "2. Ask Kiro: 'What MCP tools do you have?'"
        echo "3. You should see 15 tools from you-are-my-eyes"
        ;;
    2)
        echo ""
        echo "Installing for Claude Desktop..."
        mkdir -p ~/Library/Application\ Support/Claude
        cp mcp_config_claude.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
        echo "✓ Installed to ~/Library/Application Support/Claude/claude_desktop_config.json"
        echo ""
        echo "Next steps:"
        echo "1. Quit and restart Claude Desktop completely"
        echo "2. Ask Claude: 'What MCP tools do you have?'"
        echo "3. You should see 15 tools from you-are-my-eyes"
        ;;
    3)
        echo ""
        echo "Installing for both Kiro and Claude Desktop..."
        mkdir -p ~/.kiro/settings
        cp mcp_config_kiro.json ~/.kiro/settings/mcp.json
        echo "✓ Installed to ~/.kiro/settings/mcp.json"
        
        mkdir -p ~/Library/Application\ Support/Claude
        cp mcp_config_claude.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
        echo "✓ Installed to ~/Library/Application Support/Claude/claude_desktop_config.json"
        echo ""
        echo "Next steps:"
        echo "1. Restart Kiro and/or Claude Desktop"
        echo "2. Ask: 'What MCP tools do you have?'"
        echo "3. You should see 15 tools from you-are-my-eyes"
        ;;
    4)
        echo ""
        echo "Configuration file content:"
        echo "---"
        cat mcp_config_kiro.json
        echo "---"
        echo ""
        echo "To install manually:"
        echo "For Kiro: Copy to ~/.kiro/settings/mcp.json"
        echo "For Claude: Copy to ~/Library/Application Support/Claude/claude_desktop_config.json"
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "Configuration complete!"
echo ""
echo "To test the server manually:"
echo "  cd $PROJECT_DIR"
echo "  source venv/bin/activate"
echo "  python -m you_are_my_eyes.server"
echo ""
