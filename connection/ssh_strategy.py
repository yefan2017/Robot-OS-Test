# -*- coding: utf-8 -*-

import paramiko
import time
import logging
from .connection_strategy import ConnectionStrategy
from typing import Tuple, Dict, Any
from utils.encoding_utils import safe_str, get_system_encoding

class SSHStrategy(ConnectionStrategy):
    def __init__(self, config: dict):
        self.config = config
        self.ssh = None
        self.connection_state = "disconnected"
        self.last_activity = time.time()
        
    def connect(self) -> Tuple[bool, str]:
        if self.connection_state == "connected":
            return True, "Already connected"
            
        target_ip = self.config['TARGET_IP']
        target_user = self.config['TARGET_USER']
        target_password = self.config['TARGET_PASSWORD']
        target_port = int(self.config.get('TARGET_PORT', '22'))
        
        if not target_ip or not target_password:
            return False, "SSH connection details not provided"
        
        # Validate port number
        if not (1 <= target_port <= 65535):
            return False, f"Invalid SSH port: {target_port}"
        
        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            self.ssh.connect(
                target_ip,
                port=target_port,
                username=target_user,
                password=target_password
            )
            
            # Configure SSH keepalive
            if self.config.get('keepalive', True):
                transport = self.ssh.get_transport()
                if transport:
                    transport.set_keepalive(self.config.get('keepalive_interval', 30))
            self.connection_state = "connected"
            self.last_activity = time.time()
            return True, f"Connected to {target_user}@{target_ip} (keepalive: {self.config.get('keepalive_interval', 30)}s)"
        except paramiko.AuthenticationException:
            return False, "SSH authentication failed"
        except Exception as e:
            return False, f"SSH connection failed: {safe_str(e)}"
    
    def disconnect(self) -> str:
        if self.ssh:
            self.ssh.close()
        self.ssh = None
        self.connection_state = "disconnected"
        return "SSH connection closed"
    
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        if not self.ssh or self.connection_state != "connected":
            return False, "Not connected"
            
        try:
            self.ssh.get_transport().set_keepalive(10)
            stdin, stdout, stderr = self.ssh.exec_command(command, timeout=timeout)
            output = stdout.read().decode()
            error = stderr.read().decode()
            
            self.last_activity = time.time()
            
            if error:
                return False, error
            return True, output
        except Exception as e:
            return False, f"Send command failed: {safe_str(e)}"
    
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        if not self.ssh or self.connection_state != "connected":
            return False, "Not connected"
            
        start_time = time.time()
        buffer = ""
        
        try:
            channel = self.ssh.get_transport().open_session()
            channel.settimeout(timeout or 30)
            channel.exec_command("tail -f /dev/null")  # Keep session open
            
            while time.time() - start_time < (timeout or 30):
                if channel.recv_ready():
                    data = channel.recv(1024).decode()
                    buffer += data
                    if pattern in buffer:
                        return True, buffer
                time.sleep(0.1)
                
            return False, f"Timeout waiting for pattern: {pattern}"
        except Exception as e:
            return False, f"Error waiting for response: {safe_str(e)}"
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "type": "ssh",
            "state": self.connection_state,
            "last_activity": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity))
        }
    
    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        # SSH file transfer not implemented in this strategy
        return False
        
    def get_file(self, remote_path: str, local_path: str) -> bool:
        # SSH file transfer not implemented in this strategy
        return False
