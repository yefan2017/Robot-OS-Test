# -*- coding: utf-8 -*-

import time
from getgauge.python import Messages, data_store
from connection.connection_manager import ConnectionManager
from typing import Tuple, Dict, Any

class CommandExecutor:
    def __init__(self, connection_manager: ConnectionManager):
        self.conn_mgr = connection_manager
        self.command_history = []
    
    def execute(self, command: str, timeout: int = 30) -> Tuple[bool, Dict]:
        """执行命令并记录结果"""
        start_time = time.time()
        success, output = self.conn_mgr.execute_command(command, timeout)
        execution_time = time.time() - start_time
        
        result = {
            "command": command,
            "success": success,
            "output": output,
            "execution_time": execution_time,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.command_history.append(result)
        data_store.spec["last_command_result"] = result
        return success, result
    
    def execute_sequence(self, commands: list, delay: float = 1.0) -> list:
        """执行一系列命令"""
        results = []
        for cmd in commands:
            success, result = self.execute(cmd)
            results.append(result)
            if not success:
                break
            time.sleep(delay)
        return results
    
    def get_history(self) -> list:
        """获取命令历史"""
        return self.command_history
