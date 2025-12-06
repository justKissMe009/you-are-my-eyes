"""
Tests for browser tools module.
"""

import base64
import pytest
from hypothesis import given, settings, strategies as st
from src.you_are_my_eyes.browser_tools import (
    capture_browser_screenshot,
    get_page_dom,
    get_accessibility_tree,
    query_elements,
    enable_network_monitoring,
    get_network_requests,
    clear_network_requests,
    close_browser,
    fill_form_field,
    select_dropdown_option,
    drag_and_drop
)


@pytest.mark.asyncio
async def test_browser_tools_import():
    """Test that browser tools can be imported successfully."""
    # This test just verifies imports work
    assert capture_browser_screenshot is not None
    assert get_page_dom is not None
    assert get_accessibility_tree is not None
    assert query_elements is not None


@pytest.mark.asyncio
async def test_invalid_url_format():
    """Test that invalid URL format is rejected."""
    result = await capture_browser_screenshot(url="not-a-valid-url")
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


@pytest.mark.asyncio
async def test_empty_selector():
    """Test that empty selector is rejected."""
    result = await query_elements(selector="")
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


# Feature: you-are-my-eyes-mcp, Property 1: Complete browser capture
# Validates: Requirements 1.1, 1.2, 2.1
@pytest.mark.asyncio
@settings(max_examples=5, deadline=90000)  # Reduced examples for browser automation, longer deadline
@given(
    url=st.sampled_from([
        "https://example.com",
        "https://httpbin.org/html"
    ])
)
async def test_complete_browser_capture(url):
    """
    Property test: For any valid URL, when capturing browser state,
    the returned data should contain a valid screenshot (base64 encoded image),
    DOM structure (non-empty object), and accessibility tree (non-empty object).
    
    This test validates that the complete browser capture workflow works correctly
    across different URLs and returns all required data structures.
    """
    # Capture screenshot
    screenshot_result = await capture_browser_screenshot(url=url)
    
    # Skip test if network issues occur (flaky external URLs)
    if not screenshot_result["success"]:
        if "timeout" in str(screenshot_result.get("error", {})).lower():
            pytest.skip(f"Network timeout for {url} - skipping flaky test")
        else:
            assert False, f"Screenshot capture failed: {screenshot_result.get('error')}"
    
    # Verify screenshot is present and valid base64
    assert "screenshot" in screenshot_result, "Screenshot missing from result"
    assert isinstance(screenshot_result["screenshot"], str), "Screenshot should be a string"
    assert len(screenshot_result["screenshot"]) > 0, "Screenshot should not be empty"
    
    # Verify it's valid base64 by attempting to decode
    try:
        decoded = base64.b64decode(screenshot_result["screenshot"])
        assert len(decoded) > 0, "Decoded screenshot should not be empty"
        # Verify it starts with JPEG magic bytes (FF D8 FF)
        assert decoded[0:2] == b'\xff\xd8', "Screenshot should be JPEG format"
    except Exception as e:
        pytest.fail(f"Screenshot is not valid base64 or JPEG: {e}")
    
    # Verify URL is present
    assert "url" in screenshot_result, "URL missing from result"
    assert screenshot_result["url"] == url or screenshot_result["url"].startswith(url), \
        f"URL mismatch: expected {url}, got {screenshot_result['url']}"
    
    # Get DOM structure (without navigating again - should use current page)
    dom_result = await get_page_dom()
    
    # Verify DOM extraction succeeded
    assert dom_result["success"] is True, f"DOM extraction failed: {dom_result.get('error')}"
    
    # Verify DOM is present and non-empty
    assert "dom" in dom_result, "DOM missing from result"
    assert dom_result["dom"] is not None, "DOM should not be None"
    assert isinstance(dom_result["dom"], dict), "DOM should be a dictionary"
    assert len(dom_result["dom"]) > 0, "DOM should not be empty"
    
    # Verify DOM has expected structure
    assert "type" in dom_result["dom"], "DOM should have 'type' field"
    assert dom_result["dom"]["type"] == "element", "DOM root should be an element"
    
    # Get accessibility tree (without navigating again)
    accessibility_result = await get_accessibility_tree()
    
    # Verify accessibility tree extraction succeeded
    assert accessibility_result["success"] is True, \
        f"Accessibility tree extraction failed: {accessibility_result.get('error')}"
    
    # Verify accessibility tree is present and non-empty
    assert "accessibility_tree" in accessibility_result, "Accessibility tree missing from result"
    assert accessibility_result["accessibility_tree"] is not None, "Accessibility tree should not be None"
    assert isinstance(accessibility_result["accessibility_tree"], dict), \
        "Accessibility tree should be a dictionary"
    assert len(accessibility_result["accessibility_tree"]) > 0, "Accessibility tree should not be empty"
    
    # Verify accessibility tree has expected structure (should have 'role' at minimum)
    assert "role" in accessibility_result["accessibility_tree"], \
        "Accessibility tree should have 'role' field"


