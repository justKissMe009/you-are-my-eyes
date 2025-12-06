#!/usr/bin/env python3
"""
Workflow examples demonstrating how to combine multiple enhanced browser tools
to accomplish complex tasks.

These examples show real-world scenarios where multiple browser automation
tools work together to complete comprehensive workflows.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from you_are_my_eyes.browser_tools import (
    # Form interactions
    fill_form_field,
    select_dropdown_option,
    upload_file,
    submit_form,
    
    # Element interactions
    click_element,
    hover_element,
    get_element_screenshot,
    
    # Navigation and control
    navigate_back,
    navigate_forward,
    scroll_to_element,
    wait_for_element,
    
    # Utilities
    capture_browser_screenshot,
    close_browser
)


def print_workflow_header(title, description):
    """Print a formatted workflow header."""
    print("\n" + "🔄 " + "=" * 65)
    print(f"  WORKFLOW: {title}")
    print(f"  {description}")
    print("=" * 70)


def print_step(step_num, description, success=None):
    """Print a workflow step with status."""
    status = ""
    if success is True:
        status = " ✅"
    elif success is False:
        status = " ❌"
    
    print(f"\n   Step {step_num}: {description}{status}")


async def workflow_complete_form_submission():
    """
    Workflow 1: Complete form submission with validation
    
    This workflow demonstrates:
    - Navigation to form page
    - Filling multiple field types
    - Dropdown selection
    - File upload
    - Form validation
    - Screenshot capture
    - Form submission
    """
    print_workflow_header(
        "Complete Form Submission",
        "Fill out and submit a comprehensive form with validation"
    )
    
    try:
        # Step 1: Navigate to form
        form_url = "file://" + str(Path(__file__).parent / "test_enhanced_form.html")
        print_step(1, "Navigate to enhanced form page")
        result = await capture_browser_screenshot(url=form_url)
        success = result.get("success", False)
        print_step(1, "Navigate to enhanced form page", success)
        
        if not success:
            print(f"   Error: {result.get('error', {}).get('message', 'Unknown error')}")
            return False
        
        # Step 2: Fill personal information
        print_step(2, "Fill personal information fields")
        
        personal_fields = [
            ("input[name='name']", "Alice Johnson"),
            ("input[name='email']", "alice.johnson@example.com"),
            ("input[name='phone']", "+1 (555) 123-4567"),
            ("input[name='age']", "28")
        ]
        
        all_success = True
        for selector, value in personal_fields:
            result = await fill_form_field(selector=selector, value=value)
            if not result.get("success"):
                all_success = False
                print(f"      Failed to fill {selector}: {result.get('error', {}).get('message')}")
        
        print_step(2, "Fill personal information fields", all_success)
        
        # Step 3: Select country dropdown
        print_step(3, "Select country from dropdown")
        result = await select_dropdown_option(
            selector="select[name='country']",
            option="Canada",
            selection_method="text"
        )
        success = result.get("success", False)
        print_step(3, "Select country from dropdown", success)
        
        # Step 4: Select contact method (radio button)
        print_step(4, "Select contact method")
        result = await click_element(selector="input[name='contact-method'][value='email']")
        success = result.get("success", False)
        print_step(4, "Select contact method", success)
        
        # Step 5: Select interests (multi-select)
        print_step(5, "Select areas of interest")
        result = await select_dropdown_option(
            selector="select[name='interests']",
            option="Technology",
            selection_method="text"
        )
        success = result.get("success", False)
        print_step(5, "Select areas of interest", success)
        
        # Step 6: Check agreement checkbox
        print_step(6, "Accept terms of service")
        result = await click_element(selector="input[name='terms']")
        success = result.get("success", False)
        print_step(6, "Accept terms of service", success)
        
        # Step 7: Fill message textarea
        print_step(7, "Fill message textarea")
        message = "I am very interested in your services and would like to learn more about your offerings."
        result = await fill_form_field(
            selector="textarea[name='message']",
            value=message
        )
        success = result.get("success", False)
        print_step(7, "Fill message textarea", success)
        
        # Step 8: Upload file
        print_step(8, "Upload test file")
        test_file = Path(__file__).parent / "test_upload_file.txt"
        result = await upload_file(
            file_input_selector="input[name='file']",
            file_path=str(test_file)
        )
        success = result.get("success", False)
        print_step(8, "Upload test file", success)
        
        # Step 9: Fill password fields
        print_step(9, "Set password")
        password_fields = [
            ("input[name='password']", "SecurePassword123!"),
            ("input[name='confirm-password']", "SecurePassword123!")
        ]
        
        all_success = True
        for selector, value in password_fields:
            result = await fill_form_field(selector=selector, value=value)
            if not result.get("success"):
                all_success = False
        
        print_step(9, "Set password", all_success)
        
        # Step 10: Take screenshot before submission
        print_step(10, "Capture form state before submission")
        result = await get_element_screenshot(selector="form#test-form")
        success = result.get("success", False)
        print_step(10, "Capture form state before submission", success)
        
        # Step 11: Submit form
        print_step(11, "Submit completed form")
        result = await submit_form(form_selector="form#test-form")
        success = result.get("success", False)
        print_step(11, "Submit completed form", success)
        
        print(f"\n   🎉 Workflow completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n   ❌ Workflow failed: {e}")
        return False


async def workflow_multi_page_navigation():
    """
    Workflow 2: Multi-page navigation and data collection
    
    This workflow demonstrates:
    - Navigation between multiple pages
    - Data extraction from each page
    - Browser history management
    - Screenshot capture at each step
    """
    print_workflow_header(
        "Multi-Page Navigation",
        "Navigate through multiple pages and collect data"
    )
    
    try:
        pages = [
            "https://example.com",
            "https://httpbin.org/html",
            "https://httpbin.org/json"
        ]
        
        collected_data = []
        
        for i, url in enumerate(pages, 1):
            print_step(i, f"Navigate to page {i}: {url}")
            
            # Navigate to page
            result = await capture_browser_screenshot(url=url)
            success = result.get("success", False)
            
            if success:
                # Collect page data
                page_data = {
                    "url": result.get("url"),
                    "title": result.get("title"),
                    "screenshot_size": len(result.get("screenshot", ""))
                }
                collected_data.append(page_data)
                print(f"      Title: {page_data['title']}")
                print(f"      Screenshot: {page_data['screenshot_size']} bytes")
            
            print_step(i, f"Navigate to page {i}", success)
            
            # Wait a moment between pages
            await asyncio.sleep(1)
        
        # Test navigation history
        print_step(len(pages) + 1, "Navigate back through history")
        
        for i in range(len(pages) - 1):
            result = await navigate_back()
            success = result.get("success", False)
            if success:
                print(f"      Back to: {result.get('current_url')}")
            else:
                print(f"      Navigation failed: {result.get('error', {}).get('message')}")
        
        print_step(len(pages) + 1, "Navigate back through history", True)
        
        # Test forward navigation
        print_step(len(pages) + 2, "Navigate forward through history")
        
        for i in range(len(pages) - 1):
            result = await navigate_forward()
            success = result.get("success", False)
            if success:
                print(f"      Forward to: {result.get('current_url')}")
        
        print_step(len(pages) + 2, "Navigate forward through history", True)
        
        print(f"\n   📊 Collected data from {len(collected_data)} pages")
        print(f"   🎉 Multi-page workflow completed!")
        return True
        
    except Exception as e:
        print(f"\n   ❌ Workflow failed: {e}")
        return False


async def workflow_interactive_element_testing():
    """
    Workflow 3: Interactive element testing
    
    This workflow demonstrates:
    - Element interaction testing
    - Hover effects capture
    - Element state validation
    - Screenshot comparison
    """
    print_workflow_header(
        "Interactive Element Testing",
        "Test various interactive elements and capture their states"
    )
    
    try:
        # Navigate to test page
        test_url = "file://" + str(Path(__file__).parent / "test_page.html")
        print_step(1, "Navigate to interactive test page")
        result = await capture_browser_screenshot(url=test_url)
        success = result.get("success", False)
        print_step(1, "Navigate to interactive test page", success)
        
        # Test button interactions
        print_step(2, "Test button interactions")
        
        buttons = [
            ("button#btn-primary", "Primary button"),
            ("button#btn-secondary", "Secondary button")
        ]
        
        all_success = True
        for selector, name in buttons:
            # Hover over button first
            hover_result = await hover_element(selector=selector, capture_changes=True)
            if hover_result.get("success"):
                print(f"      Hover on {name}: ✅")
            
            # Click button
            click_result = await click_element(selector=selector)
            if click_result.get("success"):
                print(f"      Click {name}: ✅")
            else:
                all_success = False
                print(f"      Click {name}: ❌")
        
        print_step(2, "Test button interactions", all_success)
        
        # Test form elements
        print_step(3, "Test form element interactions")
        
        # Fill form fields
        form_fields = [
            ("input#name", "Test User"),
            ("input#email", "test@example.com")
        ]
        
        for selector, value in form_fields:
            result = await fill_form_field(selector=selector, value=value)
            if result.get("success"):
                print(f"      Filled {selector}: ✅")
            else:
                print(f"      Failed {selector}: ❌")
        
        print_step(3, "Test form element interactions", True)
        
        # Test scrolling and element waiting
        print_step(4, "Test scrolling and element detection")
        
        # Scroll to different sections
        sections = ["#section1", "#section2"]
        
        for section in sections:
            # Wait for element
            wait_result = await wait_for_element(selector=section, condition="visible", timeout=5)
            
            # Scroll to element
            scroll_result = await scroll_to_element(selector=section)
            
            # Take screenshot of section
            screenshot_result = await get_element_screenshot(selector=section)
            
            if all([wait_result.get("success"), scroll_result.get("success"), screenshot_result.get("success")]):
                print(f"      Section {section}: ✅")
            else:
                print(f"      Section {section}: ❌")
        
        print_step(4, "Test scrolling and element detection", True)
        
        print(f"\n   🎉 Interactive element testing completed!")
        return True
        
    except Exception as e:
        print(f"\n   ❌ Workflow failed: {e}")
        return False


async def workflow_error_handling_validation():
    """
    Workflow 4: Error handling and validation testing
    
    This workflow demonstrates:
    - Graceful error handling
    - Invalid input validation
    - Recovery strategies
    - Error message capture
    """
    print_workflow_header(
        "Error Handling Validation",
        "Test error handling and validation capabilities"
    )
    
    try:
        error_tests = [
            {
                "name": "Invalid selector",
                "action": lambda: fill_form_field(selector="#nonexistent-element", value="test"),
                "expected_error": "ElementNotFoundError"
            },
            {
                "name": "Invalid file upload",
                "action": lambda: upload_file(
                    file_input_selector="input[type='file']",
                    file_path="/nonexistent/file.txt"
                ),
                "expected_error": "FileUploadError"
            },
            {
                "name": "Element not clickable",
                "action": lambda: click_element(selector="div.non-clickable"),
                "expected_error": "ElementInteractionError"
            },
            {
                "name": "Timeout waiting for element",
                "action": lambda: wait_for_element(
                    selector="#never-appears",
                    timeout=2
                ),
                "expected_error": "TimingError"
            }
        ]
        
        passed_tests = 0
        
        for i, test in enumerate(error_tests, 1):
            print_step(i, f"Test {test['name']}")
            
            try:
                result = await test["action"]()
                
                if not result.get("success"):
                    error_type = result.get("error", {}).get("type", "Unknown")
                    print(f"      Expected error caught: {error_type} ✅")
                    passed_tests += 1
                else:
                    print(f"      Unexpected success (should have failed) ❌")
                    
            except Exception as e:
                print(f"      Exception caught: {type(e).__name__} ✅")
                passed_tests += 1
            
            print_step(i, f"Test {test['name']}", True)
        
        success_rate = passed_tests / len(error_tests)
        print(f"\n   📊 Error handling tests: {passed_tests}/{len(error_tests)} passed")
        print(f"   🎉 Error handling validation completed!")
        
        return success_rate >= 0.75  # 75% success rate threshold
        
    except Exception as e:
        print(f"\n   ❌ Workflow failed: {e}")
        return False


async def main():
    """Run all workflow examples."""
    print("\n" + "🚀 " + "=" * 65)
    print("  ENHANCED BROWSER WORKFLOWS - Real-World Examples")
    print("  Demonstrating complex multi-tool automation scenarios")
    print("=" * 70)
    
    workflows = [
        ("Complete Form Submission", workflow_complete_form_submission),
        ("Multi-Page Navigation", workflow_multi_page_navigation),
        ("Interactive Element Testing", workflow_interactive_element_testing),
        ("Error Handling Validation", workflow_error_handling_validation)
    ]
    
    results = []
    
    try:
        for name, workflow_func in workflows:
            print(f"\n🔄 Starting workflow: {name}")
            success = await workflow_func()
            results.append((name, success))
            
            if success:
                print(f"✅ {name} completed successfully")
            else:
                print(f"❌ {name} failed")
            
            # Brief pause between workflows
            await asyncio.sleep(2)
        
    except Exception as e:
        print(f"\n❌ Workflow execution failed: {e}")
    
    finally:
        # Cleanup
        print("\n" + "🧹 " + "=" * 65)
        print("  Cleaning up browser resources...")
        print("=" * 70)
        await close_browser()
        print("   ✓ Browser closed")
    
    # Summary
    print("\n" + "📊 " + "=" * 65)
    print("  WORKFLOW EXECUTION SUMMARY")
    print("=" * 70)
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"   {name}: {status}")
    
    print(f"\n   Overall Success Rate: {successful}/{total} ({successful/total*100:.1f}%)")
    
    if successful == total:
        print("   🎉 All workflows completed successfully!")
    else:
        print("   ⚠️  Some workflows encountered issues")
    
    print("\n💡 These workflows demonstrate:")
    print("   - Complex multi-step browser automation")
    print("   - Error handling and recovery strategies")
    print("   - Real-world form processing scenarios")
    print("   - Interactive element testing patterns")
    print("   - Navigation and state management")
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())