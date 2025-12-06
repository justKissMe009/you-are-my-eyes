# Remote Log Access Implementation

## Overview

The remote log access feature enables the MCP server to retrieve log files from remote servers via SSH. This is particularly useful for accessing logs from cloud-deployed applications without needing to manually download or copy them.

## Features

### SSH Connection Management

- **Connection Pooling**: SSH connections are reused for multiple requests to the same server, reducing connection overhead
- **Automatic Cleanup**: Stale connections (older than 5 minutes) are automatically closed
- **Dual Authentication**: Supports both password-based and key-based authentication
- **Connection Health Checks**: Verifies connection status before reuse

### Remote Log Reading

The `read_remote_log()` function provides:

- **Flexible Authentication**: Password or SSH key file
- **Line Limiting**: Read only the last N lines (uses `tail` command)
- **Pattern Filtering**: Filter logs using regex patterns (uses `grep` command)
- **Retry Logic**: Automatic retry with exponential backoff for transient failures
- **Timeout Protection**: Configurable timeouts for connection and command execution
- **Cloud Provider Support**: Helper functions for common log locations on Azure and AWS

## Usage Examples

### Basic Remote Log Reading

```python
from src.you_are_my_eyes.log_tools import read_remote_log

# Read entire log file with password authentication
result = read_remote_log(
    host="example.com",
    username="admin",
    log_path="/var/log/application.log",
    password="secure_password"
)

if result["success"]:
    print(f"Retrieved {result['lines_returned']} lines")
    print(result["content"])
```

### Using SSH Key Authentication

```python
# Read log file with SSH key
result = read_remote_log(
    host="192.168.1.100",
    username="deploy",
    log_path="/var/log/app.log",
    key_file="/home/user/.ssh/id_rsa"
)
```

### Reading Last N Lines

```python
# Read only the last 100 lines
result = read_remote_log(
    host="example.com",
    username="admin",
    log_path="/var/log/application.log",
    password="secure_password",
    lines=100
)
```

### Filtering with Regex Pattern

```python
# Read only ERROR lines
result = read_remote_log(
    host="example.com",
    username="admin",
    log_path="/var/log/application.log",
    password="secure_password",
    pattern=r"ERROR"
)
```

### Combined Filtering

```python
# Read last 500 lines and filter for ERROR
result = read_remote_log(
    host="example.com",
    username="admin",
    log_path="/var/log/application.log",
    password="secure_password",
    lines=500,
    pattern=r"ERROR|CRITICAL"
)
```

### Using Common Cloud Log Locations

```python
from src.you_are_my_eyes.log_tools import get_common_log_path, read_remote_log

# Get Azure App Service log path
log_path = get_common_log_path("azure", "app_service")
# Returns: "/home/LogFiles/Application"

result = read_remote_log(
    host="myapp.azurewebsites.net",
    username="admin",
    log_path=log_path,
    password="password"
)

# Get AWS Nginx log path
log_path = get_common_log_path("aws", "nginx")
# Returns: "/var/log/nginx"
```

## Connection Management

### Manual Connection Closing

```python
from src.you_are_my_eyes.log_tools import close_ssh_connection

# Close a specific connection
close_ssh_connection(host="example.com", username="admin", port=22)
```

### Closing All Connections

```python
from src.you_are_my_eyes.log_tools import close_all_ssh_connections

# Close all SSH connections (useful during shutdown)
close_all_ssh_connections()
```

## Common Log Locations

The implementation includes predefined paths for common log locations:

### Azure

- `app_service`: `/home/LogFiles/Application`
- `docker`: `/home/LogFiles/docker`
- `http`: `/home/LogFiles/http`

### AWS

- `apache`: `/var/log/httpd`
- `nginx`: `/var/log/nginx`
- `syslog`: `/var/log/syslog`
- `application`: `/var/log/application`

### Generic Linux

- `syslog`: `/var/log/syslog`
- `messages`: `/var/log/messages`
- `auth`: `/var/log/auth.log`

## Error Handling

The implementation provides comprehensive error handling:

### Invalid Input Errors

- Empty host, username, or log path
- Missing authentication credentials
- Invalid SSH key file path
- Invalid regex patterns
- Invalid line count

### Resource Access Errors

- SSH authentication failures
- Connection timeouts
- Network connectivity issues
- SSH server unavailable

### Processing Errors

- Remote command execution failures
- File not found on remote server
- Permission denied on remote server

All errors return a consistent error response format:

```python
{
    "success": False,
    "error": {
        "type": "ResourceAccessError",
        "message": "SSH authentication failed",
        "details": {
            "resource": "admin@example.com:22",
            "reason": "Invalid credentials",
            "suggestion": "Verify username, password, or SSH key are correct"
        }
    }
}
```

## Performance Considerations

### Connection Pooling

- Connections are reused for 5 minutes before being closed
- Reduces overhead for multiple requests to the same server
- Automatic cleanup of stale connections

### Retry Logic

- Maximum 3 retry attempts for transient failures
- Exponential backoff: 1s, 2s, 4s
- No retry for authentication or validation errors

### Timeouts

- Connection timeout: 10 seconds (configurable)
- Command execution timeout: 30 seconds
- Prevents hanging on unresponsive servers

## Security Best Practices

1. **Prefer SSH Keys**: Use key-based authentication instead of passwords when possible
2. **Secure Credentials**: Never log passwords or private keys
3. **Host Key Policy**: Uses `AutoAddPolicy` for convenience (consider `RejectPolicy` for production)
4. **Command Sanitization**: Pattern escaping prevents shell injection
5. **Connection Limits**: Automatic cleanup prevents resource exhaustion

## Testing

The implementation includes comprehensive unit tests:

- SSH connection management tests
- Input validation tests
- Error handling tests
- Common log location tests

Run tests with:

```bash
pytest tests/test_log_tools.py::TestSSHConnectionManagement -v
pytest tests/test_log_tools.py::TestReadRemoteLog -v
pytest tests/test_log_tools.py::TestCommonLogLocations -v
```

## Requirements

The remote log access feature requires:

- Python 3.10+
- `paramiko` library (for SSH connections)

Install with:

```bash
pip install paramiko>=3.4.0
```

## Limitations

1. **SSH Only**: Currently only supports SSH protocol (no SFTP, SCP, or other protocols)
2. **Text Logs Only**: Designed for text-based log files
3. **Unix Commands**: Uses `tail` and `grep` commands (requires Unix-like remote systems)
4. **No Streaming**: Reads entire result into memory (not suitable for very large log files)

## Future Enhancements

Potential improvements for future versions:

- Support for Windows remote servers (PowerShell commands)
- Streaming support for very large log files
- Support for compressed log files (`.gz`, `.zip`)
- Integration with cloud provider APIs (Azure Monitor, CloudWatch)
- Support for log aggregation services (Splunk, ELK)