@pytest.mark.asyncio
async def test_network_monitoring_basic():
    """Test basic network monitoring functionality."""
    # Enable network monitoring
    enable_result = await enable_network_monitoring()
    assert enable_result["success"] is True
    
    # Clear any previous requests
    clear_result = await clear_network_requests()
    assert clear_result["success"] is True
    
    # Navigate to a page that makes network requests
    screenshot_result = await capture_browser_screenshot(url="https://httpbin.org/html")
    assert screenshot_result["success"] is True
    
    # Get captured requests
    requests_result = await get_network_requests()
    assert requests_result["success"] is True
    assert "requests" in requests_result
    assert isinstance(requests_result["requests"], list)
    
    # Should have captured at least the main page request
    assert requests_result["count"] > 0, "Should have captured at least one request"
    
    # Verify request structure
    if requests_result["count"] > 0:
        first_request = requests_result["requests"][0]
        assert "url" in first_request
        assert "method" in first_request
        assert "status_code" in first_request
        assert "request_headers" in first_request
        assert "response_headers" in first_request
        assert "timestamp" in first_request
        assert "duration_ms" in first_request


@pytest.mark.asyncio
async def test_network_monitoring_url_filtering():
    """Test URL pattern filtering for network requests."""
    # Enable network monitoring
    await enable_network_monitoring()
    
    # Clear previous requests
    await clear_network_requests()
    
    # Navigate to a page
    await capture_browser_screenshot(url="https://httpbin.org/html")
    
    # Get all requests
    all_requests = await get_network_requests()
    assert all_requests["success"] is True
    
    # Filter by URL pattern
    filtered_requests = await get_network_requests(url_pattern="httpbin")
    assert filtered_requests["success"] is True
    assert filtered_requests["count"] > 0
    
    # Verify all returned requests match the pattern
    for req in filtered_requests["requests"]:
        assert "httpbin" in req["url"], f"Request URL {req['url']} should contain 'httpbin'"


@pytest.mark.asyncio
async def test_fill_form_field_basic():
    """Test basic form field filling functionality."""
    # Test with a non-existent field to verify error handling
    result = await fill_form_field(
        selector="input[name='nonexistent']",
        value="Test Value",
        url="https://httpbin.org/forms/post"
    )
    
    # Should fail gracefully with FormInteractionError
    assert result["success"] is False
    assert result["error"]["type"] == "FormInteractionError"
    assert "not found" in result["error"]["message"].lower() or "field not found" in result["error"]["message"].lower()


@pytest.mark.asyncio
async def test_fill_form_field_validation():
    """Test form field filling validation."""
    # Test empty selector
    result = await fill_form_field(selector="", value="test")
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"
    
    # Test None value
    result = await fill_form_field(selector="#test", value=None)
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


@pytest.mark.asyncio
async def test_select_dropdown_option_basic():
    """Test basic dropdown selection functionality."""
    # Navigate to httpbin.org form first
    await capture_browser_screenshot(url="https://httpbin.org/forms/post")
    
    # Try to find any select element on the page
    result = await select_dropdown_option(
        selector="#nonexistent-dropdown",
        option="test",
        selection_method="text"
    )
    
    # Should fail with FormInteractionError for non-existent dropdown
    assert result["success"] is False
    assert result["error"]["type"] == "FormInteractionError"
    assert ("not found" in result["error"]["message"].lower() or 
            "failed to select dropdown option" in result["error"]["message"].lower())


