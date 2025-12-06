"""
Demo script to show browser tools functionality.

This script demonstrates the browser tools API without actually running
the browser (to avoid requiring Playwright installation for demo purposes).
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
    query_elements
)


async def demo_browser_tools():
    """Demonstrate browser tools API."""
    
    print("=" * 60)
    print("Browser Tools Demo")
    print("=" * 60)
    
    # Demo 1: Invalid URL handling
    print("\n1. Testing invalid URL handling...")
    result = await capture_browser_screenshot(url="invalid-url")
    print(f"   Result: {result['success']}")
    print(f"   Error Type: {result['error']['type']}")
    print(f"   Message: {result['error']['message']}")
    
    # Demo 2: Empty selector handling
    print("\n2. Testing empty selector handling...")
    result = await query_elements(selector="")
    print(f"   Result: {result['success']}")
    print(f"   Error Type: {result['error']['type']}")
    print(f"   Message: {result['error']['message']}")
    
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)
    print("\nImplemented functions:")
    print("  ✓ capture_browser_screenshot(url)")
    print("  ✓ get_page_dom(url, selector)")
    print("  ✓ get_accessibility_tree(url)")
    print("  ✓ query_elements(selector, url)")
    print("\nFeatures:")
    print("  ✓ Lazy browser initialization")
    print("  ✓ Browser context management")
    print("  ✓ Screenshot compression (JPEG, 80% quality)")
    print("  ✓ DOM extraction with script/style filtering")
    print("  ✓ Accessibility tree extraction")
    print("  ✓ Element querying with CSS selectors")
    print("  ✓ Comprehensive error handling")


if __name__ == "__main__":
    asyncio.run(demo_browser_tools())
