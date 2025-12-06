"""
Tests for log processing tools.
"""

import os
import tempfile
import pytest
from datetime import datetime

from src.you_are_my_eyes.log_tools import (
    read_local_log,
    tail_local_log,
    filter_logs_by_time,
    _parse_timestamp,
    _tail_positions
)


class TestReadLocalLog:
    """Tests for read_local_log function."""
    
    def test_read_entire_log_file(self):
        """Test reading entire log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            f.write("Line 2\n")
            f.write("Line 3\n")
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path)
            
            assert result["success"] is True
            assert result["content"] == "Line 1\nLine 2\nLine 3\n"
            assert result["lines_returned"] == 3
            assert result["file_path"] == temp_path
            assert result["filtered"] is False
        finally:
            os.unlink(temp_path)
    
    def test_read_last_n_lines(self):
        """Test reading last N lines from log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            for i in range(10):
                f.write(f"Line {i+1}\n")
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path, lines=3)
            
            assert result["success"] is True
            assert result["content"] == "Line 8\nLine 9\nLine 10\n"
            assert result["lines_returned"] == 3
        finally:
            os.unlink(temp_path)
    
    def test_read_with_pattern_filter(self):
        """Test reading log file with regex pattern filter."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("INFO: Starting application\n")
            f.write("ERROR: Connection failed\n")
            f.write("INFO: Retrying connection\n")
            f.write("ERROR: Timeout occurred\n")
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path, pattern=r'ERROR')
            
            assert result["success"] is True
            assert result["lines_returned"] == 2
            assert "ERROR: Connection failed" in result["content"]
            assert "ERROR: Timeout occurred" in result["content"]
            assert "INFO" not in result["content"]
            assert result["filtered"] is True
        finally:
            os.unlink(temp_path)
    
    def test_read_with_combined_filters(self):
        """Test reading with both pattern and line limit."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            for i in range(10):
                if i % 2 == 0:
                    f.write(f"ERROR: Error {i+1}\n")
                else:
                    f.write(f"INFO: Info {i+1}\n")
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path, lines=2, pattern=r'ERROR')
            
            assert result["success"] is True
            assert result["lines_returned"] == 2
            assert "ERROR: Error 7" in result["content"]
            assert "ERROR: Error 9" in result["content"]
        finally:
            os.unlink(temp_path)
    
    def test_file_not_found(self):
        """Test error handling for non-existent file."""
        result = read_local_log("/nonexistent/file.log")
        
        assert result["success"] is False
        assert result["error"]["type"] == "ResourceAccessError"
        assert "not found" in result["error"]["message"].lower()
    
    def test_invalid_pattern(self):
        """Test error handling for invalid regex pattern."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("test\n")
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path, pattern=r'[invalid(')
            
            assert result["success"] is False
            assert result["error"]["type"] == "InvalidInputError"
        finally:
            os.unlink(temp_path)
    
    def test_empty_file(self):
        """Test reading empty log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            temp_path = f.name
        
        try:
            result = read_local_log(temp_path)
            
            assert result["success"] is True
            assert result["content"] == ""
            assert result["lines_returned"] == 0
        finally:
            os.unlink(temp_path)


