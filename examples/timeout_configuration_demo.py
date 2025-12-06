#!/usr/bin/env python3
"""
Demonstration of the timeout configuration system for browser operations.

This example shows how to:
1. Get current timeout configuration
2. Update specific timeout values
3. Reset to default values
4. Use timeout overrides in operations
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from you_are_my_eyes import browser_tools


async def demonstrate_timeout_configuration():
    """Demonstrate the timeout configuration system."""
    print("🕐 Timeout Configuration System Demo")
    print("=" * 50)
    
    try:
        # 1. Get current timeout configuration
        print("\n1. Getting current timeout configuration...")
        result = await browser_tools.get_timeout_configuration()
        if result["success"]:
            print("✓ Current timeout configuration:")
            for operation, timeout in result["timeout_config"].items():
                print(f"  {operation}: {timeout} seconds")
        else:
            print(f"✗ Failed to get configuration: {result}")
            return
        
        # 2. Update specific timeout values
        print("\n2. Updating timeout configuration...")
        print("   Setting element_wait to 15 seconds and navigation to 45 seconds...")
        result = await browser_tools.update_timeout_configuration(
            element_wait=15,
            navigation=45
        )
        if result["success"]:
            print("✓ Configuration updated successfully!")
            print(f"   Updated fields: {result['updated_fields']}")
            print("   New configuration:")
            for operation, timeout in result["new_config"].items():
                if operation in result["updated_fields"]:
                    print(f"  {operation}: {timeout} seconds ← UPDATED")
                else:
                    print(f"  {operation}: {timeout} seconds")
        else:
            print(f"✗ Failed to update configuration: {result}")
            return
        
        # 3. Demonstrate timeout validation
        print("\n3. Testing timeout validation...")
        print("   Trying to set an invalid timeout (negative value)...")
        result = await browser_tools.update_timeout_configuration(element_wait=-5)
        if not result["success"]:
            print("✓ Invalid timeout correctly rejected:")
            print(f"   Error: {result['error']['message']}")
        else:
            print("✗ Invalid timeout should have been rejected")
        
        # 4. Demonstrate timeout override in wait_for_element
        print("\n4. Testing timeout override in operations...")
        print("   Using wait_for_element with custom timeout...")
        
        # Create a simple HTML page for testing
        html_content = """
        <!DOCTYPE html>
        <html>
        <head><title>Timeout Test</title></head>
        <body>
            <h1>Timeout Configuration Test</h1>
            <p id="test-element">This element exists immediately</p>
            <script>
                // Add an element after 3 seconds
                setTimeout(() => {
                    const div = document.createElement('div');
                    div.id = 'delayed-element';
                    div.textContent = 'This element appears after 3 seconds';
                    document.body.appendChild(div);
                }, 3000);
            </script>
        </body>
        </html>
        """
        
        # Write test HTML file
        test_file = os.path.join(os.path.dirname(__file__), 'timeout_test.html')
        with open(test_file, 'w') as f:
            f.write(html_content)
        
        file_url = f"file://{os.path.abspath(test_file)}"
        
        # Test waiting for immediate element (should succeed quickly)
        print(f"   Waiting for immediate element with 2 second timeout...")
        result = await browser_tools.wait_for_element(
            selector="#test-element",
            url=file_url,
            timeout=2
        )
        if result["success"]:
            print(f"✓ Found immediate element in {result['wait_time']} seconds")
        else:
            print(f"✗ Failed to find immediate element: {result}")
        
        # Test waiting for delayed element (should succeed with longer timeout)
        print(f"   Waiting for delayed element with 5 second timeout...")
        result = await browser_tools.wait_for_element(
            selector="#delayed-element",
            timeout=5
        )
        if result["success"]:
            print(f"✓ Found delayed element in {result['wait_time']} seconds")
        else:
            print(f"✗ Failed to find delayed element: {result}")
        
        # Clean up test file
        try:
            os.remove(test_file)
        except:
            pass
        
        # 5. Reset to default configuration
        print("\n5. Resetting to default configuration...")
        result = await browser_tools.reset_timeout_configuration()
        if result["success"]:
            print("✓ Configuration reset to defaults!")
            print("   Default configuration:")
            for operation, timeout in result["new_config"].items():
                print(f"  {operation}: {timeout} seconds")
        else:
            print(f"✗ Failed to reset configuration: {result}")
        
        print("\n🎉 Timeout configuration demo completed successfully!")
        
    except Exception as e:
        print(f"\n💥 Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up browser
        try:
            await browser_tools.close_browser()
        except:
            pass


async def main():
    """Main demo function."""
    await demonstrate_timeout_configuration()


if __name__ == "__main__":
    asyncio.run(main())