@pytest.mark.asyncio
async def test_select_dropdown_option_error_handling():
    """Test dropdown selection error handling."""
    # Test with non-existent dropdown (without navigating)
    result = await select_dropdown_option(
        selector="#nonexistent-dropdown",
        option="test",
        selection_method="text"
    )
    
    assert result["success"] is False
    assert result["error"]["type"] == "FormInteractionError"


@pytest.mark.asyncio
async def test_dropdown_validation():
    """Test dropdown selection validation."""
    # Test empty selector
    result = await select_dropdown_option(selector="", option="test")
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"
    
    # Test None option
    result = await select_dropdown_option(selector="#test", option=None)
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"
    
    # Test invalid selection method
    result = await select_dropdown_option(selector="#test", option="test", selection_method="invalid")
    assert result["success"] is False
    assert result["error"]["type"] == "InvalidInputError"


# Feature: enhanced-browser-interactions, Property 18: Drag and drop error handling
# Validates: Requirements 9.4, 9.5
@pytest.mark.asyncio
@settings(max_examples=10, deadline=60000)  # Reduced examples for browser automation
@given(
    source_selector=st.sampled_from([
        "#nonexistent-source",
        ".missing-element", 
        "[data-id='not-found']",
        "invalid-selector-syntax}",
        "",
        "   ",
        "#disabled-element",
        ".hidden-element"
    ]),
    target_selector=st.sampled_from([
        "#nonexistent-target",
        ".missing-drop-zone",
        "[data-drop='not-found']", 
        "invalid-target-syntax}",
        "",
        "   ",
        "#readonly-target",
        ".invisible-target"
    ])
)
async def test_drag_and_drop_error_handling(source_selector, target_selector):
    """
    Property test: For any invalid source or target selectors, or non-draggable elements,
    the drag and drop operation should fail gracefully and return error messages with
    element state information and clear feedback about element capabilities.
    
    This test validates that drag and drop error handling works correctly across
    different types of invalid inputs and provides helpful error messages.
    """
    # Test drag and drop with invalid selectors
    result = await drag_and_drop(
        source_selector=source_selector,
        target_selector=target_selector,
        url="https://httpbin.org/html"  # Simple page without drag/drop elements
    )
    
    # Should always fail with invalid/nonexistent selectors
    assert result["success"] is False, f"Expected failure for selectors: {source_selector} -> {target_selector}"
    
    # Should have error information
    assert "error" in result, "Error information should be present"
    assert "type" in result["error"], "Error should have a type"
    assert "message" in result["error"], "Error should have a message"
    
    # Error type should be appropriate
    error_type = result["error"]["type"]
    assert error_type in [
        "InvalidInputError", 
        "ElementInteractionError", 
        "ResourceAccessError"
    ], f"Unexpected error type: {error_type}"
    
    # Error message should be informative
    error_message = result["error"]["message"].lower()
    
    # For empty or whitespace selectors, should be InvalidInputError
    if not source_selector or not source_selector.strip():
        assert error_type == "InvalidInputError", "Empty source selector should cause InvalidInputError"
        assert "source" in error_message and ("empty" in error_message or "cannot be empty" in error_message), \
            "Error message should mention empty source selector"
    
    elif not target_selector or not target_selector.strip():
        assert error_type == "InvalidInputError", "Empty target selector should cause InvalidInputError"
        assert "target" in error_message and ("empty" in error_message or "cannot be empty" in error_message), \
            "Error message should mention empty target selector"
    
    # For invalid syntax selectors, should be InvalidInputError
    elif "}" in source_selector or "}" in target_selector:
        # Note: The function processes selectors in order, so if source is valid but target is invalid,
        # it might return ElementInteractionError for source not found before checking target syntax
        if error_type == "InvalidInputError":
            assert "invalid" in error_message and "selector" in error_message, \
                "Error message should mention invalid selector syntax"
        elif error_type == "ElementInteractionError":
            # This can happen if source selector is valid but element not found,
            # and we never get to validate target selector syntax
            assert ("not found" in error_message or "element not found" in error_message), \
                "ElementInteractionError should mention element not found"
    
    # For nonexistent elements, should be ElementInteractionError
    else:
        assert error_type == "ElementInteractionError", "Nonexistent elements should cause ElementInteractionError"
        assert ("not found" in error_message or "element not found" in error_message), \
            "Error message should mention element not found"
    
    # Should have helpful details for troubleshooting
    if "details" in result["error"]:
        details = result["error"]["details"]
        
        # Should include selector information
        if "selector" in details:
            selector_info = details["selector"]
            assert source_selector in str(selector_info) or target_selector in str(selector_info), \
                "Details should include the problematic selector"
    
    # Should have suggestions for recovery
    if "suggestion" in result["error"]:
        suggestion = result["error"]["suggestion"].lower()
        assert len(suggestion) > 0, "Suggestion should not be empty"
        assert any(word in suggestion for word in [
            "verify", "check", "ensure", "try", "selector", "element", "exists", "visible"
        ]), "Suggestion should provide actionable guidance"
    
    # For ElementInteractionError, should have element state information
    if error_type == "ElementInteractionError" and "details" in result["error"]:
        details = result["error"]["details"]
        if "element_state" in details:
            element_state = details["element_state"]
            assert element_state in [
                "not_found", "hidden", "not_draggable", "position_unavailable", 
                "drag_failed", "unknown_error"
            ], f"Unexpected element state: {element_state}"


