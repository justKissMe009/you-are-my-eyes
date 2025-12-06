"""
Log processing tools for you-are-my-eyes MCP server.

This module provides log file reading capabilities, including filtering,
tailing, and time-based extraction, as well as remote log access via SSH.
"""

import logging
import os
import re
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
from collections import deque
import paramiko
from paramiko import SSHClient, AutoAddPolicy
import time

from .errors import InvalidInputError, ResourceAccessError, ProcessingError


logger = logging.getLogger(__name__)


# Connection pool for SSH connections
_ssh_connections: Dict[str, Tuple[SSHClient, float]] = {}
_CONNECTION_TIMEOUT = 300  # 5 minutes
_SSH_COMMAND_TIMEOUT = 30  # 30 seconds for SSH commands


def _get_connection_key(host: str, username: str, port: int = 22) -> str:
    """
    Generate a unique key for connection pooling.
    
    Args:
        host: Remote server hostname/IP
        username: SSH username
        port: SSH port (default 22)
        
    Returns:
        Connection key string
    """
    return f"{username}@{host}:{port}"


def _cleanup_stale_connections():
    """
    Remove stale SSH connections from the pool.
    
    Connections older than _CONNECTION_TIMEOUT are closed and removed.
    """
    current_time = time.time()
    stale_keys = []
    
    for key, (client, timestamp) in _ssh_connections.items():
        if current_time - timestamp > _CONNECTION_TIMEOUT:
            stale_keys.append(key)
            try:
                client.close()
                logger.info(f"Closed stale SSH connection: {key}")
            except Exception as e:
                logger.warning(f"Error closing stale connection {key}: {e}")
    
    for key in stale_keys:
        del _ssh_connections[key]


def _get_ssh_connection(
    host: str,
    username: str,
    password: Optional[str] = None,
    key_file: Optional[str] = None,
    port: int = 22,
    timeout: int = 10
) -> SSHClient:
    """
    Get or create an SSH connection from the connection pool.
    
    This function implements connection pooling to reuse SSH connections
    for multiple log requests to the same server.
    
    Args:
        host: Remote server hostname/IP
        username: SSH username
        password: SSH password (optional)
        key_file: Path to SSH private key file (optional)
        port: SSH port (default 22)
        timeout: Connection timeout in seconds
        
    Returns:
        Connected SSHClient instance
        
    Raises:
        InvalidInputError: If connection parameters are invalid
        ResourceAccessError: If connection fails
    """
    # Validate inputs
    if not host or not host.strip():
        raise InvalidInputError(
            "Host cannot be empty",
            parameter="host",
            value=host,
            suggestion="Provide a valid hostname or IP address"
        )
    
    if not username or not username.strip():
        raise InvalidInputError(
            "Username cannot be empty",
            parameter="username",
            value=username,
            suggestion="Provide a valid SSH username"
        )
    
    if not password and not key_file:
        raise InvalidInputError(
            "Either password or key_file must be provided",
            parameter="password/key_file",
            value=None,
            suggestion="Provide either a password or path to SSH private key"
        )
    
    if key_file and not os.path.exists(key_file):
        raise InvalidInputError(
            "SSH key file not found",
            parameter="key_file",
            value=key_file,
            suggestion="Verify the key file path is correct"
        )
    
    # Clean up stale connections
    _cleanup_stale_connections()
    
    # Check if we have an existing connection
    conn_key = _get_connection_key(host, username, port)
    
    if conn_key in _ssh_connections:
        client, timestamp = _ssh_connections[conn_key]
        
        # Test if connection is still alive
        try:
            transport = client.get_transport()
            if transport and transport.is_active():
                logger.info(f"Reusing existing SSH connection: {conn_key}")
                # Update timestamp
                _ssh_connections[conn_key] = (client, time.time())
                return client
            else:
                # Connection is dead, remove it
                logger.warning(f"Existing connection is dead: {conn_key}")
                del _ssh_connections[conn_key]
                try:
                    client.close()
                except:
                    pass
        except Exception as e:
            logger.warning(f"Error checking connection status: {e}")
            del _ssh_connections[conn_key]
            try:
                client.close()
            except:
                pass
    
    # Create new connection
    logger.info(f"Creating new SSH connection: {conn_key}")
    
    client = SSHClient()
    client.set_missing_host_key_policy(AutoAddPolicy())
    
    try:
        # Prepare connection parameters
        connect_kwargs = {
            "hostname": host,
            "port": port,
            "username": username,
            "timeout": timeout,
            "banner_timeout": timeout,
            "auth_timeout": timeout,
        }
        
        # Add authentication method
        if key_file:
            connect_kwargs["key_filename"] = key_file
            logger.info(f"Using key-based authentication: {key_file}")
        else:
            connect_kwargs["password"] = password
            logger.info("Using password-based authentication")
        
        # Attempt connection
        client.connect(**connect_kwargs)
        
        logger.info(f"Successfully connected to {conn_key}")
        
        # Store in connection pool
        _ssh_connections[conn_key] = (client, time.time())
        
        return client
        
    except paramiko.AuthenticationException as e:
        logger.error(f"SSH authentication failed for {conn_key}: {e}")
        try:
            client.close()
        except:
            pass
        raise ResourceAccessError(
            "SSH authentication failed",
            resource=f"{username}@{host}:{port}",
            reason="Invalid credentials",
            suggestion="Verify username, password, or SSH key are correct"
        )
    
    except paramiko.SSHException as e:
        logger.error(f"SSH connection error for {conn_key}: {e}")
        try:
            client.close()
        except:
            pass
        raise ResourceAccessError(
            "SSH connection failed",
            resource=f"{username}@{host}:{port}",
            reason=str(e),
            suggestion="Check network connectivity and SSH server status"
        )
    
    except Exception as e:
        logger.error(f"Unexpected SSH connection error for {conn_key}: {e}")
        try:
            client.close()
        except:
            pass
        raise ResourceAccessError(
            "Failed to establish SSH connection",
            resource=f"{username}@{host}:{port}",
            reason=str(e),
            suggestion="Verify host is reachable and SSH service is running"
        )


