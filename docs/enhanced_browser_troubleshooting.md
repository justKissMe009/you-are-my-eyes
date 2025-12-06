# Enhanced Browser Tools - Troubleshooting Guide

This guide helps resolve common issues when using the enhanced browser interaction tools in the You Are My Eyes MCP server.

## Common Issues and Solutions

### Form Interaction Issues

#### Problem: "Element not found" when filling form fields
**Symptoms:**
- `fill_form_field` returns `ElementNotFoundError`
- Form fields exist but tool can't locate them

**Solutions:**
1. **Check selector syntax:**
   ```python
   # ❌ Incorrect
   selector = "#email-input"  # If element has name attribute
   
   # ✅ Correct
   selector = "input[name='email']"  # Use name attribute
   selector = "#email-input"         # Use ID if it exists
   selector = ".email-field"         # Use class if appropriate
   ```

2. **Wait for dynamic content:**
   ```python
   # Wait for element to appear first
   await wait_for_element(selector="input[name='email']", condition="visible", timeout=10)
   await fill_form_field(selector="input[name='email']", value="test@example.com")
   ```

3. **Check if element is in iframe:**
   - Elements inside iframes require special handling
   - Navigate to the iframe context first or use iframe-specific selectors

#### Problem: Form field won't accept input
**Symptoms:**
- Tool reports success but field remains empty
- Field appears disabled or readonly

**Solutions:**
1. **Check field state:**
   ```python
   # Verify field is not disabled or readonly
   result = await query_elements(selector="input[name='email']")
   # Check result for disabled/readonly attributes
   ```

2. **Try clicking field first:**
   ```python
   # Click to focus the field before filling
   await click_element(selector="input[name='email']")
   await fill_form_field(selector="input[name='email']", value="test@example.com")
   ```

3. **Use keyboard input as alternative:**
   ```python
   # Alternative approach using keyboard
   await click_element(selector="input[name='email']")
   await send_keyboard_input(keys="Control+a")  # Select all
   await send_keyboard_input(keys="test@example.com")
   ```

### Dropdown Selection Issues

#### Problem: Dropdown option not found
**Symptoms:**
- `select_dropdown_option` returns error about option not existing
- Dropdown has options but selection fails

**Solutions:**
1. **Check available options first:**
   ```python
   # Get all available options
   result = await select_dropdown_option(
       selector="select[name='country']",
       option="",  # Empty option to get list
       selection_method="text"
   )
   print(result.get("available_options", []))
   ```

2. **Try different selection methods:**
   ```python
   # Try by visible text
   await select_dropdown_option(selector="select", option="United States", selection_method="text")
   
   # Try by value attribute
   await select_dropdown_option(selector="select", option="us", selection_method="value")
   
   # Try by index
   await select_dropdown_option(selector="select", option="0", selection_method="index")
   ```

3. **Handle custom dropdowns:**
   ```python
   # For custom dropdowns (not <select> elements), use click interactions
   await click_element(selector=".dropdown-trigger")
   await wait_for_element(selector=".dropdown-option", condition="visible")
   await click_element(selector=".dropdown-option[data-value='us']")
   ```

### File Upload Issues

#### Problem: File upload fails
**Symptoms:**
- `upload_file` returns `FileUploadError`
- File exists but upload doesn't work

**Solutions:**
1. **Verify file path and permissions:**
   ```python
   import os
   file_path = "/path/to/file.txt"
   
   # Check file exists
   if not os.path.exists(file_path):
       print(f"File not found: {file_path}")
   
   # Check file is readable
   if not os.access(file_path, os.R_OK):
       print(f"File not readable: {file_path}")
   ```

2. **Use absolute paths:**
   ```python
   # ❌ Relative path might fail
   file_path = "documents/test.pdf"
   
   # ✅ Use absolute path
   import os
   file_path = os.path.abspath("documents/test.pdf")
   ```

3. **Check file input selector:**
   ```python
   # Verify the file input element exists
   result = await query_elements(selector="input[type='file']")
   if not result.get("elements"):
       print("No file input found")
   ```

### Element Interaction Issues

#### Problem: Click doesn't work or element not clickable
**Symptoms:**
- `click_element` returns `ElementInteractionError`
- Element exists but click has no effect

**Solutions:**
1. **Scroll element into view first:**
   ```python
   await scroll_to_element(selector="button#submit")
   await click_element(selector="button#submit")
   ```

2. **Wait for element to be clickable:**
   ```python
   await wait_for_element(selector="button#submit", condition="visible", timeout=10)
   await click_element(selector="button#submit")
   ```

3. **Check if element is obscured:**
   ```python
   # Try hovering first to reveal element
   await hover_element(selector="button#submit")
   await click_element(selector="button#submit")
   ```

