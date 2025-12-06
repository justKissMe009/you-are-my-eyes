"""
Demo script for network monitoring functionality.

This script demonstrates how to use the network monitoring features
to capture and analyze HTTP requests made by the browser.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.you_are_my_eyes.browser_tools import (
    enable_network_monitoring,
    capture_browser_screenshot,
    get_network_requests,
    clear_network_requests,
    close_browser
)


async def main():
    """Run network monitoring demo."""
    print("=" * 60)
    print("Network Monitoring Demo")
    print("=" * 60)
    
    # Enable network monitoring
    print("\n1. Enabling network monitoring...")
    result = await enable_network_monitoring()
    if result["success"]:
        print("   ✓ Network monitoring enabled")
    else:
        print(f"   ✗ Failed: {result['error']}")
        return
    
    # Clear any previous requests
    print("\n2. Clearing previous requests...")
    result = await clear_network_requests()
    if result["success"]:
        print("   ✓ Requests cleared")
    
    # Navigate to a page that makes network requests
    print("\n3. Navigating to httpbin.org/html...")
    result = await capture_browser_screenshot(url="https://httpbin.org/html")
    if result["success"]:
        print(f"   ✓ Page loaded: {result['title']}")
    else:
        print(f"   ✗ Failed: {result['error']}")
        return
    
    # Get all captured requests
    print("\n4. Retrieving captured network requests...")
    result = await get_network_requests()
    if result["success"]:
        print(f"   ✓ Captured {result['count']} requests")
        
        # Display request details
        for i, req in enumerate(result["requests"][:5], 1):  # Show first 5
            print(f"\n   Request {i}:")
            print(f"     URL: {req['url']}")
            print(f"     Method: {req['method']}")
            print(f"     Status: {req['status_code']}")
            print(f"     Duration: {req['duration_ms']:.2f}ms")
            print(f"     Request Headers: {len(req['request_headers'])} headers")
            print(f"     Response Headers: {len(req['response_headers'])} headers")
        
        if result['count'] > 5:
            print(f"\n   ... and {result['count'] - 5} more requests")
    else:
        print(f"   ✗ Failed: {result['error']}")
    
    # Test URL filtering
    print("\n5. Testing URL pattern filtering...")
    result = await get_network_requests(url_pattern="httpbin")
    if result["success"]:
        print(f"   ✓ Found {result['count']} requests matching 'httpbin'")
        for req in result["requests"]:
            print(f"     - {req['method']} {req['url']}")
    else:
        print(f"   ✗ Failed: {result['error']}")
    
    # Navigate to another page
    print("\n6. Navigating to example.com...")
    result = await capture_browser_screenshot(url="https://example.com")
    if result["success"]:
        print(f"   ✓ Page loaded: {result['title']}")
    
    # Get all requests again
    print("\n7. Retrieving all captured requests...")
    result = await get_network_requests()
    if result["success"]:
        print(f"   ✓ Total captured: {result['count']} requests")
        
        # Count by domain
        domains = {}
        for req in result["requests"]:
            from urllib.parse import urlparse
            domain = urlparse(req['url']).netloc
            domains[domain] = domains.get(domain, 0) + 1
        
        print("\n   Requests by domain:")
        for domain, count in sorted(domains.items(), key=lambda x: x[1], reverse=True):
            print(f"     {domain}: {count} requests")
    
    # Cleanup
    print("\n8. Cleaning up...")
    await close_browser()
    print("   ✓ Browser closed")
    
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