def close_ssh_connection(host: str, username: str, port: int = 22):
    """
    Manually close an SSH connection from the pool.
    
    Args:
        host: Remote server hostname/IP
        username: SSH username
        port: SSH port (default 22)
    """
    conn_key = _get_connection_key(host, username, port)
    
    if conn_key in _ssh_connections:
        client, _ = _ssh_connections[conn_key]
        try:
            client.close()
            logger.info(f"Closed SSH connection: {conn_key}")
        except Exception as e:
            logger.warning(f"Error closing connection {conn_key}: {e}")
        finally:
            del _ssh_connections[conn_key]


def close_all_ssh_connections():
    """
    Close all SSH connections in the pool.
    
    This should be called during server shutdown.
    """
    for conn_key, (client, _) in list(_ssh_connections.items()):
        try:
            client.close()
            logger.info(f"Closed SSH connection: {conn_key}")
        except Exception as e:
            logger.warning(f"Error closing connection {conn_key}: {e}")
    
    _ssh_connections.clear()
    logger.info("All SSH connections closed")


def read_local_log(
    file_path: str,
    lines: Optional[int] = None,
    pattern: Optional[str] = None
) -> Dict[str, Any]:
    """
    Read local log file with optional filtering.
    
    Args:
        file_path: Path to the log file
        lines: Number of recent lines to read (None = all lines)
        pattern: Regex pattern to filter log entries (None = no filtering)
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - content: Log file content
            - lines_returned: Number of lines returned
            - file_path: Path to the log file
            - filtered: Whether pattern filtering was applied
            
    Raises:
        InvalidInputError: If file path or parameters are invalid
        ResourceAccessError: If file cannot be accessed
        ProcessingError: If log reading fails
    """
    try:
        # Validate file path
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise ResourceAccessError(
                "Log file not found",
                resource=file_path,
                reason="File does not exist",
                suggestion="Verify the file path is correct"
            )
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            raise ResourceAccessError(
                "Log file is not readable",
                resource=file_path,
                reason="Permission denied",
                suggestion="Check file permissions"
            )
        
        # Validate lines parameter
        if lines is not None and lines < 1:
            raise InvalidInputError(
                "Lines parameter must be >= 1",
                parameter="lines",
                value=lines,
                suggestion="Specify a positive number of lines"
            )
        
        # Validate pattern parameter
        compiled_pattern = None
        if pattern is not None:
            try:
                compiled_pattern = re.compile(pattern)
            except re.error as e:
                raise InvalidInputError(
                    "Invalid regex pattern",
                    parameter="pattern",
                    value=pattern,
                    suggestion=f"Fix regex syntax error: {str(e)}"
                )
        
        logger.info(f"Reading log file: {file_path}")
        
        # Read the log file
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                log_lines = f.readlines()
        except Exception as e:
            raise ProcessingError(
                "Failed to read log file",
                operation="file_reading",
                cause=str(e),
                suggestion="Ensure the file is accessible and not locked"
            )
        
        # Apply pattern filtering if specified
        if compiled_pattern:
            log_lines = [line for line in log_lines if compiled_pattern.search(line)]
            logger.info(f"Pattern filtering applied: {len(log_lines)} lines matched")
        
        # Apply line limit if specified (get last N lines)
        if lines is not None and len(log_lines) > lines:
            log_lines = log_lines[-lines:]
            logger.info(f"Line limit applied: returning last {lines} lines")
        
        content = "".join(log_lines)
        lines_returned = len(log_lines)
        
        logger.info(f"Successfully read {lines_returned} lines from log file")
        
        return {
            "success": True,
            "content": content,
            "lines_returned": lines_returned,
            "file_path": file_path,
            "filtered": pattern is not None
        }
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"Log reading failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error reading log: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while reading log file",
            operation="log_reading",
            cause=str(e),
            suggestion="Check the log file and try again"
        )
        return error.to_response()


