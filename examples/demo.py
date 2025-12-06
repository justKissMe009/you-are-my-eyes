"""
Comprehensive demo script for you-are-my-eyes MCP server.

This script demonstrates all the tools available in the MCP server:
- Browser tools (screenshots, DOM, accessibility)
- Document tools (PDF reading)
- Log tools (local log reading and filtering)
- System tools (clipboard access)
- Network monitoring

Run this script to see all features in action.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from you_are_my_eyes.browser_tools import (
    capture_browser_screenshot,
    get_page_dom,
    get_accessibility_tree,
    query_elements,
    enable_network_monitoring,
    get_network_requests,
    close_browser
)
from you_are_my_eyes.document_tools import (
    read_pdf,
    get_pdf_info
)
from you_are_my_eyes.log_tools import (
    read_local_log
)
from you_are_my_eyes.system_tools import (
    get_clipboard
)


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_result(result, show_content=True, max_length=200):
    """Print a result dictionary in a formatted way."""
    if result.get("success"):
        print("   ✓ Success")
        if show_content:
            for key, value in result.items():
                if key == "success":
                    continue
                if isinstance(value, str) and len(value) > max_length:
                    print(f"   {key}: {value[:max_length]}... (truncated)")
                elif isinstance(value, list) and len(value) > 3:
                    print(f"   {key}: [{len(value)} items]")
                else:
                    print(f"   {key}: {value}")
    else:
        print("   ✗ Failed")
        error = result.get("error", {})
        print(f"   Error Type: {error.get('type', 'Unknown')}")
        print(f"   Message: {error.get('message', 'No message')}")


async def demo_browser_tools():
    """Demonstrate browser tools."""
    print_section("BROWSER TOOLS")
    
    # Use a real URL for demo (file:// URLs are not supported by the browser tools)
    # Note: test_page.html is available for manual testing with a local web server
    test_url = "https://example.com"
    
    print(f"\n1. Capturing screenshot of test page...")
    print(f"   URL: {test_url}")
    result = await capture_browser_screenshot(url=test_url)
    print_result(result, show_content=False)
    if result.get("success"):
        print(f"   Title: {result.get('title')}")
        print(f"   URL: {result.get('url')}")
        print(f"   Screenshot size: {len(result.get('screenshot', ''))} bytes (base64)")
    
    print(f"\n2. Extracting DOM structure...")
    result = await get_page_dom(url=test_url)
    print_result(result, show_content=False)
    if result.get("success"):
        print(f"   Text content preview: {result.get('text_content', '')[:100]}...")
    
    print(f"\n3. Getting accessibility tree...")
    result = await get_accessibility_tree(url=test_url)
    print_result(result, show_content=False)
    if result.get("success"):
        tree = result.get('accessibility_tree', {})
        print(f"   Root role: {tree.get('role', 'unknown')}")
        print(f"   Children: {len(tree.get('children', []))} elements")
    
    print(f"\n4. Querying specific elements (headings)...")
    result = await query_elements(selector="h1", url=test_url)
    print_result(result, show_content=False)
    if result.get("success"):
        elements = result.get('elements', [])
        print(f"   Found {len(elements)} button(s)")
        for i, elem in enumerate(elements[:3], 1):
            print(f"   Button {i}: {elem.get('text_content', 'No text')}")


async def demo_network_monitoring():
    """Demonstrate network monitoring."""
    print_section("NETWORK MONITORING")
    
    print("\n1. Enabling network monitoring...")
    result = await enable_network_monitoring()
    print_result(result, show_content=False)
    
    print("\n2. Loading a page with network requests...")
    print("   (Using example.com)")
    test_url = "https://example.com"
    result = await capture_browser_screenshot(url=test_url)
    print_result(result, show_content=False)
    
    print("\n3. Retrieving captured network requests...")
    result = await get_network_requests()
    print_result(result, show_content=False)
    if result.get("success"):
        print(f"   Captured {result.get('count', 0)} request(s)")


def demo_document_tools():
    """Demonstrate document tools."""
    print_section("DOCUMENT TOOLS")
    
    # Get the path to test PDF
    test_pdf = Path(__file__).parent / "test_document.pdf"
    
    if not test_pdf.exists():
        print(f"\n   ⚠ Test PDF not found at {test_pdf}")
        print("   Skipping document tools demo")
        return
    
    print(f"\n1. Getting PDF info...")
    print(f"   File: {test_pdf.name}")
    result = get_pdf_info(str(test_pdf))
    print_result(result)
    
    print(f"\n2. Reading entire PDF...")
    result = read_pdf(str(test_pdf))
    print_result(result, max_length=150)
    
    print(f"\n3. Reading specific page range (page 1)...")
    result = read_pdf(str(test_pdf), start_page=1, end_page=1)
    print_result(result, max_length=150)


def demo_log_tools():
    """Demonstrate log tools."""
    print_section("LOG TOOLS")
    
    # Get the path to test log file
    test_log = Path(__file__).parent / "test_app.log"
    
    if not test_log.exists():
        print(f"\n   ⚠ Test log file not found at {test_log}")
        print("   Skipping log tools demo")
        return
    
    print(f"\n1. Reading entire log file...")
    print(f"   File: {test_log.name}")
    result = read_local_log(str(test_log))
    print_result(result, max_length=150)
    
    print(f"\n2. Reading last 5 lines...")
    result = read_local_log(str(test_log), lines=5)
    print_result(result, max_length=150)
    
    print(f"\n3. Filtering log entries (ERROR pattern)...")
    result = read_local_log(str(test_log), pattern="ERROR")
    print_result(result, max_length=150)
    if result.get("success"):
        print(f"   Matched lines: {result.get('lines_returned', 0)}")
    
    print(f"\n4. Combining filters (last 10 lines with WARNING)...")
    result = read_local_log(str(test_log), lines=10, pattern="WARNING")
    print_result(result, max_length=150)


def demo_system_tools():
    """Demonstrate system tools."""
    print_section("SYSTEM TOOLS")
    
    print("\n1. Getting clipboard content...")
    result = get_clipboard()
    print_result(result, max_length=100)
    
    if not result.get("success") or not result.get("content"):
        print("\n   💡 Tip: Copy some text to your clipboard and run this demo again!")


async def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print("  YOU ARE MY EYES - MCP Server Demo")
    print("  Comprehensive demonstration of all tools")
    print("=" * 70)
    
    try:
        # Browser and network tools (async)
        await demo_browser_tools()
        await demo_network_monitoring()
        
        # Document tools (sync)
        demo_document_tools()
        
        # Log tools (sync)
        demo_log_tools()
        
        # System tools (sync)
        demo_system_tools()
        
    finally:
        # Cleanup
        print("\n" + "=" * 70)
        print("  Cleaning up...")
        print("=" * 70)
        await close_browser()
        print("   ✓ Browser closed")
    
    print("\n" + "=" * 70)
    print("  Demo Complete!")
    print("=" * 70)
    print("\n📚 Available Tools:")
    print("   Browser: capture_browser_screenshot, get_page_dom, get_accessibility_tree, query_elements")
    print("   Network: enable_network_monitoring, get_network_requests")
    print("   Document: read_pdf, get_pdf_info")
    print("   Log: read_local_log, tail_local_log")
    print("   System: get_clipboard")
    print("\n💡 See individual demo files for more detailed examples:")
    print("   - examples/test_browser_tools_demo.py")
    print("   - examples/network_monitoring_demo.py")
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())