class TestTailLocalLog:
    """Tests for tail_local_log function."""
    
    def setup_method(self):
        """Clear tail positions before each test."""
        _tail_positions.clear()
    
    def test_initial_tail_returns_all_content(self):
        """Test that first tail returns all content."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            f.write("Line 2\n")
            temp_path = f.name
        
        try:
            result = tail_local_log(temp_path)
            
            assert result["success"] is True
            assert result["content"] == "Line 1\nLine 2\n"
            assert result["is_initial"] is True
            assert result["lines_returned"] == 2
        finally:
            os.unlink(temp_path)
    
    def test_subsequent_tail_returns_only_new_content(self):
        """Test that subsequent tails return only new content."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            f.write("Line 2\n")
            temp_path = f.name
        
        try:
            # First tail
            result1 = tail_local_log(temp_path)
            assert result1["is_initial"] is True
            
            # Append new content
            with open(temp_path, 'a') as f:
                f.write("Line 3\n")
                f.write("Line 4\n")
            
            # Second tail should only return new content
            result2 = tail_local_log(temp_path)
            
            assert result2["success"] is True
            assert result2["content"] == "Line 3\nLine 4\n"
            assert result2["is_initial"] is False
            assert result2["lines_returned"] == 2
        finally:
            os.unlink(temp_path)
    
    def test_tail_with_no_new_content(self):
        """Test tailing when no new content has been added."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            temp_path = f.name
        
        try:
            # First tail
            tail_local_log(temp_path)
            
            # Second tail with no new content
            result = tail_local_log(temp_path)
            
            assert result["success"] is True
            assert result["content"] == ""
            assert result["lines_returned"] == 0
        finally:
            os.unlink(temp_path)
    
    def test_tail_with_reset(self):
        """Test resetting tail position."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            f.write("Line 2\n")
            temp_path = f.name
        
        try:
            # First tail
            tail_local_log(temp_path)
            
            # Reset and tail again
            result = tail_local_log(temp_path, reset=True)
            
            assert result["success"] is True
            assert result["content"] == "Line 1\nLine 2\n"
            assert result["is_initial"] is True
        finally:
            os.unlink(temp_path)
    
    def test_tail_handles_file_truncation(self):
        """Test that tail handles file truncation gracefully."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("Line 1\n")
            f.write("Line 2\n")
            temp_path = f.name
        
        try:
            # First tail
            tail_local_log(temp_path)
            
            # Truncate file
            with open(temp_path, 'w') as f:
                f.write("New Line 1\n")
            
            # Tail should detect truncation and read from beginning
            result = tail_local_log(temp_path)
            
            assert result["success"] is True
            assert result["content"] == "New Line 1\n"
        finally:
            os.unlink(temp_path)


class TestFilterLogsByTime:
    """Tests for filter_logs_by_time function."""
    
    def test_filter_by_start_time(self):
        """Test filtering logs by start time."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("2024-01-15 10:00:00 INFO: Message 1\n")
            f.write("2024-01-15 11:00:00 INFO: Message 2\n")
            f.write("2024-01-15 12:00:00 INFO: Message 3\n")
            temp_path = f.name
        
        try:
            result = filter_logs_by_time(
                temp_path,
                start_time="2024-01-15T11:00:00"
            )
            
            assert result["success"] is True
            assert result["lines_returned"] == 2
            assert "Message 1" not in result["content"]
            assert "Message 2" in result["content"]
            assert "Message 3" in result["content"]
        finally:
            os.unlink(temp_path)
    
    def test_filter_by_end_time(self):
        """Test filtering logs by end time."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("2024-01-15 10:00:00 INFO: Message 1\n")
            f.write("2024-01-15 11:00:00 INFO: Message 2\n")
            f.write("2024-01-15 12:00:00 INFO: Message 3\n")
            temp_path = f.name
        
        try:
            result = filter_logs_by_time(
                temp_path,
                end_time="2024-01-15T11:00:00"
            )
            
            assert result["success"] is True
            assert result["lines_returned"] == 2
            assert "Message 1" in result["content"]
            assert "Message 2" in result["content"]
            assert "Message 3" not in result["content"]
        finally:
            os.unlink(temp_path)
    
    def test_filter_by_time_range(self):
        """Test filtering logs by time range."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("2024-01-15 09:00:00 INFO: Message 1\n")
            f.write("2024-01-15 10:00:00 INFO: Message 2\n")
            f.write("2024-01-15 11:00:00 INFO: Message 3\n")
            f.write("2024-01-15 12:00:00 INFO: Message 4\n")
            temp_path = f.name
        
        try:
            result = filter_logs_by_time(
                temp_path,
                start_time="2024-01-15T10:00:00",
                end_time="2024-01-15T11:00:00"
            )
            
            assert result["success"] is True
            assert result["lines_returned"] == 2
            assert "Message 1" not in result["content"]
            assert "Message 2" in result["content"]
            assert "Message 3" in result["content"]
            assert "Message 4" not in result["content"]
        finally:
            os.unlink(temp_path)
    
    def test_parse_iso8601_timestamps(self):
        """Test parsing ISO 8601 timestamps."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("2024-01-15T10:00:00Z INFO: Message 1\n")
            f.write("2024-01-15T11:00:00+00:00 INFO: Message 2\n")
            temp_path = f.name
        
        try:
            result = filter_logs_by_time(
                temp_path,
                start_time="2024-01-15T10:30:00"
            )
            
            assert result["success"] is True
            assert result["lines_returned"] == 1
            assert "Message 2" in result["content"]
        finally:
            os.unlink(temp_path)
    
    def test_invalid_time_format(self):
        """Test error handling for invalid time format."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("test\n")
            temp_path = f.name
        
        try:
            result = filter_logs_by_time(
                temp_path,
                start_time="invalid-time"
            )
            
            assert result["success"] is False
            assert result["error"]["type"] == "InvalidInputError"
        finally:
            os.unlink(temp_path)


