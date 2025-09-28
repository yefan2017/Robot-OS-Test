# -*- coding: utf-8 -*-

from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

class ConnectionStrategy(ABC):
    @abstractmethod
    def connect(self) -> Tuple[bool, str]:
        pass
        
    @abstractmethod
    def disconnect(self) -> str:
        pass
        
    @abstractmethod
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        pass
        
    @abstractmethod
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        pass
        
    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        pass
        
    @abstractmethod
    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        pass
        
    @abstractmethod
    def get_file(self, remote_path: str, local_path: str) -> bool:
        pass
