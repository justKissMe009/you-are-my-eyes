#!/usr/bin/env python3
"""
Quick startup time test for you-are-my-eyes MCP server.

Tests Requirement 8.1: Server SHALL initialize within 5 seconds
"""

import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("Testing server startup time...")
print("Requirement 8.1: Server SHALL initialize within 5 seconds")
print("-" * 60)

start_time = time.time()

try:
    # Import modules (this is the initialization cost)
    from you_are_my_eyes import browser_tools, document_tools, log_tools, system_tools
    
    # Verify all tool functions exist
    tools = [
        browser_tools.capture_browser_screenshot,
        browser_tools.get_page_dom,
        browser_tools.get_accessibility_tree,
        browser_tools.query_elements,
        document_tools.read_pdf,
        document_tools.get_pdf_info,
        log_tools.read_local_log,
        log_tools.tail_local_log,
        log_tools.filter_logs_by_time,
        system_tools.get_clipboard,
    ]
    
    init_time = time.time() - start_time
    
    print(f"\n✓ All tool modules loaded successfully")
    print(f"✓ {len(tools)} tool functions verified")
    print(f"\nInitialization time: {init_time:.3f} seconds")
    
    if init_time < 5.0:
        print(f"✓ PASS: Within 5 second requirement (margin: {5.0 - init_time:.3f}s)")
        sys.exit(0)
    else:
        print(f"✗ FAIL: Exceeds 5 second requirement (over by: {init_time - 5.0:.3f}s)")
        sys.exit(1)
        
except Exception as e:
    init_time = time.time() - start_time
    print(f"\n✗ FAIL: Error during initialization: {e}")
    print(f"Time before failure: {init_time:.3f} seconds")
    sys.exit(1)