# Track file positions for tailing
_tail_positions: Dict[str, int] = {}


def tail_local_log(
    file_path: str,
    reset: bool = False
) -> Dict[str, Any]:
    """
    Tail local log file to get only new content since last read.
    
    This function tracks the file position and returns only content
    that has been added since the last call. Useful for monitoring
    log files for new entries.
    
    Args:
        file_path: Path to the log file
        reset: If True, reset the position tracker and return all content
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - content: New log content since last read
            - lines_returned: Number of new lines
            - file_path: Path to the log file
            - is_initial: True if this is the first read
            
    Raises:
        InvalidInputError: If file path is invalid
        ResourceAccessError: If file cannot be accessed
        ProcessingError: If log reading fails
    """
    try:
        # Validate file path
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise ResourceAccessError(
                "Log file not found",
                resource=file_path,
                reason="File does not exist",
                suggestion="Verify the file path is correct"
            )
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            raise ResourceAccessError(
                "Log file is not readable",
                resource=file_path,
                reason="Permission denied",
                suggestion="Check file permissions"
            )
        
        logger.info(f"Tailing log file: {file_path}")
        
        # Get absolute path for consistent tracking
        abs_path = os.path.abspath(file_path)
        
        # Reset position if requested
        if reset and abs_path in _tail_positions:
            del _tail_positions[abs_path]
            logger.info(f"Reset tail position for {file_path}")
        
        # Check if this is the first read
        is_initial = abs_path not in _tail_positions
        
        # Get current file size
        try:
            current_size = os.path.getsize(file_path)
        except Exception as e:
            raise ProcessingError(
                "Failed to get file size",
                operation="file_stat",
                cause=str(e),
                suggestion="Ensure the file is accessible"
            )
        
        # Get last known position
        last_position = _tail_positions.get(abs_path, 0)
        
        # Handle file truncation (file was rotated or cleared)
        if current_size < last_position:
            logger.warning(f"File appears to have been truncated: {file_path}")
            last_position = 0
        
        # Read new content
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                f.seek(last_position)
                new_content = f.read()
                new_position = f.tell()
        except Exception as e:
            raise ProcessingError(
                "Failed to read log file",
                operation="file_reading",
                cause=str(e),
                suggestion="Ensure the file is accessible and not locked"
            )
        
        # Update position tracker
        _tail_positions[abs_path] = new_position
        
        # Count lines
        lines_returned = new_content.count('\n')
        if new_content and not new_content.endswith('\n'):
            lines_returned += 1
        
        logger.info(f"Tailed {lines_returned} new lines from {file_path}")
        
        return {
            "success": True,
            "content": new_content,
            "lines_returned": lines_returned,
            "file_path": file_path,
            "is_initial": is_initial
        }
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"Log tailing failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error tailing log: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while tailing log file",
            operation="log_tailing",
            cause=str(e),
            suggestion="Check the log file and try again"
        )
        return error.to_response()



