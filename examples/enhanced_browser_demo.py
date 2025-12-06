#!/usr/bin/env python3
"""
Comprehensive demo script for enhanced browser interaction tools.

This script demonstrates all the new enhanced browser automation capabilities
added to the you-are-my-eyes MCP server, including:
- Form field filling and validation
- Element clicking and interaction
- Dropdown selection and file uploads
- Form submission with result capture
- Advanced navigation (back/forward/refresh)
- Element scrolling and waiting
- Hover interactions and element screenshots
- Keyboard input and shortcuts
- Drag and drop operations
- Timeout configuration management

Run this script to see all enhanced features in action.
"""

import asyncio
import json
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from you_are_my_eyes.browser_tools import (
    # Enhanced form interaction tools
    fill_form_field,
    select_dropdown_option,
    upload_file,
    submit_form,
    
    # Enhanced element interaction tools
    click_element,
    hover_element,
    get_element_screenshot,
    send_keyboard_input,
    drag_and_drop,
    
    # Enhanced navigation tools
    navigate_back,
    navigate_forward,
    refresh_page,
    scroll_to_element,
    wait_for_element,
    
    # Timeout configuration
    get_timeout_configuration,
    update_timeout_configuration,
    reset_timeout_configuration,
    
    # Existing tools for comparison
    capture_browser_screenshot,
    get_page_dom,
    close_browser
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
                    print(f"   {key}: [{len(value)} items] - {value[:3]}...")
                elif isinstance(value, dict) and len(str(value)) > max_length:
                    print(f"   {key}: {{...}} (dict with {len(value)} keys)")
                else:
                    print(f"   {key}: {value}")
    else:
        print("   ✗ Failed")
        error = result.get("error", {})
        print(f"   Error Type: {error.get('type', 'Unknown')}")
        print(f"   Message: {error.get('message', 'No message')}")
        if error.get("suggestion"):
            print(f"   Suggestion: {error.get('suggestion')}")


async def demo_timeout_configuration():
    """Demonstrate timeout configuration management."""
    print_section("TIMEOUT CONFIGURATION")
    
    print("\n1. Getting current timeout configuration...")
    result = await get_timeout_configuration()
    print_result(result)
    
    print("\n2. Updating timeout configuration...")
    result = await update_timeout_configuration(
        navigation=15,
        element_wait=8,
        page_load=20
    )
    print_result(result)
    
    print("\n3. Resetting to defaults...")
    result = await reset_timeout_configuration()
    print_result(result)


async def demo_form_interactions():
    """Demonstrate form interaction capabilities."""
    print_section("FORM INTERACTIONS")
    
    # Use the local test form
    test_form_url = "file://" + str(Path(__file__).parent / "test_form.html")
    
    print(f"\n1. Filling form fields...")
    print(f"   URL: {test_form_url}")
    
    # Fill text input
    print("\n   Filling name field...")
    result = await fill_form_field(
        selector="input[name='name']",
        value="John Doe",
        url=test_form_url
    )
    print_result(result)
    
    # Fill email field
    print("\n   Filling email field...")
    result = await fill_form_field(
        selector="input[name='email']",
        value="john.doe@example.com"
    )
    print_result(result)
    
    # Fill textarea
    print("\n   Filling message textarea...")
    result = await fill_form_field(
        selector="textarea[name='message']",
        value="This is a test message with multiple lines.\nSecond line here."
    )
    print_result(result)
    
    print("\n2. Dropdown selection...")
    result = await select_dropdown_option(
        selector="select[name='country']",
        option="United States",
        selection_method="text"
    )
    print_result(result)
    
    print("\n3. File upload...")
    # Create a test file if it doesn't exist
    test_file = Path(__file__).parent / "test_upload_file.txt"
    if not test_file.exists():
        test_file.write_text("This is a test file for upload demonstration.")
    
    result = await upload_file(
        file_input_selector="input[name='file']",
        file_path=str(test_file)
    )
    print_result(result)
    
    print("\n4. Form submission...")
    result = await submit_form(
        form_selector="form#test-form"
    )
    print_result(result)


async def demo_element_interactions():
    """Demonstrate element interaction capabilities."""
    print_section("ELEMENT INTERACTIONS")
    
    # Use the local test page
    test_page_url = "file://" + str(Path(__file__).parent / "test_page.html")
    
    print(f"\n1. Clicking elements...")
    print(f"   URL: {test_page_url}")
    
    # Click a button
    print("\n   Clicking test button...")
    result = await click_element(
        selector="button#test-button",
        url=test_page_url
    )
    print_result(result)
    
    # Click a link
    print("\n   Clicking navigation link...")
    result = await click_element(
        selector="a[href='#section2']"
    )
    print_result(result)
    
    print("\n2. Hover interactions...")
    result = await hover_element(
        selector="button#hover-button",
        capture_changes=True
    )
    print_result(result, show_content=False)
    
    print("\n3. Element screenshots...")
    result = await get_element_screenshot(
        selector="div#main-content"
    )
    print_result(result, show_content=False)
    if result.get("success"):
        print(f"   Screenshot size: {len(result.get('screenshot', ''))} bytes (base64)")
        print(f"   Element dimensions: {result.get('width')}x{result.get('height')}")


async def demo_keyboard_input():
    """Demonstrate keyboard input capabilities."""
    print_section("KEYBOARD INPUT")
    
    print("\n1. Sending keyboard shortcuts...")
    
    # Focus on an input field first
    await click_element(selector="input[name='name']")
    
    # Send Ctrl+A to select all
    print("\n   Sending Ctrl+A (Select All)...")
    result = await send_keyboard_input(
        keys="Control+a",
        target_selector="input[name='name']"
    )
    print_result(result)
    
    # Send some text
    print("\n   Typing replacement text...")
    result = await send_keyboard_input(
        keys="Jane Smith"
    )
    print_result(result)
    
    # Send Tab to move to next field
    print("\n   Sending Tab to move to next field...")
    result = await send_keyboard_input(keys="Tab")
    print_result(result)
    
    # Send Escape key
    print("\n   Sending Escape key...")
    result = await send_keyboard_input(keys="Escape")
    print_result(result)


async def demo_navigation():
    """Demonstrate navigation capabilities."""
    print_section("NAVIGATION CONTROLS")
    
    # Navigate to a page first
    await capture_browser_screenshot(url="https://example.com")
    
    print("\n1. Page refresh...")
    result = await refresh_page()
    print_result(result)
    
    # Navigate to another page
    await capture_browser_screenshot(url="https://httpbin.org/html")
    
    print("\n2. Navigate back...")
    result = await navigate_back()
    print_result(result)
    
    print("\n3. Navigate forward...")
    result = await navigate_forward()
    print_result(result)


async def demo_element_waiting_scrolling():
    """Demonstrate element waiting and scrolling."""
    print_section("ELEMENT WAITING & SCROLLING")
    
    # Use a page with content
    await capture_browser_screenshot(url="https://httpbin.org/html")
    
    print("\n1. Waiting for element to be visible...")
    result = await wait_for_element(
        selector="h1",
        condition="visible",
        timeout=5
    )
    print_result(result)
    
    print("\n2. Scrolling to element...")
    result = await scroll_to_element(
        selector="h1",
        behavior="smooth"
    )
    print_result(result)
    
    print("\n3. Waiting for element with text content...")
    result = await wait_for_element(
        selector="h1",
        condition="text",
        expected_text="Herman Melville",
        timeout=5
    )
    print_result(result)


async def demo_drag_and_drop():
    """Demonstrate drag and drop capabilities."""
    print_section("DRAG AND DROP")
    
    # Use the local drag and drop test page
    drag_drop_url = "file://" + str(Path(__file__).parent / "test_drag_drop.html")
    
    print(f"\n1. Performing drag and drop operation...")
    print(f"   URL: {drag_drop_url}")
    
    result = await drag_and_drop(
        source_selector="#drag-item",
        target_selector="#drop-zone",
        url=drag_drop_url
    )
    print_result(result)


async def demo_error_handling():
    """Demonstrate error handling capabilities."""
    print_section("ERROR HANDLING EXAMPLES")
    
    print("\n1. Invalid selector error...")
    result = await fill_form_field(
        selector="#nonexistent-field",
        value="test"
    )
    print_result(result)
    
    print("\n2. Invalid file upload...")
    result = await upload_file(
        file_input_selector="input[type='file']",
        file_path="/nonexistent/file.txt"
    )
    print_result(result)
    
    print("\n3. Element not clickable...")
    result = await click_element(
        selector="div#non-clickable-div"
    )
    print_result(result)
    
    print("\n4. Timeout error...")
    result = await wait_for_element(
        selector="#element-that-never-appears",
        timeout=2
    )
    print_result(result)


async def demo_workflow_example():
    """Demonstrate a complete workflow combining multiple tools."""
    print_section("COMPLETE WORKFLOW EXAMPLE")
    
    print("\n🎯 Workflow: Complete form filling and submission")
    print("   This demonstrates a real-world scenario combining multiple tools")
    
    # Step 1: Navigate to form
    test_form_url = "file://" + str(Path(__file__).parent / "test_form.html")
    print(f"\n   Step 1: Navigate to form page...")
    result = await capture_browser_screenshot(url=test_form_url)
    print_result(result, show_content=False)
    
    # Step 2: Fill form fields
    print(f"\n   Step 2: Fill all form fields...")
    
    fields = [
        ("input[name='name']", "Alice Johnson"),
        ("input[name='email']", "alice.johnson@company.com"),
        ("textarea[name='message']", "I am interested in your services.")
    ]
    
    for selector, value in fields:
        result = await fill_form_field(selector=selector, value=value)
        if result.get("success"):
            print(f"      ✓ Filled {selector}: '{value[:20]}...'")
        else:
            print(f"      ✗ Failed to fill {selector}")
    
    # Step 3: Select dropdown
    print(f"\n   Step 3: Select from dropdown...")
    result = await select_dropdown_option(
        selector="select[name='country']",
        option="Canada",
        selection_method="text"
    )
    if result.get("success"):
        print(f"      ✓ Selected: {result.get('selected_option')}")
    
    # Step 4: Upload file
    print(f"\n   Step 4: Upload file...")
    test_file = Path(__file__).parent / "test_upload_file.txt"
    result = await upload_file(
        file_input_selector="input[name='file']",
        file_path=str(test_file)
    )
    if result.get("success"):
        print(f"      ✓ Uploaded: {result.get('file_path')}")
    
    # Step 5: Take screenshot before submission
    print(f"\n   Step 5: Capture form state before submission...")
    result = await get_element_screenshot(selector="form#test-form")
    if result.get("success"):
        print(f"      ✓ Form screenshot captured ({result.get('width')}x{result.get('height')})")
    
    # Step 6: Submit form
    print(f"\n   Step 6: Submit form...")
    result = await submit_form(form_selector="form#test-form")
    if result.get("success"):
        print(f"      ✓ Form submitted successfully")
        print(f"      Final URL: {result.get('final_url')}")
    
    print(f"\n   🎉 Workflow completed successfully!")


async def main():
    """Run all enhanced browser tool demos."""
    print("\n" + "=" * 70)
    print("  ENHANCED BROWSER INTERACTIONS - Comprehensive Demo")
    print("  Demonstrating all new browser automation capabilities")
    print("=" * 70)
    
    try:
        # Configuration management
        await demo_timeout_configuration()
        
        # Core form interactions
        await demo_form_interactions()
        
        # Element interactions
        await demo_element_interactions()
        
        # Keyboard input
        await demo_keyboard_input()
        
        # Navigation controls
        await demo_navigation()
        
        # Element waiting and scrolling
        await demo_element_waiting_scrolling()
        
        # Drag and drop
        await demo_drag_and_drop()
        
        # Error handling examples
        await demo_error_handling()
        
        # Complete workflow example
        await demo_workflow_example()
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\n" + "=" * 70)
        print("  Cleaning up...")
        print("=" * 70)
        await close_browser()
        print("   ✓ Browser closed")
    
    print("\n" + "=" * 70)
    print("  Enhanced Browser Demo Complete!")
    print("=" * 70)
    print("\n📚 New Enhanced Tools Demonstrated:")
    print("   Form Interactions: fill_form_field, select_dropdown_option, upload_file, submit_form")
    print("   Element Interactions: click_element, hover_element, get_element_screenshot")
    print("   Keyboard Input: send_keyboard_input")
    print("   Navigation: navigate_back, navigate_forward, refresh_page")
    print("   Element Control: scroll_to_element, wait_for_element")
    print("   Advanced: drag_and_drop")
    print("   Configuration: timeout management tools")
    print("\n💡 Test Files Used:")
    print("   - examples/test_form.html (form interactions)")
    print("   - examples/test_page.html (element interactions)")
    print("   - examples/test_drag_drop.html (drag and drop)")
    print("   - examples/test_upload_file.txt (file upload)")
    print("\n🚀 Run individual demos:")
    print("   - examples/form_interaction_demo.py")
    print("   - examples/drag_drop_demo.py")
    print("   - examples/file_upload_form_demo.py")
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())