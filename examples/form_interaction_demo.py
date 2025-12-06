#!/usr/bin/env python3
"""
Demo script for enhanced browser form interaction tools.

This script demonstrates the new form filling and dropdown selection capabilities
added to the you-are-my-eyes MCP server.
"""

import asyncio
import json
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from you_are_my_eyes.browser_tools import (
    fill_form_field,
    select_dropdown_option,
    capture_browser_screenshot,
    close_browser
)


async def demo_form_interactions():
    """Demonstrate form interaction capabilities."""
    print("🚀 Enhanced Browser Form Interaction Demo")
    print("=" * 50)
    
    try:
        # Demo 1: Fill form fields on httpbin.org
        print("\n📝 Demo 1: Filling form fields")
        print("-" * 30)
        
        # Fill a text input field
        print("Filling customer name field...")
        result = await fill_form_field(
            selector="input[name='custname']",
            value="John Doe",
            url="https://httpbin.org/forms/post"
        )
        
        if result["success"]:
            print(f"✅ Successfully filled field:")
            print(f"   Field type: {result['field_type']}")
            print(f"   Previous value: '{result['previous_value']}'")
            print(f"   New value: '{result['new_value']}'")
        else:
            print(f"❌ Failed to fill field: {result['error']['message']}")
        
        # Fill email field
        print("\nFilling email field...")
        result = await fill_form_field(
            selector="input[name='custemail']",
            value="john.doe@example.com"
        )
        
        if result["success"]:
            print(f"✅ Successfully filled email field: '{result['new_value']}'")
        else:
            print(f"❌ Failed to fill email field: {result['error']['message']}")
        
        # Demo 2: Test form field validation
        print("\n🔍 Demo 2: Form field validation")
        print("-" * 30)
        
        # Try to fill a non-existent field
        print("Testing with non-existent field...")
        result = await fill_form_field(
            selector="#nonexistent-field",
            value="test value"
        )
        
        if not result["success"]:
            print(f"✅ Correctly handled non-existent field:")
            print(f"   Error type: {result['error']['type']}")
            print(f"   Error message: {result['error']['message']}")
        
        # Demo 3: Dropdown selection (if available)
        print("\n📋 Demo 3: Dropdown selection")
        print("-" * 30)
        
        # Try to select from a dropdown (this will likely fail on httpbin, but shows error handling)
        print("Testing dropdown selection...")
        result = await select_dropdown_option(
            selector="select[name='custtel']",
            option="Option 1",
            selection_method="text"
        )
        
        if result["success"]:
            print(f"✅ Successfully selected dropdown option:")
            print(f"   Selected option: '{result['selected_option']}'")
            print(f"   Selected value: '{result['selected_value']}'")
            print(f"   Available options: {len(result['available_options'])}")
        else:
            print(f"ℹ️  Dropdown not found (expected on this page):")
            print(f"   Error: {result['error']['message']}")
        
        # Demo 4: Dropdown validation
        print("\n🔍 Demo 4: Dropdown validation")
        print("-" * 30)
        
        # Test invalid selection method
        print("Testing invalid selection method...")
        result = await select_dropdown_option(
            selector="#any-selector",
            option="test",
            selection_method="invalid_method"
        )
        
        if not result["success"]:
            print(f"✅ Correctly handled invalid selection method:")
            print(f"   Error type: {result['error']['type']}")
            print(f"   Error message: {result['error']['message']}")
        
        # Demo 5: Take a screenshot of the final form state
        print("\n📸 Demo 5: Capturing final form state")
        print("-" * 30)
        
        screenshot_result = await capture_browser_screenshot()
        if screenshot_result["success"]:
            print(f"✅ Screenshot captured:")
            print(f"   URL: {screenshot_result['url']}")
            print(f"   Title: {screenshot_result['title']}")
            print(f"   Screenshot size: {len(screenshot_result['screenshot'])} characters (base64)")
        
        print("\n🎉 Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up browser resources
        print("\n🧹 Cleaning up browser resources...")
        await close_browser()
        print("✅ Cleanup completed")


async def demo_form_field_types():
    """Demonstrate different form field types."""
    print("\n🎯 Bonus Demo: Different Form Field Types")
    print("=" * 50)
    
    # Test different field types with a simple form
    test_cases = [
        {
            "name": "Text Input",
            "selector": "input[type='text']",
            "value": "Sample text input"
        },
        {
            "name": "Email Input", 
            "selector": "input[type='email']",
            "value": "test@example.com"
        },
        {
            "name": "Password Input",
            "selector": "input[type='password']", 
            "value": "secretpassword123"
        }
    ]
    
    # Navigate to a form page
    await capture_browser_screenshot(url="https://httpbin.org/forms/post")
    
    for test_case in test_cases:
        print(f"\nTesting {test_case['name']}...")
        result = await fill_form_field(
            selector=test_case["selector"],
            value=test_case["value"]
        )
        
        if result["success"]:
            print(f"✅ {test_case['name']}: '{result['new_value']}'")
        else:
            print(f"ℹ️  {test_case['name']}: {result['error']['message']}")


if __name__ == "__main__":
    print("Starting Enhanced Browser Form Interaction Demo...")
    asyncio.run(demo_form_interactions())
    
    print("\n" + "=" * 50)
    asyncio.run(demo_form_field_types())