# Common timestamp patterns for log parsing
TIMESTAMP_PATTERNS = [
    # ISO 8601: 2024-01-15T10:30:45.123Z or 2024-01-15T10:30:45+00:00
    (r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?', 
     '%Y-%m-%dT%H:%M:%S'),
    # Common log format: 2024-01-15 10:30:45
    (r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',
     '%Y-%m-%d %H:%M:%S'),
    # Apache/Nginx: 15/Jan/2024:10:30:45
    (r'\d{2}/[A-Za-z]{3}/\d{4}:\d{2}:\d{2}:\d{2}',
     '%d/%b/%Y:%H:%M:%S'),
    # Syslog: Jan 15 10:30:45
    (r'[A-Za-z]{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}',
     '%b %d %H:%M:%S'),
]


def _parse_timestamp(line: str) -> Optional[datetime]:
    """
    Attempt to parse a timestamp from a log line using common formats.
    
    Args:
        line: Log line to parse
        
    Returns:
        Parsed datetime object or None if no timestamp found
    """
    for pattern, format_str in TIMESTAMP_PATTERNS:
        match = re.search(pattern, line)
        if match:
            timestamp_str = match.group(0)
            try:
                # Handle ISO 8601 with timezone
                if 'T' in timestamp_str:
                    # Remove microseconds and timezone for basic parsing
                    timestamp_str = re.sub(r'\.\d+', '', timestamp_str)
                    timestamp_str = re.sub(r'Z$', '', timestamp_str)
                    timestamp_str = re.sub(r'[+-]\d{2}:\d{2}$', '', timestamp_str)
                
                # Handle syslog format (add current year)
                if format_str == '%b %d %H:%M:%S':
                    current_year = datetime.now().year
                    timestamp_str = f"{timestamp_str} {current_year}"
                    format_str = '%b %d %H:%M:%S %Y'
                
                return datetime.strptime(timestamp_str, format_str)
            except ValueError:
                continue
    
    return None