# Feature: enhanced-browser-interactions, Property 17: Drag and drop operation accuracy
# Validates: Requirements 9.1, 9.3
@pytest.mark.asyncio
@settings(max_examples=5, deadline=120000)  # Reduced examples for browser automation, longer deadline
@given(
    source_selector=st.sampled_from([
        "#item1", "#item2", "#item3", "#item4",  # Draggable items
        "#sort1", "#sort2", "#sort3", "#sort4"   # Sortable items
    ]),
    target_selector=st.sampled_from([
        "#dropzone1", "#dropzone2",  # Drop zones
        "#sortable"                  # Sortable container
    ])
)
async def test_drag_and_drop_operation_accuracy(source_selector, target_selector):
    """
    Property test: For any valid source and target element selectors,
    performing drag and drop should move the element to the expected position
    and verify the final placement.
    
    This test validates that drag and drop operations work correctly across
    different combinations of draggable elements and drop targets, ensuring
    that elements are successfully moved and their positions are verified.
    """
    # Use the test HTML file with drag and drop elements
    test_file_path = "examples/test_drag_drop.html"
    import os
    current_dir = os.getcwd()
    test_url = f"file://{current_dir}/{test_file_path}"
    
    # Perform drag and drop operation
    result = await drag_and_drop(
        source_selector=source_selector,
        target_selector=target_selector,
        url=test_url
    )
    
    # Should succeed for valid draggable elements and drop targets
    assert result["success"] is True, f"Drag and drop should succeed for {source_selector} -> {target_selector}: {result.get('error', 'No error info')}"
    
    # Verify result structure contains required fields
    assert "source_element" in result, "Result should contain source element information"
    assert "target_element" in result, "Result should contain target element information"
    assert "drag_distance" in result, "Result should contain drag distance"
    assert "operation_duration" in result, "Result should contain operation duration"
    assert "success_indicators" in result, "Result should contain success indicators"
    assert "position_verification" in result, "Result should contain position verification"
    
    # Verify source element information
    source_info = result["source_element"]
    assert "selector" in source_info, "Source element should have selector"
    assert "info" in source_info, "Source element should have info"
    assert "initial_position" in source_info, "Source element should have initial position"
    assert "final_position" in source_info, "Source element should have final position"
    assert "draggable" in source_info, "Source element should have draggable status"
    
    # Verify the source element was found and is draggable
    assert source_info["selector"] == source_selector, f"Source selector should match: expected {source_selector}, got {source_info['selector']}"
    assert source_info["info"] is not None, "Source element info should not be None"
    assert source_info["info"]["visible"] is True, "Source element should be visible"
    
    # Verify target element information
    target_info = result["target_element"]
    assert "selector" in target_info, "Target element should have selector"
    assert "info" in target_info, "Target element should have info"
    assert "center_position" in target_info, "Target element should have center position"
    
    # Verify the target element was found and is visible
    assert target_info["selector"] == target_selector, f"Target selector should match: expected {target_selector}, got {target_info['selector']}"
    assert target_info["info"] is not None, "Target element info should not be None"
    assert target_info["info"]["visible"] is True, "Target element should be visible"
    
    # Verify drag distance is reasonable (should be > 0 for different elements)
    drag_distance = result["drag_distance"]
    assert isinstance(drag_distance, (int, float)), "Drag distance should be numeric"
    assert drag_distance >= 0, "Drag distance should be non-negative"
    
    # For different elements, drag distance should be > 0
    if source_selector != target_selector:
        assert drag_distance > 0, f"Drag distance should be > 0 when moving between different elements: {drag_distance}"
    
    # Verify operation duration is reasonable
    operation_duration = result["operation_duration"]
    assert isinstance(operation_duration, (int, float)), "Operation duration should be numeric"
    assert operation_duration > 0, "Operation duration should be positive"
    assert operation_duration < 30, f"Operation duration should be reasonable (< 30s): {operation_duration}"
    
    # Verify success indicators
    success_indicators = result["success_indicators"]
    assert isinstance(success_indicators, dict), "Success indicators should be a dictionary"
    assert "no_errors_occurred" in success_indicators, "Should have no_errors_occurred indicator"
    assert success_indicators["no_errors_occurred"] is True, "Should indicate no errors occurred"
    
    # At least one success indicator should be True (indicating successful operation)
    indicator_values = list(success_indicators.values())
    assert any(indicator_values), f"At least one success indicator should be True: {success_indicators}"
    
    # Verify position verification data
    position_verification = result["position_verification"]
    assert isinstance(position_verification, dict), "Position verification should be a dictionary"
    assert "initial_distance_to_target" in position_verification, "Should have initial distance to target"
    assert "final_distance_to_target" in position_verification, "Should have final distance to target"
    
    # Verify distances are reasonable
    initial_distance = position_verification["initial_distance_to_target"]
    final_distance = position_verification["final_distance_to_target"]
    
    assert isinstance(initial_distance, (int, float)), "Initial distance should be numeric"
    assert isinstance(final_distance, (int, float)), "Final distance should be numeric"
    assert initial_distance >= 0, "Initial distance should be non-negative"
    assert final_distance >= 0, "Final distance should be non-negative"
    
    # For successful drag and drop, verify that the operation had some measurable effect
    # This could be position change, DOM structure change, or moving closer to target
    moved_closer = position_verification.get("moved_closer_to_target", False)
    position_changed = position_verification.get("position_changed", False)
    dom_changed = success_indicators.get("dom_structure_changed", False)
    
    # At least one indicator should show the drag and drop had an effect
    assert moved_closer or position_changed or dom_changed, \
        f"Drag and drop operation should have some measurable effect: moved_closer={moved_closer}, position_changed={position_changed}, dom_changed={dom_changed}"
    
    # Verify element positions are valid coordinates
    initial_pos = source_info["initial_position"]
    final_pos = source_info["final_position"]
    
    for pos_name, pos in [("initial", initial_pos), ("final", final_pos)]:
        assert isinstance(pos, dict), f"{pos_name} position should be a dictionary"
        assert "x" in pos and "y" in pos, f"{pos_name} position should have x and y coordinates"
        assert "centerX" in pos and "centerY" in pos, f"{pos_name} position should have center coordinates"
        
        # Coordinates should be reasonable (can be negative due to scrolling/viewport positioning)
        assert -5000 <= pos["x"] <= 5000, f"{pos_name} position x should be reasonable: {pos['x']}"
        assert -5000 <= pos["y"] <= 5000, f"{pos_name} position y should be reasonable: {pos['y']}"
        assert -5000 <= pos["centerX"] <= 5000, f"{pos_name} position centerX should be reasonable: {pos['centerX']}"
        assert -5000 <= pos["centerY"] <= 5000, f"{pos_name} position centerY should be reasonable: {pos['centerY']}"


# Cleanup after each test to avoid event loop issues
@pytest.fixture(autouse=True)
async def cleanup_browser():
    """Cleanup browser after each test to avoid event loop conflicts."""
    yield
    # Close browser after each test to ensure clean state
    await close_browser()
