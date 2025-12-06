#!/usr/bin/env python3
"""
Demo script for file upload and form submission functionality.

This script demonstrates the new enhanced browser interaction tools:
- upload_file(): Upload files to file input elements
- submit_form(): Submit forms and handle responses

Usage:
    python examples/file_upload_form_demo.py
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from you_are_my_eyes.browser_tools import (
    capture_browser_screenshot,
    fill_form_field,
    select_dropdown_option,
    upload_file,
    submit_form,
    click_element,
    close_browser
)


async def demo_file_upload_and_form_submission():
    """Demonstrate file upload and form submission functionality."""
    
    print("🚀 Enhanced Browser Interactions Demo: File Upload & Form Submission")
    print("=" * 70)
    
    # Get the path to our test HTML file
    html_file = Path(__file__).parent / "test_file_upload_form.html"
    test_file = Path(__file__).parent / "test_upload_file.txt"
    
    if not html_file.exists():
        print(f"❌ Test HTML file not found: {html_file}")
        return
    
    if not test_file.exists():
        print(f"❌ Test upload file not found: {test_file}")
        return
    
    file_url = f"file://{html_file.absolute()}"
    print(f"📄 Loading test page: {file_url}")
    
    try:
        # 1. Take initial screenshot
        print("\n1️⃣ Taking initial screenshot...")
        result = await capture_browser_screenshot(url=file_url)
        if result["success"]:
            print(f"✅ Screenshot captured: {len(result['screenshot'])} bytes")
            print(f"   Page title: {result['title']}")
        else:
            print(f"❌ Screenshot failed: {result['error']['message']}")
            return
        
        # 2. Test file upload
        print("\n2️⃣ Testing file upload...")
        
        # First fill in the description field
        print("   📝 Filling description field...")
        desc_result = await fill_form_field(
            selector="#description",
            value="This is a test file uploaded via the enhanced browser tools demo."
        )
        if desc_result["success"]:
            print(f"   ✅ Description filled: '{desc_result['new_value'][:50]}...'")
        else:
            print(f"   ❌ Description fill failed: {desc_result['error']['message']}")
        
        # Upload the file
        print("   📁 Uploading test file...")
        upload_result = await upload_file(
            file_input_selector="#file-input",
            file_path=str(test_file.absolute()),
            validate_file=True
        )
        
        if upload_result["success"]:
            print(f"   ✅ File uploaded successfully!")
            print(f"      File: {upload_result['file_path']}")
            print(f"      Size: {upload_result['file_size']} bytes")
            print(f"      Type: {upload_result['file_type']}")
            print(f"      Input: {upload_result['input_element']['selector']}")
            
            # Show uploaded files info
            if upload_result.get('uploaded_files'):
                for i, file_info in enumerate(upload_result['uploaded_files']):
                    print(f"      Uploaded file {i+1}: {file_info['name']} ({file_info['size']} bytes)")
        else:
            print(f"   ❌ File upload failed: {upload_result['error']['message']}")
        
        # 3. Test form submission (upload form)
        print("\n3️⃣ Testing upload form submission...")
        upload_form_result = await submit_form(form_selector="#upload-form")
        
        if upload_form_result["success"]:
            print(f"   ✅ Upload form submitted successfully!")
            print(f"      Method: {upload_form_result['form_method']}")
            print(f"      URL: {upload_form_result['previous_url']} -> {upload_form_result['result_url']}")
            print(f"      Navigation: {upload_form_result['navigation_occurred']}")
            print(f"      Status: {upload_form_result['status_code']}")
            
            if upload_form_result.get('success_indicators'):
                print(f"      Success indicators: {len(upload_form_result['success_indicators'])}")
                for indicator in upload_form_result['success_indicators'][:2]:  # Show first 2
                    print(f"        - {indicator['text'][:50]}...")
        else:
            print(f"   ❌ Upload form submission failed: {upload_form_result['error']['message']}")
        
        # 4. Test contact form
        print("\n4️⃣ Testing contact form...")
        
        # Fill contact form fields
        contact_fields = [
            ("#name", "John Doe"),
            ("#email", "john.doe@example.com"),
            ("#message", "This is a test message submitted via the enhanced browser tools. The form submission functionality is working correctly!")
        ]
        
        for selector, value in contact_fields:
            print(f"   📝 Filling {selector}...")
            field_result = await fill_form_field(selector=selector, value=value)
            if field_result["success"]:
                print(f"      ✅ Filled: '{field_result['new_value'][:30]}...'")
            else:
                print(f"      ❌ Failed: {field_result['error']['message']}")
        
        # Select dropdown option
        print("   📋 Selecting subject dropdown...")
        dropdown_result = await select_dropdown_option(
            selector="#subject",
            option="Technical Support",
            selection_method="text"
        )
        if dropdown_result["success"]:
            print(f"      ✅ Selected: {dropdown_result['selected_option']}")
        else:
            print(f"      ❌ Selection failed: {dropdown_result['error']['message']}")
        
        # Submit contact form
        print("   📤 Submitting contact form...")
        contact_form_result = await submit_form(form_selector="#contact-form")
        
        if contact_form_result["success"]:
            print(f"   ✅ Contact form submitted successfully!")
            print(f"      Method: {contact_form_result['form_method']}")
            print(f"      Status: {contact_form_result['status_code']}")
            
            # Show form data that was submitted
            if contact_form_result.get('form_data'):
                print(f"      Form data submitted:")
                for key, value in contact_form_result['form_data'].items():
                    display_value = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
                    print(f"        {key}: {display_value}")
        else:
            print(f"   ❌ Contact form submission failed: {contact_form_result['error']['message']}")
        
        # 5. Test GET form (search form)
        print("\n5️⃣ Testing GET form (search)...")
        
        # Fill search form
        search_result = await fill_form_field(
            selector="#query",
            value="enhanced browser interactions"
        )
        if search_result["success"]:
            print(f"   ✅ Search query filled: '{search_result['new_value']}'")
        
        # Select category
        category_result = await select_dropdown_option(
            selector="#category",
            option="Documentation",
            selection_method="text"
        )
        if category_result["success"]:
            print(f"   ✅ Category selected: {category_result['selected_option']}")
        
        # Submit search form
        print("   🔍 Submitting search form...")
        search_form_result = await submit_form(form_selector="#search-form")
        
        if search_form_result["success"]:
            print(f"   ✅ Search form submitted successfully!")
            print(f"      Method: {search_form_result['form_method']}")
            print(f"      URL changed: {search_form_result['navigation_occurred']}")
            print(f"      Final URL: {search_form_result['result_url']}")
        else:
            print(f"   ❌ Search form submission failed: {search_form_result['error']['message']}")
        
        # 6. Take final screenshot
        print("\n6️⃣ Taking final screenshot...")
        final_result = await capture_browser_screenshot()
        if final_result["success"]:
            print(f"✅ Final screenshot captured: {len(final_result['screenshot'])} bytes")
        
        print("\n🎉 Demo completed successfully!")
        print("\nKey features demonstrated:")
        print("  ✅ File upload with validation")
        print("  ✅ Form field filling")
        print("  ✅ Dropdown selection")
        print("  ✅ Form submission (POST and GET)")
        print("  ✅ Response handling and validation")
        print("  ✅ Error detection and reporting")
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up browser
        print("\n🧹 Cleaning up browser...")
        await close_browser()


async def demo_error_handling():
    """Demonstrate error handling capabilities."""
    
    print("\n🔧 Error Handling Demo")
    print("=" * 30)
    
    # Test invalid file upload
    print("1️⃣ Testing invalid file upload...")
    invalid_upload = await upload_file(
        file_input_selector="#nonexistent-input",
        file_path="/nonexistent/file.txt",
        validate_file=False
    )
    print(f"   Expected error: {invalid_upload['error']['message']}")
    
    # Test invalid form submission
    print("2️⃣ Testing invalid form submission...")
    invalid_form = await submit_form(form_selector="#nonexistent-form")
    print(f"   Expected error: {invalid_form['error']['message']}")
    
    # Test file validation
    print("3️⃣ Testing file validation...")
    file_validation = await upload_file(
        file_input_selector="#file-input",
        file_path="/nonexistent/file.txt",
        validate_file=True
    )
    print(f"   Expected error: {file_validation['error']['message']}")


if __name__ == "__main__":
    print("Starting Enhanced Browser Interactions Demo...")
    
    # Run the main demo
    asyncio.run(demo_file_upload_and_form_submission())
    
    # Run error handling demo
    asyncio.run(demo_error_handling())
    
    print("\n✨ All demos completed!")