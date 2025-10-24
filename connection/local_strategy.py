# -*- coding: utf-8 -*-

import subprocess
import time
import os
import logging
from typing import Tuple, Dict, Any
from .connection_strategy import ConnectionStrategy

class LocalStrategy(ConnectionStrategy):
    def __init__(self, config: dict):
        self.config = config
        self.connection_state = "disconnected"
        self.last_activity = time.time()
        self.logger = logging.getLogger("LocalStrategy")
        
    def connect(self) -> Tuple[bool, str]:
        """Connect to local system - always succeeds"""
        if self.connection_state == "connected":
            return True, "Already connected"
            
        self.connection_state = "connected"
        self.last_activity = time.time()
        self.logger.info("Connected to local system")
        return True, "Connected to local system"
    
    def disconnect(self) -> str:
        """Disconnect from local system"""
        self.connection_state = "disconnected"
        return "Disconnected from local system"
    
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        """Execute command locally"""
        if self.connection_state != "connected":
            return False, "Not connected"
            
        try:
            # Run command locally
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                timeout=timeout or 30,
                text=True
            )
            self.last_activity = time.time()
            
            output = result.stdout
            if result.stderr:
                output = output + "\nError: " + result.stderr
            
            return result.returncode == 0, output
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, f"Command failed: {str(e)}"
    
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        """Wait for response - not implemented for local execution"""
        return False, "Not implemented for local execution"
    
    def get_status(self) -> Dict[str, Any]:
        """Get connection status"""
        return {
            "type": "local",
            "state": self.connection_state,
            "last_activity": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity))
        }
    
    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        """Copy file locally (for compatibility)"""
        try:
            import shutil
            shutil.copy2(local_path, remote_path)
            return True
        except Exception as e:
            self.logger.error(f"File transfer failed: {str(e)}")
            return False
            
    def get_file(self, remote_path: str, local_path: str) -> bool:
        """Copy file locally (for compatibility)"""
        try:
            import shutil
            shutil.copy2(remote_path, local_path)
            return True
        except Exception as e:
            self.logger.error(f"File download failed: {str(e)}")
            return False