class TestParseTimestamp:
    """Tests for _parse_timestamp helper function."""
    
    def test_parse_iso8601(self):
        """Test parsing ISO 8601 timestamps."""
        line = "2024-01-15T10:30:45Z INFO: Test message"
        result = _parse_timestamp(line)
        
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
        assert result.hour == 10
        assert result.minute == 30
        assert result.second == 45
    
    def test_parse_common_log_format(self):
        """Test parsing common log format."""
        line = "2024-01-15 10:30:45 INFO: Test message"
        result = _parse_timestamp(line)
        
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
    
    def test_parse_apache_format(self):
        """Test parsing Apache/Nginx log format."""
        line = "15/Jan/2024:10:30:45 +0000 GET /index.html"
        result = _parse_timestamp(line)
        
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
    
    def test_parse_no_timestamp(self):
        """Test that lines without timestamps return None."""
        line = "This is a log line without a timestamp"
        result = _parse_timestamp(line)
        
        assert result is None



class TestSSHConnectionManagement:
    """Tests for SSH connection management functions."""
    
    def test_get_connection_key(self):
        """Test connection key generation."""
        from src.you_are_my_eyes.log_tools import _get_connection_key
        
        key = _get_connection_key("example.com", "user", 22)
        assert key == "user@example.com:22"
        
        key2 = _get_connection_key("192.168.1.1", "admin", 2222)
        assert key2 == "admin@192.168.1.1:2222"
    
    def test_cleanup_stale_connections(self):
        """Test cleanup of stale connections."""
        from src.you_are_my_eyes.log_tools import (
            _ssh_connections,
            _cleanup_stale_connections,
            _CONNECTION_TIMEOUT
        )
        from unittest.mock import Mock
        import time
        
        # Clear connections
        _ssh_connections.clear()
        
        # Add a stale connection
        mock_client = Mock()
        stale_time = time.time() - _CONNECTION_TIMEOUT - 10
        _ssh_connections["test@example.com:22"] = (mock_client, stale_time)
        
        # Add a fresh connection
        fresh_client = Mock()
        fresh_time = time.time()
        _ssh_connections["test@fresh.com:22"] = (fresh_client, fresh_time)
        
        # Cleanup
        _cleanup_stale_connections()
        
        # Stale connection should be removed
        assert "test@example.com:22" not in _ssh_connections
        # Fresh connection should remain
        assert "test@fresh.com:22" in _ssh_connections
        
        # Cleanup
        _ssh_connections.clear()
    
    def test_close_all_ssh_connections(self):
        """Test closing all SSH connections."""
        from src.you_are_my_eyes.log_tools import (
            _ssh_connections,
            close_all_ssh_connections
        )
        from unittest.mock import Mock
        import time
        
        # Clear connections
        _ssh_connections.clear()
        
        # Add mock connections
        mock_client1 = Mock()
        mock_client2 = Mock()
        _ssh_connections["test1@example.com:22"] = (mock_client1, time.time())
        _ssh_connections["test2@example.com:22"] = (mock_client2, time.time())
        
        # Close all
        close_all_ssh_connections()
        
        # All connections should be closed
        assert len(_ssh_connections) == 0
        mock_client1.close.assert_called_once()
        mock_client2.close.assert_called_once()