def filter_logs_by_time(
    file_path: str,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    time_format: Optional[str] = None
) -> Dict[str, Any]:
    """
    Filter log entries by time range.
    
    Args:
        file_path: Path to the log file
        start_time: Start time (ISO 8601 or custom format)
        end_time: End time (ISO 8601 or custom format)
        time_format: Optional custom time format (strptime format)
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - content: Filtered log content
            - lines_returned: Number of lines in time range
            - file_path: Path to the log file
            - start_time: Start time used for filtering
            - end_time: End time used for filtering
            - lines_parsed: Number of lines with parseable timestamps
            
    Raises:
        InvalidInputError: If parameters are invalid
        ResourceAccessError: If file cannot be accessed
        ProcessingError: If log reading fails
    """
    try:
        # Validate file path
        if not file_path or not file_path.strip():
            raise InvalidInputError(
                "File path cannot be empty",
                parameter="file_path",
                value=file_path,
                suggestion="Provide a valid file path"
            )
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise ResourceAccessError(
                "Log file not found",
                resource=file_path,
                reason="File does not exist",
                suggestion="Verify the file path is correct"
            )
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            raise ResourceAccessError(
                "Log file is not readable",
                resource=file_path,
                reason="Permission denied",
                suggestion="Check file permissions"
            )
        
        # Parse time range
        start_dt = None
        end_dt = None
        
        if start_time:
            try:
                if time_format:
                    start_dt = datetime.strptime(start_time, time_format)
                else:
                    # Try ISO 8601 first
                    start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            except ValueError as e:
                raise InvalidInputError(
                    "Invalid start time format",
                    parameter="start_time",
                    value=start_time,
                    suggestion="Use ISO 8601 format (e.g., 2024-01-15T10:30:45) or provide time_format"
                )
        
        if end_time:
            try:
                if time_format:
                    end_dt = datetime.strptime(end_time, time_format)
                else:
                    # Try ISO 8601 first
                    end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            except ValueError as e:
                raise InvalidInputError(
                    "Invalid end time format",
                    parameter="end_time",
                    value=end_time,
                    suggestion="Use ISO 8601 format (e.g., 2024-01-15T10:30:45) or provide time_format"
                )
        
        if start_dt and end_dt and start_dt > end_dt:
            raise InvalidInputError(
                "Start time must be before end time",
                parameter="start_time",
                value=start_time,
                suggestion=f"Ensure start_time is before {end_time}"
            )
        
        logger.info(f"Filtering log by time range: {file_path}")
        
        # Read the log file
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                log_lines = f.readlines()
        except Exception as e:
            raise ProcessingError(
                "Failed to read log file",
                operation="file_reading",
                cause=str(e),
                suggestion="Ensure the file is accessible and not locked"
            )
        
        # Filter by time range
        filtered_lines = []
        lines_parsed = 0
        
        for line in log_lines:
            timestamp = _parse_timestamp(line)
            
            if timestamp:
                lines_parsed += 1
                
                # Check if timestamp is in range
                if start_dt and timestamp < start_dt:
                    continue
                if end_dt and timestamp > end_dt:
                    continue
                
                filtered_lines.append(line)
            elif not start_dt and not end_dt:
                # If no time range specified, include all lines
                filtered_lines.append(line)
        
        content = "".join(filtered_lines)
        lines_returned = len(filtered_lines)
        
        logger.info(f"Time filtering: {lines_returned} lines matched, {lines_parsed} lines had timestamps")
        
        return {
            "success": True,
            "content": content,
            "lines_returned": lines_returned,
            "file_path": file_path,
            "start_time": start_time,
            "end_time": end_time,
            "lines_parsed": lines_parsed
        }
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"Time-based log filtering failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error filtering logs by time: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while filtering logs by time",
            operation="time_filtering",
            cause=str(e),
            suggestion="Check the log file and time parameters"
        )
        return error.to_response()