4. **Use keyboard alternative:**
   ```python
   # Focus element and press Enter
   await click_element(selector="button#submit")
   await send_keyboard_input(keys="Enter")
   ```

### Navigation Issues

#### Problem: Navigation commands don't work
**Symptoms:**
- `navigate_back()` or `navigate_forward()` return errors
- Browser history seems empty

**Solutions:**
1. **Check if navigation is available:**
   ```python
   result = await navigate_back()
   if not result.get("success"):
       print(f"Cannot go back: {result.get('error', {}).get('message')}")
   ```

2. **Navigate to pages first:**
   ```python
   # Build up history by visiting pages
   await capture_browser_screenshot(url="https://example.com")
   await capture_browser_screenshot(url="https://httpbin.org")
   # Now navigation should work
   await navigate_back()
   ```

### Timeout Issues

#### Problem: Operations timeout too quickly or too slowly
**Symptoms:**
- `TimingError` or `TimeoutConfigurationError`
- Operations fail due to timing

**Solutions:**
1. **Check current timeout configuration:**
   ```python
   config = await get_timeout_configuration()
   print(config)
   ```

2. **Adjust timeouts for your needs:**
   ```python
   # Increase timeouts for slow pages
   await update_timeout_configuration(
       navigation=30,      # 30 seconds for navigation
       element_wait=15,    # 15 seconds for element waiting
       page_load=25        # 25 seconds for page loading
   )
   ```

3. **Reset to defaults if needed:**
   ```python
   await reset_timeout_configuration()
   ```

### Drag and Drop Issues

#### Problem: Drag and drop doesn't work
**Symptoms:**
- `drag_and_drop` reports success but elements don't move
- Elements are not draggable

**Solutions:**
1. **Verify elements are draggable:**
   ```python
   # Check if source element has draggable attribute
   result = await query_elements(selector="#drag-item")
   element = result.get("elements", [{}])[0]
   if not element.get("attributes", {}).get("draggable"):
       print("Element may not be draggable")
   ```

2. **Try alternative approach:**
   ```python
   # Use mouse events instead
   await hover_element(selector="#drag-item")
   await send_keyboard_input(keys="Control+c")  # Copy
   await click_element(selector="#drop-zone")
   await send_keyboard_input(keys="Control+v")  # Paste
   ```

## Performance Optimization

### Slow Form Filling
1. **Batch operations:**
   ```python
   # Fill multiple fields efficiently
   fields = [
       ("input[name='name']", "John Doe"),
       ("input[name='email']", "john@example.com"),
       ("input[name='phone']", "555-1234")
   ]
   
   for selector, value in fields:
       await fill_form_field(selector=selector, value=value)
   ```

2. **Reduce waiting times:**
   ```python
   # Use shorter timeouts for fast pages
   await update_timeout_configuration(element_wait=5)
   ```

### Memory Usage
1. **Close browser when done:**
   ```python
   # Always clean up
   try:
       # Your browser operations
       pass
   finally:
       await close_browser()
   ```

2. **Clear network requests:**
   ```python
   # Clear captured requests periodically
   await clear_network_requests()
   ```

## Error Handling Best Practices

### Robust Error Handling
```python
async def robust_form_fill(selector, value):
    """Example of robust form filling with error handling."""
    try:
        # Try primary approach
        result = await fill_form_field(selector=selector, value=value)
        if result.get("success"):
            return result
    except Exception as e:
        print(f"Primary approach failed: {e}")
    
    try:
        # Fallback: click then type
        await click_element(selector=selector)
        await send_keyboard_input(keys="Control+a")
        await send_keyboard_input(keys=value)
        return {"success": True, "method": "keyboard"}
    except Exception as e:
        print(f"Fallback approach failed: {e}")
        return {"success": False, "error": str(e)}
```

### Retry Logic
```python
import asyncio

async def retry_operation(operation, max_retries=3, delay=1):
    """Retry an operation with exponential backoff."""
    for attempt in range(max_retries):
        try:
            result = await operation()
            if result.get("success"):
                return result
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            await asyncio.sleep(delay * (2 ** attempt))
    
    return {"success": False, "error": "Max retries exceeded"}
```

## Getting Help

If you encounter issues not covered in this guide:

1. **Check the logs:** Enable debug logging to see detailed error information
2. **Test with simple cases:** Try the operation on a simple test page first
3. **Verify browser state:** Use `capture_browser_screenshot` to see current page state
4. **Check element existence:** Use `query_elements` to verify selectors work
5. **Review examples:** Look at `examples/enhanced_browser_demo.py` for working patterns

## Reporting Issues

When reporting issues, please include:
- The exact tool call that failed
- Error message and type
- Browser page URL (if applicable)
- Relevant HTML structure
- Steps to reproduce
- Expected vs actual behavior

This helps us diagnose and fix issues quickly.