class TestReadRemoteLog:
    """Tests for read_remote_log function."""
    
    def test_invalid_empty_host(self):
        """Test error handling for empty host."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="",
            username="user",
            log_path="/var/log/app.log",
            password="password"
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "host" in result["error"]["message"].lower()
    
    def test_invalid_empty_username(self):
        """Test error handling for empty username."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="",
            log_path="/var/log/app.log",
            password="password"
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "username" in result["error"]["message"].lower()
    
    def test_invalid_empty_log_path(self):
        """Test error handling for empty log path."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="user",
            log_path="",
            password="password"
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "log path" in result["error"]["message"].lower()
    
    def test_invalid_no_auth_method(self):
        """Test error handling when neither password nor key_file provided."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="user",
            log_path="/var/log/app.log"
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "password" in result["error"]["message"].lower() or "key" in result["error"]["message"].lower()
    
    def test_invalid_key_file_not_found(self):
        """Test error handling for non-existent key file."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="user",
            log_path="/var/log/app.log",
            key_file="/nonexistent/key.pem"
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "key file" in result["error"]["message"].lower()
    
    def test_invalid_lines_parameter(self):
        """Test error handling for invalid lines parameter."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="user",
            log_path="/var/log/app.log",
            password="password",
            lines=0
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "lines" in result["error"]["message"].lower()
    
    def test_invalid_regex_pattern(self):
        """Test error handling for invalid regex pattern."""
        from src.you_are_my_eyes.log_tools import read_remote_log
        
        result = read_remote_log(
            host="example.com",
            username="user",
            log_path="/var/log/app.log",
            password="password",
            pattern="[invalid("
        )
        
        assert result["success"] is False
        assert result["error"]["type"] == "InvalidInputError"
        assert "pattern" in result["error"]["message"].lower()


class TestCommonLogLocations:
    """Tests for common log location helpers."""
    
    def test_get_azure_log_path(self):
        """Test getting Azure log paths."""
        from src.you_are_my_eyes.log_tools import get_common_log_path
        
        path = get_common_log_path("azure", "app_service")
        assert path == "/home/LogFiles/Application"
        
        path = get_common_log_path("azure", "docker")
        assert path == "/home/LogFiles/docker"
    
    def test_get_aws_log_path(self):
        """Test getting AWS log paths."""
        from src.you_are_my_eyes.log_tools import get_common_log_path
        
        path = get_common_log_path("aws", "nginx")
        assert path == "/var/log/nginx"
        
        path = get_common_log_path("aws", "syslog")
        assert path == "/var/log/syslog"
    
    def test_get_generic_log_path(self):
        """Test getting generic log paths."""
        from src.you_are_my_eyes.log_tools import get_common_log_path
        
        path = get_common_log_path("generic", "syslog")
        assert path == "/var/log/syslog"
        
        path = get_common_log_path("generic", "auth")
        assert path == "/var/log/auth.log"
    
    def test_get_unknown_provider(self):
        """Test getting log path for unknown provider."""
        from src.you_are_my_eyes.log_tools import get_common_log_path
        
        path = get_common_log_path("unknown", "app")
        assert path is None
    
    def test_get_unknown_log_type(self):
        """Test getting log path for unknown log type."""
        from src.you_are_my_eyes.log_tools import get_common_log_path
        
        path = get_common_log_path("azure", "unknown")
        assert path is None
