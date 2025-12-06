# Hackathon Demo Script: "You Are My Eyes"

## 🎯 Pitch (30 seconds)

"Ever tried to get help from GitHub Copilot on a UI bug, but had to manually describe what you're seeing? Or copy-paste log files? Or transcribe error messages?

**You Are My Eyes** solves this. It's an MCP server that gives AI assistants the ability to SEE your browser, READ your documents, ACCESS your logs, and MONITOR your network - all through natural language.

This is **vibe coding for vibe coding** - using AI to make AI assistance better."

## 📋 Demo Flow (5 minutes)

### Setup (Show Before Demo)
- VS Code open with GitHub Copilot
- Your hackathon project open
- MCP configuration visible

### Demo 1: The Problem (30 seconds)
**Show the old way:**
1. Open a webpage with an issue
2. Take manual screenshot
3. Upload to chat
4. Type description
5. Copy-paste HTML
6. Explain the problem

**Say:** "This is tedious and breaks flow. Watch what happens with You Are My Eyes..."

### Demo 2: Browser Context (1 minute)
**In Copilot Chat:**
```
Take a screenshot of https://example.com
```

**Copilot will:**
- Capture the screenshot
- Analyze the visual layout
- Describe what it sees

**Then ask:**
```
Get the DOM structure and tell me what the main navigation items are
```

**Say:** "The AI can now SEE and UNDERSTAND web pages without me describing anything."

### Demo 3: Log Analysis (1 minute)
**In Copilot Chat:**
```
Read the last 20 lines from /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/examples/test_app.log and find any errors
```

**Copilot will:**
- Read the log file
- Identify errors
- Suggest fixes

**Say:** "No more copy-pasting logs. The AI can access them directly."

### Demo 4: Document Reading (1 minute)
**In Copilot Chat:**
```
Read the PDF at /Users/nio/Desktop/you-are-my-eyes/you-are-my-eyes/examples/test_document.pdf and summarize it
```

**Copilot will:**
- Extract text from PDF
- Summarize content
- Answer questions about it

**Say:** "PDFs, specifications, documentation - all accessible to the AI."

### Demo 5: Network Monitoring (1.5 minutes)
**In Copilot Chat:**
```
Enable network monitoring
```

**Then open a webpage or make an API call**

**Then ask:**
```
Show me the network requests and analyze any failed API calls
```

**Copilot will:**
- Show captured HTTP requests
- Identify failures
- Suggest debugging steps

**Say:** "The AI can now debug API issues by seeing the actual network traffic."

### Demo 6: Clipboard (30 seconds)
**Copy some code or error message**

**In Copilot Chat:**
```
What's in my clipboard? Explain what this error means.
```

**Say:** "Even clipboard content is instantly available. No more pasting."

## 🎬 Closing (30 seconds)

**Key Points:**
1. **15 tools** that give AI assistants "eyes"
2. **Works offline** - perfect for corporate environments
3. **Property-based tested** - built with correctness in mind
4. **Open source** - ready to use today

**Call to Action:**
"This is vibe coding at its finest - removing friction between you and your AI assistant. The code is on GitHub, and it works with any MCP-compatible AI assistant."

## 🎨 Visual Aids

### Slide 1: The Problem
```
❌ Manual Context Sharing
├─ Take screenshots
├─ Copy-paste logs
├─ Transcribe errors
└─ Describe UI states
   → Breaks flow
   → Wastes time
   → Loses context
```

### Slide 2: The Solution
```
✅ You Are My Eyes MCP Server
├─ 🌐 Browser Tools (screenshots, DOM, accessibility)
├─ 📄 Document Tools (PDF reading)
├─ 📋 Log Tools (local & remote)
├─ 🔍 Network Tools (HTTP monitoring)
└─ 📎 System Tools (clipboard)
   → Natural language
   → Instant access
   → No context switching
```

### Slide 3: Architecture
```
┌─────────────────┐
│  GitHub Copilot │
│   (VS Code)     │
└────────┬────────┘
         │ MCP Protocol
         │
┌────────▼────────┐
│ You Are My Eyes │
│   MCP Server    │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼───┐
│Browser│  │ Logs │
└───────┘  └──────┘
```

## 🎤 Talking Points

### Why This Matters
- **Corporate environments** have security restrictions
- AI assistants are **blind** to local context
- Manual context sharing is **tedious**
- This bridges the gap **securely and locally**

### Technical Highlights
- Built with **MCP SDK** (Model Context Protocol)
- **Python 3.12** with modern async architecture
- **Property-based testing** with Hypothesis
- **15 tools** covering all major use cases
- **< 5 second** startup time

### Vibe Coding Philosophy
- Using AI to build better AI experiences
- Removing friction from developer workflow
- Making AI assistants true pair programming partners
- "See what I see, help me solve problems"

## 🔧 Backup Plan

If live demo fails:
1. Have a **pre-recorded video** ready
2. Show the **validation output** (`python validate_deployment.py`)
3. Walk through the **code architecture**
4. Show the **test results** (63 passing tests)

## 📝 Q&A Preparation

**Q: Does this work with other AI assistants?**
A: Yes! Any MCP-compatible assistant (Claude Desktop, Kiro, etc.)

**Q: Is it secure?**
A: Completely. Everything runs locally. No data sent to external servers.

**Q: What about Windows/Linux?**
A: Cross-platform. Python 3.10+ works everywhere.

**Q: Can I add more tools?**
A: Absolutely! The architecture is extensible. Just register new tools.

**Q: Performance?**
A: Server starts in < 0.2s. Most operations complete in < 10s.

**Q: What about remote servers?**
A: SSH support included for remote log access.

## 🎯 Success Metrics

Your demo is successful if judges:
1. ✅ Understand the problem (context gap)
2. ✅ See the solution working live
3. ✅ Recognize the "vibe coding" value
4. ✅ Want to try it themselves

## 🚀 Post-Demo

Have ready:
- GitHub repo link
- Installation instructions
- Quick start guide
- Your contact info

**Good luck! You've got this! 🎉**
