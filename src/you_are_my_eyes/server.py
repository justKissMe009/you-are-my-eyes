"""
MCP Server main entry point for you-are-my-eyes.

This module implements the core MCP server with tool registry and stdio communication.
"""

import asyncio
import logging
from typing import Any, Callable, Dict, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class YouAreMyEyesMCPServer:
    """
    Main MCP server class that manages tool registration and request handling.
    """
    
    def __init__(self):
        """Initialize the MCP server with an empty tool registry."""
        self.server = Server("you-are-my-eyes")
        self.tools: Dict[str, Dict[str, Any]] = {}
        self._handlers_registered = False
        logger.info("Initialized YouAreMyEyesMCPServer")
    
    def register_tool(
        self,
        name: str,
        handler: Callable,
        description: str = "",
        parameters: Optional[Dict[str, Any]] = None
    ):
        """
        Register a tool handler function with the MCP server.
        
        Args:
            name: Tool name (must be unique)
            handler: Async function that handles tool invocations
            description: Human-readable description of the tool
            parameters: JSON schema describing tool parameters
        """
        if name in self.tools:
            logger.warning(f"Tool '{name}' already registered, overwriting")
        
        self.tools[name] = {
            "handler": handler,
            "description": description,
            "parameters": parameters or {}
        }
        logger.info(f"Registered tool: {name}")
    
    def _register_handlers(self):
        """Register MCP protocol handlers (should be called once after all tools are registered)."""
        if self._handlers_registered:
            return
        
        @self.server.list_tools()
        async def list_tools():
            """Return list of available tools."""
            return [
                {
                    "name": tool_name,
                    "description": tool_info["description"],
                    "inputSchema": tool_info["parameters"]
                }
                for tool_name, tool_info in self.tools.items()
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]):
            """Handle tool invocation requests."""
            if name not in self.tools:
                error_msg = f"Unknown tool: {name}"
                logger.error(error_msg)
                return {
                    "success": False,
                    "error": {
                        "type": "InvalidInputError",
                        "message": error_msg,
                        "details": {
                            "parameter": "name",
                            "value": name,
                            "suggestion": f"Available tools: {list(self.tools.keys())}"
                        }
                    }
                }
            
            try:
                logger.info(f"Calling tool: {name} with arguments: {arguments}")
                handler = self.tools[name]["handler"]
                result = await handler(**arguments)
                return result
            except Exception as e:
                error_msg = f"Error executing tool '{name}': {str(e)}"
                logger.error(error_msg, exc_info=True)
                return {
                    "success": False,
                    "error": {
                        "type": "ProcessingError",
                        "message": error_msg,
                        "details": {
                            "tool": name,
                            "exception": type(e).__name__,
                            "suggestion": "Check tool arguments and try again"
                        }
                    }
                }
        
        self._handlers_registered = True
        logger.info("MCP protocol handlers registered")
    
    async def run(self):
        """
        Start the MCP server and listen for requests via stdio.
        
        This method blocks until the server is shut down.
        """
        # Register MCP protocol handlers before starting
        self._register_handlers()
        
        logger.info("Starting MCP server with stdio transport")
        try:
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
        except Exception as e:
            logger.error(f"Server error: {e}", exc_info=True)
            raise


