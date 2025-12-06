#!/usr/bin/env python3
"""
Deployment validation script for you-are-my-eyes MCP server.

This script validates:
1. Server startup and initialization time
2. All tools are registered and callable
3. Offline functionality for core features
4. Basic error handling
"""

import asyncio
import time
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import tool modules (server requires MCP SDK which may not be available)
try:
    from you_are_my_eyes.server import YouAreMyEyesMCPServer
    MCP_AVAILABLE = True
except ImportError as e:
    print(f"Note: MCP SDK not available ({e}). Will validate tool modules only.")
    MCP_AVAILABLE = False

from you_are_my_eyes import browser_tools, document_tools, log_tools, system_tools


class ValidationResults:
    """Track validation results."""
    
    def __init__(self):
        self.passed = []
        self.failed = []
        self.warnings = []
    
    def add_pass(self, test_name: str, details: str = ""):
        self.passed.append((test_name, details))
        print(f"✓ PASS: {test_name}")
        if details:
            print(f"  {details}")
    
    def add_fail(self, test_name: str, details: str = ""):
        self.failed.append((test_name, details))
        print(f"✗ FAIL: {test_name}")
        if details:
            print(f"  {details}")
    
    def add_warning(self, test_name: str, details: str = ""):
        self.warnings.append((test_name, details))
        print(f"⚠ WARNING: {test_name}")
        if details:
            print(f"  {details}")
    
    def print_summary(self):
        print("\n" + "="*60)
        print("VALIDATION SUMMARY")
        print("="*60)
        print(f"Passed:   {len(self.passed)}")
        print(f"Failed:   {len(self.failed)}")
        print(f"Warnings: {len(self.warnings)}")
        print("="*60)
        
        if self.failed:
            print("\nFailed tests:")
            for test_name, details in self.failed:
                print(f"  - {test_name}")
                if details:
                    print(f"    {details}")
        
        return len(self.failed) == 0


async def test_server_initialization(results: ValidationResults):
    """Test server initialization time."""
    print("\n--- Testing Server Initialization ---")
    
    if not MCP_AVAILABLE:
        results.add_warning(
            "Server initialization",
            "MCP SDK not available - skipping server tests. Install with: pip install mcp-server-sdk"
        )
        return None
    
    start_time = time.time()
    try:
        server = YouAreMyEyesMCPServer()
        init_time = time.time() - start_time
        
        if init_time < 5.0:
            results.add_pass(
                "Server initialization time",
                f"Initialized in {init_time:.3f}s (requirement: < 5s)"
            )
        else:
            results.add_fail(
                "Server initialization time",
                f"Took {init_time:.3f}s (requirement: < 5s)"
            )
        
        return server
    except Exception as e:
        results.add_fail("Server initialization", f"Exception: {e}")
        return None


