"""
Tests for system tools module.
"""

import pytest
import pyperclip

from src.you_are_my_eyes.system_tools import get_clipboard


def test_system_tools_import():
    """Test that system tools can be imported successfully."""
    assert get_clipboard is not None


def test_get_clipboard_with_content():
    """Test getting clipboard content when clipboard has text."""
    # Set clipboard content
    test_content = "Hello, World!"
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert "content" in result
    assert result["content"] == test_content
    assert result["content_type"] == "text"
    assert "timestamp" in result
    assert result["is_empty"] is False


def test_get_clipboard_empty():
    """Test getting clipboard content when clipboard is empty."""
    # Clear clipboard
    pyperclip.copy("")
    
    # Get clipboard
    result = get_clipboard()
    
    assert "content" in result
    assert result["content"] == ""
    assert result["content_type"] == "text"
    assert "timestamp" in result
    assert result["is_empty"] is True


def test_get_clipboard_preserves_whitespace():
    """Test that clipboard preserves whitespace and formatting."""
    # Set clipboard with whitespace
    test_content = "  Line 1\n\tLine 2\n    Line 3  "
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert result["content"] == test_content
    assert result["is_empty"] is False


def test_get_clipboard_preserves_code_formatting():
    """Test that clipboard preserves code formatting and indentation."""
    # Set clipboard with code
    test_content = """def hello():
    print("Hello")
    if True:
        return 42"""
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert result["content"] == test_content
    assert result["is_empty"] is False


def test_get_clipboard_multiline():
    """Test getting multiline clipboard content."""
    # Set multiline content
    test_content = "Line 1\nLine 2\nLine 3"
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert result["content"] == test_content
    assert result["content"].count("\n") == 2
    assert result["is_empty"] is False


def test_get_clipboard_special_characters():
    """Test clipboard with special characters."""
    # Set clipboard with special characters
    test_content = "Special: !@#$%^&*()_+-=[]{}|;':\",./<>?"
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert result["content"] == test_content
    assert result["is_empty"] is False


def test_get_clipboard_unicode():
    """Test clipboard with unicode characters."""
    # Set clipboard with unicode
    test_content = "Unicode: 你好 🌍 café"
    pyperclip.copy(test_content)
    
    # Get clipboard
    result = get_clipboard()
    
    assert result["content"] == test_content
    assert result["is_empty"] is False
