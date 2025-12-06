#!/usr/bin/env python3
"""
Drag and Drop Demo Script

This script demonstrates the drag and drop functionality of the enhanced browser tools.
It tests various drag and drop scenarios using the test HTML page.
"""

import asyncio
import os
import sys
import logging
from pathlib import Path

# Add the src directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from you_are_my_eyes.browser_tools import (
    drag_and_drop,
    capture_browser_screenshot,
    close_browser
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_drag_and_drop():
    """Test drag and drop functionality with various scenarios."""
    
    # Get the path to our test HTML file
    test_file = Path(__file__).parent / "test_drag_drop.html"
    test_url = f"file://{test_file.absolute()}"
    
    print("🧪 Testing Drag and Drop Functionality")
    print("=" * 50)
    
    try:
        # Test 1: Basic drag and drop from item to drop zone
        print("\n📋 Test 1: Drag item1 to dropzone1")
        result = await drag_and_drop(
            source_selector="#item1",
            target_selector="#dropzone1",
            url=test_url
        )
        
        if result["success"]:
            print("✅ Successfully dragged item1 to dropzone1")
            print(f"   Drag distance: {result['drag_distance']}px")
            print(f"   Operation duration: {result['operation_duration']}s")
            print(f"   Position changed: {result['success_indicators']['position_changed']}")
        else:
            print("❌ Failed to drag item1 to dropzone1")
            if "error" in result:
                print(f"   Error: {result['error']['message']}")
        
        # Test 2: Drag another item to a different drop zone
        print("\n📋 Test 2: Drag item2 to dropzone2")
        result = await drag_and_drop(
            source_selector="#item2",
            target_selector="#dropzone2"
        )
        
        if result["success"]:
            print("✅ Successfully dragged item2 to dropzone2")
            print(f"   Drag distance: {result['drag_distance']}px")
            print(f"   Operation duration: {result['operation_duration']}s")
        else:
            print("❌ Failed to drag item2 to dropzone2")
            if "error" in result:
                print(f"   Error: {result['error']['message']}")
        
        # Test 3: Sortable list reordering
        print("\n📋 Test 3: Reorder sortable items (sort1 to sort3 position)")
        result = await drag_and_drop(
            source_selector="#sort1",
            target_selector="#sort3"
        )
        
        if result["success"]:
            print("✅ Successfully reordered sortable items")
            print(f"   Drag distance: {result['drag_distance']}px")
            print(f"   Operation duration: {result['operation_duration']}s")
        else:
            print("❌ Failed to reorder sortable items")
            if "error" in result:
                print(f"   Error: {result['error']['message']}")
        
        # Test 4: Error handling - invalid selectors
        print("\n📋 Test 4: Error handling with invalid selectors")
        result = await drag_and_drop(
            source_selector="#nonexistent-source",
            target_selector="#nonexistent-target"
        )
        
        if not result["success"]:
            print("✅ Correctly handled invalid selectors")
            if "error" in result:
                print(f"   Expected error: {result['error']['message']}")
        else:
            print("❌ Should have failed with invalid selectors")
        
        # Test 5: Take a final screenshot to see the results
        print("\n📋 Test 5: Capture final state screenshot")
        screenshot_result = await capture_browser_screenshot()
        
        if screenshot_result["success"]:
            print("✅ Successfully captured final screenshot")
            print(f"   Screenshot size: {len(screenshot_result['screenshot'])} characters (base64)")
            print(f"   Page title: {screenshot_result['title']}")
        else:
            print("❌ Failed to capture screenshot")
        
        print("\n🎉 Drag and Drop Testing Complete!")
        print("=" * 50)
        
        # Summary of all tests
        print("\n📊 Test Summary:")
        print("- Basic drag and drop: Tested item to drop zone")
        print("- Multiple drop zones: Tested different targets")
        print("- Sortable lists: Tested reordering functionality")
        print("- Error handling: Tested invalid selectors")
        print("- Screenshot capture: Verified final state")
        
    except Exception as e:
        logger.error(f"Test failed with exception: {e}", exc_info=True)
        print(f"❌ Test suite failed: {e}")
    
    finally:
        # Clean up browser resources
        await close_browser()
        print("\n🧹 Browser resources cleaned up")


async def test_drag_and_drop_validation():
    """Test drag and drop input validation."""
    
    print("\n🔍 Testing Input Validation")
    print("=" * 30)
    
    # Test empty selectors
    print("Testing empty source selector...")
    result = await drag_and_drop("", "#target")
    assert not result["success"], "Should fail with empty source selector"
    print("✅ Empty source selector correctly rejected")
    
    print("Testing empty target selector...")
    result = await drag_and_drop("#source", "")
    assert not result["success"], "Should fail with empty target selector"
    print("✅ Empty target selector correctly rejected")
    
    print("Testing whitespace-only selectors...")
    result = await drag_and_drop("   ", "#target")
    assert not result["success"], "Should fail with whitespace-only source selector"
    print("✅ Whitespace-only selectors correctly rejected")
    
    print("\n✅ All validation tests passed!")


if __name__ == "__main__":
    print("🚀 Starting Drag and Drop Demo")
    print("This demo will test the drag and drop functionality")
    print("using a local HTML test page with various interactive elements.")
    print()
    
    # Run validation tests first
    asyncio.run(test_drag_and_drop_validation())
    
    # Run main drag and drop tests
    asyncio.run(test_drag_and_drop())
    
    print("\n✨ Demo completed successfully!")