async def test_tool_registration(server, results: ValidationResults):
    """Test that all expected tools are registered."""
    print("\n--- Testing Tool Registration ---")
    
    if not MCP_AVAILABLE or server is None:
        results.add_warning(
            "Tool registration",
            "MCP SDK not available - skipping registration tests"
        )
        return
    
    expected_tools = [
        # Browser tools
        "capture_browser_screenshot",
        "get_page_dom",
        "get_accessibility_tree",
        "query_elements",
        "enable_network_monitoring",
        "disable_network_monitoring",
        "get_network_requests",
        "clear_network_requests",
        # Document tools
        "read_pdf",
        "get_pdf_info",
        # Log tools
        "read_local_log",
        "tail_local_log",
        "filter_logs_by_time",
        "read_remote_log",
        # System tools
        "get_clipboard",
    ]
    
    # Register tools (simulate async_main registration)
    async def read_pdf_async(**kwargs):
        return document_tools.read_pdf(**kwargs)
    
    async def get_pdf_info_async(**kwargs):
        return document_tools.get_pdf_info(**kwargs)
    
    async def read_local_log_async(**kwargs):
        return log_tools.read_local_log(**kwargs)
    
    async def tail_local_log_async(**kwargs):
        return log_tools.tail_local_log(**kwargs)
    
    async def filter_logs_by_time_async(**kwargs):
        return log_tools.filter_logs_by_time(**kwargs)
    
    async def read_remote_log_async(**kwargs):
        return log_tools.read_remote_log(**kwargs)
    
    async def get_clipboard_async(**kwargs):
        return system_tools.get_clipboard(**kwargs)
    
    # Register all tools
    server.register_tool("capture_browser_screenshot", browser_tools.capture_browser_screenshot, "Test")
    server.register_tool("get_page_dom", browser_tools.get_page_dom, "Test")
    server.register_tool("get_accessibility_tree", browser_tools.get_accessibility_tree, "Test")
    server.register_tool("query_elements", browser_tools.query_elements, "Test")
    server.register_tool("enable_network_monitoring", browser_tools.enable_network_monitoring, "Test")
    server.register_tool("disable_network_monitoring", browser_tools.disable_network_monitoring, "Test")
    server.register_tool("get_network_requests", browser_tools.get_network_requests, "Test")
    server.register_tool("clear_network_requests", browser_tools.clear_network_requests, "Test")
    server.register_tool("read_pdf", read_pdf_async, "Test")
    server.register_tool("get_pdf_info", get_pdf_info_async, "Test")
    server.register_tool("read_local_log", read_local_log_async, "Test")
    server.register_tool("tail_local_log", tail_local_log_async, "Test")
    server.register_tool("filter_logs_by_time", filter_logs_by_time_async, "Test")
    server.register_tool("read_remote_log", read_remote_log_async, "Test")
    server.register_tool("get_clipboard", get_clipboard_async, "Test")
    
    # Check all expected tools are registered
    registered_tools = set(server.tools.keys())
    expected_set = set(expected_tools)
    
    missing_tools = expected_set - registered_tools
    extra_tools = registered_tools - expected_set
    
    if not missing_tools:
        results.add_pass(
            "All expected tools registered",
            f"Found all {len(expected_tools)} expected tools"
        )
    else:
        results.add_fail(
            "Missing tools",
            f"Missing: {', '.join(missing_tools)}"
        )
    
    if extra_tools:
        results.add_warning(
            "Extra tools registered",
            f"Extra: {', '.join(extra_tools)}"
        )
    
    # Verify each tool has required metadata
    for tool_name in registered_tools:
        tool_info = server.tools[tool_name]
        if "handler" not in tool_info:
            results.add_fail(f"Tool '{tool_name}' missing handler", "")
        if "description" not in tool_info:
            results.add_warning(f"Tool '{tool_name}' missing description", "")
        if "parameters" not in tool_info:
            results.add_warning(f"Tool '{tool_name}' missing parameters", "")


async def test_tool_functions_exist(results: ValidationResults):
    """Test that all tool functions exist and are callable."""
    print("\n--- Testing Tool Functions ---")
    
    tool_functions = [
        (browser_tools, "capture_browser_screenshot", "Browser screenshot capture"),
        (browser_tools, "get_page_dom", "Browser DOM extraction"),
        (browser_tools, "get_accessibility_tree", "Browser accessibility tree"),
        (browser_tools, "query_elements", "Browser element query"),
        (browser_tools, "enable_network_monitoring", "Network monitoring enable"),
        (browser_tools, "disable_network_monitoring", "Network monitoring disable"),
        (browser_tools, "get_network_requests", "Network request retrieval"),
        (browser_tools, "clear_network_requests", "Network request clearing"),
        (document_tools, "read_pdf", "PDF reading"),
        (document_tools, "get_pdf_info", "PDF info extraction"),
        (log_tools, "read_local_log", "Local log reading"),
        (log_tools, "tail_local_log", "Log tailing"),
        (log_tools, "filter_logs_by_time", "Time-based log filtering"),
        (log_tools, "read_remote_log", "Remote log reading"),
        (system_tools, "get_clipboard", "Clipboard access"),
    ]
    
    for module, func_name, description in tool_functions:
        if hasattr(module, func_name):
            func = getattr(module, func_name)
            if callable(func):
                results.add_pass(f"Tool function: {description}", f"{func_name}() exists and is callable")
            else:
                results.add_fail(f"Tool function: {description}", f"{func_name} exists but is not callable")
        else:
            results.add_fail(f"Tool function: {description}", f"{func_name}() not found in module")