def read_remote_log(
    host: str,
    username: str,
    log_path: str,
    password: Optional[str] = None,
    key_file: Optional[str] = None,
    port: int = 22,
    lines: Optional[int] = None,
    pattern: Optional[str] = None,
    timeout: int = 10,
    max_retries: int = 3
) -> Dict[str, Any]:
    """
    Read log file from remote server via SSH.
    
    This function connects to a remote server via SSH and retrieves log content.
    It supports common cloud log locations and includes retry logic for reliability.
    
    Args:
        host: Remote server hostname/IP
        username: SSH username
        log_path: Path to log file on remote server
        password: SSH password (optional, use key_file instead if possible)
        key_file: Path to SSH private key file (optional)
        port: SSH port (default 22)
        lines: Number of recent lines to read (None = all lines)
        pattern: Regex pattern to filter log entries (None = no filtering)
        timeout: Connection timeout in seconds
        max_retries: Maximum number of retry attempts for transient failures
        
    Returns:
        Dictionary containing:
            - success: True if successful
            - content: Log file content
            - lines_returned: Number of lines returned
            - host: Remote server hostname
            - log_path: Path to log file on remote server
            - filtered: Whether pattern filtering was applied
            
    Raises:
        InvalidInputError: If parameters are invalid
        ResourceAccessError: If connection or file access fails
        ProcessingError: If log reading fails
    """
    try:
        # Validate log path
        if not log_path or not log_path.strip():
            raise InvalidInputError(
                "Log path cannot be empty",
                parameter="log_path",
                value=log_path,
                suggestion="Provide a valid log file path"
            )
        
        # Validate lines parameter
        if lines is not None and lines < 1:
            raise InvalidInputError(
                "Lines parameter must be >= 1",
                parameter="lines",
                value=lines,
                suggestion="Specify a positive number of lines"
            )
        
        # Validate pattern parameter
        if pattern is not None:
            try:
                re.compile(pattern)
            except re.error as e:
                raise InvalidInputError(
                    "Invalid regex pattern",
                    parameter="pattern",
                    value=pattern,
                    suggestion=f"Fix regex syntax error: {str(e)}"
                )
        
        logger.info(f"Reading remote log: {username}@{host}:{log_path}")
        
        # Attempt connection with retries
        last_error = None
        for attempt in range(max_retries):
            try:
                # Get SSH connection (from pool or create new)
                client = _get_ssh_connection(
                    host=host,
                    username=username,
                    password=password,
                    key_file=key_file,
                    port=port,
                    timeout=timeout
                )
                
                # Build command to read log file
                # Use tail if lines specified, otherwise cat
                if lines:
                    command = f"tail -n {lines} {log_path}"
                else:
                    command = f"cat {log_path}"
                
                # Add grep for pattern filtering if specified
                if pattern:
                    # Escape single quotes in pattern for shell
                    escaped_pattern = pattern.replace("'", "'\\''")
                    command = f"{command} | grep -E '{escaped_pattern}'"
                
                logger.info(f"Executing remote command: {command}")
                
                # Execute command
                stdin, stdout, stderr = client.exec_command(
                    command,
                    timeout=_SSH_COMMAND_TIMEOUT
                )
                
                # Read output
                exit_status = stdout.channel.recv_exit_status()
                output = stdout.read().decode('utf-8', errors='replace')
                error_output = stderr.read().decode('utf-8', errors='replace')
                
                # Check for errors
                if exit_status != 0:
                    # grep returns exit code 1 when no matches found
                    if pattern and exit_status == 1 and not error_output:
                        logger.info("Pattern filtering returned no matches")
                        output = ""
                    else:
                        logger.error(f"Remote command failed with exit code {exit_status}: {error_output}")
                        raise ProcessingError(
                            "Failed to read remote log file",
                            operation="remote_command",
                            cause=error_output or f"Exit code: {exit_status}",
                            suggestion="Verify the log file path exists and is readable on the remote server"
                        )
                
                # Count lines
                lines_returned = output.count('\n')
                if output and not output.endswith('\n'):
                    lines_returned += 1
                
                logger.info(f"Successfully read {lines_returned} lines from remote log")
                
                return {
                    "success": True,
                    "content": output,
                    "lines_returned": lines_returned,
                    "host": host,
                    "log_path": log_path,
                    "filtered": pattern is not None
                }
                
            except (InvalidInputError, ResourceAccessError, ProcessingError):
                # Don't retry on validation or auth errors
                raise
            
            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                
                # Close potentially broken connection
                try:
                    close_ssh_connection(host, username, port)
                except:
                    pass
                
                if attempt < max_retries - 1:
                    # Exponential backoff
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    # Final attempt failed
                    raise ProcessingError(
                        "Failed to read remote log after retries",
                        operation="remote_log_reading",
                        cause=str(last_error),
                        suggestion="Check network connectivity and remote server status"
                    )
        
    except (InvalidInputError, ResourceAccessError, ProcessingError) as e:
        logger.error(f"Remote log reading failed: {e}")
        return e.to_response()
    
    except Exception as e:
        logger.error(f"Unexpected error reading remote log: {e}", exc_info=True)
        error = ProcessingError(
            "Unexpected error while reading remote log",
            operation="remote_log_reading",
            cause=str(e),
            suggestion="Check connection parameters and try again"
        )
        return error.to_response()


# Common cloud log locations for convenience
COMMON_LOG_LOCATIONS = {
    "azure": {
        "app_service": "/home/LogFiles/Application",
        "docker": "/home/LogFiles/docker",
        "http": "/home/LogFiles/http",
    },
    "aws": {
        "apache": "/var/log/httpd",
        "nginx": "/var/log/nginx",
        "syslog": "/var/log/syslog",
        "application": "/var/log/application",
    },
    "generic": {
        "syslog": "/var/log/syslog",
        "messages": "/var/log/messages",
        "auth": "/var/log/auth.log",
    }
}


def get_common_log_path(cloud_provider: str, log_type: str) -> Optional[str]:
    """
    Get common log file path for cloud providers.
    
    Args:
        cloud_provider: Cloud provider name (azure, aws, generic)
        log_type: Type of log (e.g., app_service, apache, syslog)
        
    Returns:
        Log file path or None if not found
    """
    provider = COMMON_LOG_LOCATIONS.get(cloud_provider.lower())
    if provider:
        return provider.get(log_type.lower())
    return None