async def async_main():
    """Async entry point for the MCP server."""
    from . import browser_tools, document_tools, log_tools, system_tools
    
    server = YouAreMyEyesMCPServer()
    
    # Create async wrappers for synchronous functions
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
    
    # Register browser tools
    server.register_tool(
        "capture_browser_screenshot",
        browser_tools.capture_browser_screenshot,
        "Capture screenshot of browser content with optional URL navigation",
        {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Optional URL to navigate to before capture"
                }
            }
        }
    )
    
    server.register_tool(
        "get_page_dom",
        browser_tools.get_page_dom,
        "Extract simplified DOM structure from current page",
        {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Optional URL to navigate to before extraction"
                },
                "selector": {
                    "type": "string",
                    "description": "Optional CSS selector to limit extraction to specific elements"
                }
            }
        }
    )
    
    server.register_tool(
        "get_accessibility_tree",
        browser_tools.get_accessibility_tree,
        "Extract accessibility tree showing semantic UI structure",
        {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Optional URL to navigate to before extraction"
                }
            }
        }
    )
    
    server.register_tool(
        "query_elements",
        browser_tools.query_elements,
        "Query elements by CSS selector and extract their information",
        {
            "type": "object",
            "properties": {
                "selector": {
                    "type": "string",
                    "description": "CSS selector to query elements"
                },
                "url": {
                    "type": "string",
                    "description": "Optional URL to navigate to before querying"
                }
            },
            "required": ["selector"]
        }
    )
    
    server.register_tool(
        "enable_network_monitoring",
        browser_tools.enable_network_monitoring,
        "Enable network request monitoring for the browser",
        {
            "type": "object",
            "properties": {}
        }
    )
    
    server.register_tool(
        "disable_network_monitoring",
        browser_tools.disable_network_monitoring,
        "Disable network request monitoring for the browser",
        {
            "type": "object",
            "properties": {}
        }
    )
    
    server.register_tool(
        "get_network_requests",
        browser_tools.get_network_requests,
        "Retrieve captured network requests with optional URL pattern filtering",
        {
            "type": "object",
            "properties": {
                "url_pattern": {
                    "type": "string",
                    "description": "Optional regex pattern to filter requests by URL"
                },
                "clear_after": {
                    "type": "boolean",
                    "description": "If true, clear captured requests after retrieval",
                    "default": False
                }
            }
        }
    )
    
    server.register_tool(
        "clear_network_requests",
        browser_tools.clear_network_requests,
        "Clear all captured network requests",
        {
            "type": "object",
            "properties": {}
        }
    )
    
    # Register document tools
    server.register_tool(
        "read_pdf",
        read_pdf_async,
        "Extract text content from PDF file with optional page range filtering",
        {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the PDF file"
                },
                "start_page": {
                    "type": "integer",
                    "description": "Starting page number (1-indexed, default: 1)",
                    "default": 1
                },
                "end_page": {
                    "type": "integer",
                    "description": "Ending page number (inclusive, default: None = all pages)"
                }
            },
            "required": ["file_path"]
        }
    )
    
    server.register_tool(
        "get_pdf_info",
        get_pdf_info_async,
        "Extract metadata and information from PDF file without reading content",
        {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the PDF file"
                }
            },
            "required": ["file_path"]
        }
    )
    
    # Register log tools
    server.register_tool(
        "read_local_log",
        read_local_log_async,
        "Read local log file with optional filtering",
        {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the log file"
                },
                "lines": {
                    "type": "integer",
                    "description": "Number of recent lines to read (None = all lines)"
                },
                "pattern": {
                    "type": "string",
                    "description": "Regex pattern to filter log entries (None = no filtering)"
                }
            },
            "required": ["file_path"]
        }
    )
    
    server.register_tool(
        "tail_local_log",
        tail_local_log_async,
        "Tail local log file to get only new content since last read",
        {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the log file"
                },
                "reset": {
                    "type": "boolean",
                    "description": "If true, reset the position tracker and return all content",
                    "default": False
                }
            },
            "required": ["file_path"]
        }
    )
    
    server.register_tool(
        "filter_logs_by_time",
        filter_logs_by_time_async,
        "Filter log entries by time range",
        {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the log file"
                },
                "start_time": {
                    "type": "string",
                    "description": "Start time (ISO 8601 or custom format)"
                },
                "end_time": {
                    "type": "string",
                    "description": "End time (ISO 8601 or custom format)"
                },
                "time_format": {
                    "type": "string",
                    "description": "Optional custom time format (strptime format)"
                }
            },
            "required": ["file_path"]
        }
    )
    
    server.register_tool(
        "read_remote_log",
        read_remote_log_async,
        "Read log file from remote server via SSH",
        {
            "type": "object",
            "properties": {
                "host": {
                    "type": "string",
                    "description": "Remote server hostname/IP"
                },
                "username": {
                    "type": "string",
                    "description": "SSH username"
                },
                "log_path": {
                    "type": "string",
                    "description": "Path to log file on remote server"
                },
                "password": {
                    "type": "string",
                    "description": "SSH password (optional, use key_file instead if possible)"
                },
                "key_file": {
                    "type": "string",
                    "description": "Path to SSH private key file (optional)"
                },
                "port": {
                    "type": "integer",
                    "description": "SSH port (default 22)",
                    "default": 22
                },
                "lines": {
                    "type": "integer",
                    "description": "Number of recent lines to read (None = all lines)"
                },
                "pattern": {
                    "type": "string",
                    "description": "Regex pattern to filter log entries (None = no filtering)"
                },
                "timeout": {
                    "type": "integer",
                    "description": "Connection timeout in seconds",
                    "default": 10
                },
                "max_retries": {
                    "type": "integer",
                    "description": "Maximum number of retry attempts for transient failures",
                    "default": 3
                }
            },
            "required": ["host", "username", "log_path"]
        }
    )
    
    # Register system tools
    server.register_tool(
        "get_clipboard",
        get_clipboard_async,
        "Get current clipboard content",
        {
            "type": "object",
            "properties": {}
        }
    )
    
    logger.info(f"Registered {len(server.tools)} tools")
    logger.info("MCP server initialized, starting...")
    await server.run()


def main():
    """Main entry point for the MCP server."""
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