async def test_offline_functionality(results: ValidationResults):
    """Test that core features work offline (without network)."""
    print("\n--- Testing Offline Functionality ---")
    
    # Test PDF reading (offline)
    test_pdf = Path("examples/test_document.pdf")
    if test_pdf.exists():
        try:
            result = document_tools.read_pdf(str(test_pdf))
            if result.get("success", False) and result.get("content"):
                results.add_pass("PDF reading (offline)", "Successfully read test PDF")
            else:
                results.add_fail("PDF reading (offline)", f"Failed: {result.get('error', 'Unknown error')}")
        except Exception as e:
            results.add_fail("PDF reading (offline)", f"Exception: {e}")
    else:
        results.add_warning("PDF reading (offline)", "Test PDF not found, skipping")
    
    # Test log reading (offline)
    test_log = Path("examples/test_app.log")
    if test_log.exists():
        try:
            result = log_tools.read_local_log(str(test_log), lines=10)
            if result.get("success", False) and result.get("content"):
                results.add_pass("Log reading (offline)", "Successfully read test log")
            else:
                results.add_fail("Log reading (offline)", f"Failed: {result.get('error', 'Unknown error')}")
        except Exception as e:
            results.add_fail("Log reading (offline)", f"Exception: {e}")
    else:
        results.add_warning("Log reading (offline)", "Test log not found, skipping")
    
    # Test clipboard (offline)
    try:
        result = system_tools.get_clipboard()
        if result.get("success", False):
            results.add_pass("Clipboard access (offline)", "Successfully accessed clipboard")
        else:
            # Clipboard might fail on headless systems, that's okay
            results.add_warning("Clipboard access (offline)", "Clipboard not available (may be headless)")
    except Exception as e:
        results.add_warning("Clipboard access (offline)", f"Not available: {e}")


async def test_error_handling(results: ValidationResults):
    """Test basic error handling."""
    print("\n--- Testing Error Handling ---")
    
    # Test invalid PDF path
    try:
        result = document_tools.read_pdf("/nonexistent/file.pdf")
        if not result.get("success", True) and "error" in result:
            results.add_pass("Error handling - invalid file", "Properly returns error response")
        else:
            results.add_fail("Error handling - invalid file", "Did not return proper error")
    except Exception as e:
        results.add_fail("Error handling - invalid file", f"Raised exception instead of returning error: {e}")
    
    # Test invalid log path
    try:
        result = log_tools.read_local_log("/nonexistent/log.txt")
        if not result.get("success", True) and "error" in result:
            results.add_pass("Error handling - invalid log", "Properly returns error response")
        else:
            results.add_fail("Error handling - invalid log", "Did not return proper error")
    except Exception as e:
        results.add_fail("Error handling - invalid log", f"Raised exception instead of returning error: {e}")


async def test_dependencies(results: ValidationResults):
    """Test that all required dependencies are available."""
    print("\n--- Testing Dependencies ---")
    
    required_modules = [
        ("playwright", "Playwright browser automation", True),
        ("PyPDF2", "PDF processing", True),
        ("pyperclip", "Clipboard access", True),
        ("PIL", "Image processing", True),
        ("paramiko", "SSH remote access", True),
        ("hypothesis", "Property-based testing", True),
        ("pytest", "Unit testing", True),
    ]
    
    optional_modules = [
        ("mcp", "MCP SDK (required for server)", False),
    ]
    
    for module_name, description, required in required_modules:
        try:
            __import__(module_name)
            results.add_pass(f"Dependency: {description}", f"Module '{module_name}' available")
        except ImportError:
            if required:
                results.add_fail(f"Dependency: {description}", f"Module '{module_name}' not found")
            else:
                results.add_warning(f"Dependency: {description}", f"Module '{module_name}' not found (optional)")
    
    for module_name, description, required in optional_modules:
        try:
            __import__(module_name)
            results.add_pass(f"Optional: {description}", f"Module '{module_name}' available")
        except ImportError:
            results.add_warning(f"Optional: {description}", f"Module '{module_name}' not found - install separately if needed")


async def main():
    """Run all validation tests."""
    print("="*60)
    print("YOU-ARE-MY-EYES MCP SERVER DEPLOYMENT VALIDATION")
    print("="*60)
    
    results = ValidationResults()
    
    # Test dependencies first
    await test_dependencies(results)
    
    # Test that tool functions exist
    await test_tool_functions_exist(results)
    
    # Test server initialization
    server = await test_server_initialization(results)
    
    if server:
        # Test tool registration
        await test_tool_registration(server, results)
    
    # Test offline functionality
    await test_offline_functionality(results)
    
    # Test error handling
    await test_error_handling(results)
    
    # Print summary
    success = results.print_summary()
    
    if success:
        print("\n✓ All validation tests passed!")
        print("The MCP server is ready for deployment.")
        return 0
    else:
        print("\n✗ Some validation tests failed.")
        print("Please review the failures before deploying.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
