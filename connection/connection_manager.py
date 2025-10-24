# -*- coding: utf-8 -*-

import os
import time
import threading
import logging
import subprocess
from dotenv import load_dotenv
from getgauge.python import Messages
from typing import Tuple, Dict, Any, Union
from .connection_strategy import ConnectionStrategy
from .ssh_strategy import SSHStrategy
from .uart_strategy import UARTStrategy
from .wsl_strategy import WSLStrategy
from .local_strategy import LocalStrategy
from .file_transfer_strategy import SSHFileTransferStrategy, WSLFileTransferStrategy

# Load environment variables
load_dotenv()

class ConnectionManager:
    def __init__(self):
        self.connection_strategy: ConnectionStrategy = None
        self.connection_type = None
        self.connection_state = "disconnected"
        self.last_activity = time.time()
        self.retry_count = 0
        self.max_retries = 3
        self.retry_delay = 1
        self.lock = threading.Lock()
        self.logger = logging.getLogger("ConnectionManager")
        self.connection_stats = {
            'successful_connections': 0,
            'failed_connections': 0,
            'last_error': None
        }
        # Connection-specific timeouts (seconds)
        self.timeouts = {
            'ssh': 30,
            'uart': 60,
            'wsl': 10,
            'local': 30
        }
        self.file_transfer_strategy = None

    def _create_strategy(self, connection_type: str) -> ConnectionStrategy:
        """Create connection strategy based on type"""
        config = {
            'TARGET_IP': os.getenv("TARGET_IP") or os.getenv("target_ip"),
            'TARGET_USER': os.getenv("TARGET_USER") or os.getenv("target_user", "root"),
            'TARGET_PASSWORD': os.getenv("TARGET_PASSWORD") or os.getenv("target_password"),
            'TARGET_PORT': os.getenv("TARGET_PORT") or os.getenv("target_port", "22"),
            'UART_PORT': os.getenv("UART_PORT") or os.getenv("uart_port", "COM3"),
            'UART_BAUD': int(os.getenv("UART_BAUD") or os.getenv("uart_baud", "115200")),
            'WSL_DISTRO': os.getenv("WSL_DISTRO", "Ubuntu-20.04"),
            'keepalive': True,
            'keepalive_interval': 30, 
            'keepalive_count_max': 100
        }

        if connection_type == "ssh":
            return SSHStrategy(config)
        elif connection_type == "uart":
            return UARTStrategy(config)
        elif connection_type == "wsl":
            return WSLStrategy(config)
        elif connection_type == "local":
            return LocalStrategy(config)
        else:
            raise ValueError(f"Unknown connection type: {connection_type}")
    
    def get_connection_type(self) -> str:
        """Determine connection type with smart environment detection"""
        # Check if we're in Docker/Linux environment first
        if self._is_docker_environment():
            return "local"
        if self._is_linux_environment():
            return "local"
            
        # Check environment variables for specific connection types
        if os.getenv("use_wsl", "false").lower() == "true":
            return "wsl"
        if os.getenv("TARGET_IP") or os.getenv("target_ip"):
            return "ssh"
        if os.getenv("UART_PORT") or os.getenv("uart_port"):
            return "uart"
            
        # Default to local execution
        return "local"
    
    def _is_docker_environment(self) -> bool:
        """Check if running in Docker container"""
        try:
            # Check for Docker environment files
            if os.path.exists("/.dockerenv"):
                return True
            # Check cgroup for Docker
            with open("/proc/1/cgroup", "r") as f:
                if "docker" in f.read():
                    return True
            return False
        except:
            return False
    
    def _is_linux_environment(self) -> bool:
        """Check if running in Linux environment"""
        import platform
        return platform.system().lower() == "linux"
    
    def get_connection(self) -> str:
        """Get current connection type"""
        return self.connection_type or self.get_connection_type()
    
    def close(self) -> str:
        """Close connection"""
        return self.disconnect()
    
    def connect(self) -> Tuple[bool, str]:
        """Establish connection"""
        with self.lock:
            if self.connection_state == "connected":
                return True, "Already connected"
                
            # Demo mode simulation
            if os.getenv("DEMO_MODE", "false").lower() == "true":
                self.connection_state = "connected"
                self.connection_type = "demo"
                self.connection_stats['successful_connections'] += 1
                
                # Create a dummy strategy for demo mode
                class DemoStrategy:
                    def send_command(self, command, timeout):
                        return True, f"Simulated command: {command}"
                    def wait_for_response(self, pattern, timeout):
                        return True, f"Simulated response to: {pattern}"
                    def disconnect(self):
                        return "Disconnected from demo mode"
                
                self.connection_strategy = DemoStrategy()
                return True, "Connected in demo mode"
            
            self.connection_type = self.get_connection_type()
            
            for attempt in range(self.max_retries + 1):
                try:
                    # Create and connect using strategy
                    self.connection_strategy = self._create_strategy(self.connection_type)
                    success, message = self.connection_strategy.connect()
                    
                    if not success:
                        raise ConnectionError(message)
                    
                    self.connection_state = "connected"
                    self.last_activity = time.time()
                    self.connection_stats['successful_connections'] += 1
                    self.retry_count = 0
                    
                    # Initialize file transfer strategy
                    if self.connection_type == "ssh":
                        self.file_transfer_strategy = SSHFileTransferStrategy(self.connection_strategy.ssh)
                    elif self.connection_type == "wsl":
                        self.file_transfer_strategy = WSLFileTransferStrategy()
                    
                    return True, f"Connected via {self.connection_type}"
                
                except Exception as e:
                    self._handle_connection_error(f"Connection attempt {attempt + 1} failed", e)
                    if attempt < self.max_retries:
                        time.sleep(self.retry_delay * (attempt + 1))
            
            # In demo mode, simulate success even if connection fails
            if os.getenv("DEMO_MODE", "false").lower() == "true":
                self.connection_state = "connected"
                self.connection_type = "demo"
                self.connection_stats['successful_connections'] += 1
                
                # Use the same DemoStrategy class defined earlier
                self.connection_strategy = DemoStrategy()
                return True, "Simulated connection in demo mode"
            
            return False, f"Connection failed after {self.max_retries} attempts"
    
    def disconnect(self) -> str:
        """Disconnect and return status message"""
        with self.lock:
            message = "Disconnected"  # Default message
            if self.connection_strategy:
                try:
                    message = self.connection_strategy.disconnect()
                except Exception as e:
                    self.logger.warning(f"Error closing connection: {str(e)}")
                    message = f"Error disconnecting: {str(e)}"
                finally:
                    self.connection_strategy = None
            
            self.connection_state = "disconnected"
            return message
    
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        """Send command (doesn't wait for response)"""
        if not self.connect()[0]:
            return False, "Not connected"
        
        try:
            if timeout is None:
                timeout = self.timeouts.get(self.connection_type, 30)
                
            return self.connection_strategy.send_command(command, timeout)
        except Exception as e:
            self.connection_state = "error"
            return False, f"Send command failed: {str(e)}"
    
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        """Wait for specific response"""
        if not self.connect()[0]:
            return False, "Not connected"
        
        if timeout is None:
            timeout = self.timeouts.get(self.connection_type, 30)
            
        return self.connection_strategy.wait_for_response(pattern, timeout)
    
    def pause(self, seconds: int):
        """Pause for specified time"""
        time.sleep(seconds)
        return True, f"Paused for {seconds} seconds"
    
    def stop_current_operation(self):
        """Stop current operation"""
        if self.connection_type == "ssh":
            self.send_command("\x03")  # Ctrl+C
        return True, "Operation stopped"
    
    def _handle_connection_error(self, message: str, error: Exception):
        """Handle connection error"""
        self.connection_state = "error"
        self.connection_stats['failed_connections'] += 1
        self.connection_stats['last_error'] = str(error)
        self.logger.error(f"{message}: {str(error)}")
        self.retry_count += 1

    def get_status(self) -> Dict[str, Any]:
        """Get connection status"""
        status = {
            "state": self.connection_state,
            "type": self.connection_type,
            "last_activity": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity)),
            "idle_time": time.time() - self.last_activity,
            "stats": self.connection_stats,
            "retry_count": self.retry_count
        }
        
        if self.connection_strategy:
            status.update(self.connection_strategy.get_status())
            
        return status

    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        """Transfer file using the appropriate strategy with line ending conversion"""
        if self.connection_type == "demo":
            self.logger.info(f"Simulating file transfer: {local_path} -> {remote_path}")
            return True
        if not self.file_transfer_strategy:
            return False
            
        try:
            # For shell scripts, convert line endings to LF
            if local_path.endswith('.sh'):
                # Read file content
                with open(local_path, 'rb') as f:
                    content = f.read()
                
                # Convert CRLF to LF
                content = content.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
                
                # Write converted content to temporary file
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix='.sh') as temp_file:
                    temp_file.write(content)
                    temp_path = temp_file.name
                
                # Transfer temporary file
                result = self.file_transfer_strategy.upload_file(temp_path, remote_path)
                
                # Clean up temporary file
                import os
                os.unlink(temp_path)
                return result
            else:
                return self.file_transfer_strategy.upload_file(local_path, remote_path)
        except Exception as e:
            self.logger.error(f"File transfer error: {str(e)}")
            return False

    def get_file(self, remote_path: str, local_path: str) -> bool:
        """Get file using the appropriate strategy"""
        if self.connection_type == "demo":
            self.logger.info(f"Simulating file download: {remote_path} -> {local_path}")
            return True
        if not self.file_transfer_strategy:
            return False
            
        try:
            return self.file_transfer_strategy.download_file(remote_path, local_path)
        except Exception as e:
            self.logger.error(f"File download error: {str(e)}")
            return False
            
    # Adapter methods for Gauge step compatibility
    def execute_command(self, command: str) -> dict:
        """Adapter method for Gauge step compatibility"""
        success, message = self.send_command(command)
        stdout = message if success else ""
        stderr = "" if success else message
        return {
            "status": 0 if success else 1,
            "stdout": stdout,
            "stderr": stderr
        }

    def connect_ssh(self):
        """Adapter for step compatibility"""
        return self.connect()[0]

    def connect_uart(self):
        """Adapter for step compatibility"""
        return self.connect()[0]
