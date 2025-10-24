# -*- coding: utf-8 -*-

import serial
import time
from .connection_strategy import ConnectionStrategy
from typing import Tuple, Dict, Any

class UARTStrategy(ConnectionStrategy):
    def __init__(self, config: dict):
        self.config = config
        self.serial = None
        self.connection_state = "disconnected"
        self.last_activity = time.time()
        
    def connect(self) -> Tuple[bool, str]:
        if self.connection_state == "connected":
            return True, "Already connected"
            
        uart_port = self.config['UART_PORT']
        uart_baud = self.config['UART_BAUD']
        
        try:
            self.serial = serial.Serial(
                port=uart_port,
                baudrate=uart_baud,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1
            )
            self.connection_state = "connected"
            self.last_activity = time.time()
            return True, f"Opened UART port {uart_port} at {uart_baud} baud"
        except serial.SerialException as e:
            return False, f"UART connection failed: {str(e)}"
    
    def disconnect(self) -> str:
        if self.serial:
            self.serial.close()
        self.serial = None
        self.connection_state = "disconnected"
        return "UART connection closed"
    
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        if not self.serial or self.connection_state != "connected":
            return False, "Not connected"
            
        try:
            if timeout:
                self.serial.write_timeout = timeout
                
            self.serial.write((command + "\n").encode())
            self.last_activity = time.time()
            return True, f"Command sent: {command}"
        except Exception as e:
            return False, f"Send command failed: {str(e)}"
    
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        if not self.serial or self.connection_state != "connected":
            return False, "Not connected"
            
        start_time = time.time()
        buffer = ""
        timeout = timeout or 30
        
        while time.time() - start_time < timeout:
            if self.serial.in_waiting > 0:
                data = self.serial.read(self.serial.in_waiting).decode()
                buffer += data
                if pattern in buffer:
                    return True, buffer
            time.sleep(0.1)
        
        return False, f"Timeout waiting for pattern: {pattern}"
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "type": "uart",
            "state": self.connection_state,
            "last_activity": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity))
        }
    
    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        # UART file transfer not implemented in this strategy
        return False
        
    def get_file(self, remote_path: str, local_path: str) -> bool:
        # UART file transfer not implemented in this strategy
        return False
