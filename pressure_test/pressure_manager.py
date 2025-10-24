# -*- coding: utf-8 -*-

import os
import time
import json
import subprocess
import threading
from typing import Dict, List, Any, Optional
try:
    from getgauge.python import Messages, DataStoreFactory
except ImportError:
    # Fallback for when running outside Gauge context
    class Messages:
        @staticmethod
        def write_message(msg):
            print(f"[INFO] {msg}")
    
    class DataStoreFactory:
        class spec_data_store:
            @staticmethod
            def get(key):
                return None
            @staticmethod
            def put(key, value):
                pass

from connection.connection_manager import ConnectionManager
from command.command_executor import CommandExecutor
from command.parametrized_command import ParametrizedCommand
from command.command_optimizer import CommandOptimizer
from utils.data_parser import DataParser

class PressureManager:
    def __init__(self, connection_manager: ConnectionManager):
        self.conn_mgr = connection_manager
        self.cmd_executor = CommandExecutor(connection_manager)
        self.cmd_manager = ParametrizedCommand()
        try:
            self.optimizer = CommandOptimizer()
        except:
            self.optimizer = None
        try:
            self.data_parser = DataParser()
        except:
            self.data_parser = None
        self.test_suites = {}
        self.test_results = {}
        self.background_processes = []
    
    def load_command_definitions(self, file_path: str) -> bool:
        """加载命令定义"""
        return self.cmd_manager.load_command_definitions(file_path)
    
    def load_test_suite(self, suite_name: str, config_path: str) -> bool:
        """加载压力测试套件配置"""
        try:
            if not os.path.exists(config_path):
                Messages.write_message(f"Test suite config not found: {config_path}")
                return False
            
            with open(config_path, 'r', encoding="utf-8") as f:
                config = json.load(f)
                self.test_suites[suite_name] = config
            Messages.write_message(f"Loaded test suite '{suite_name}' with {len(config['commands'])} commands")
            return True
        except Exception as e:
            Messages.write_message(f"Error loading test suite: {str(e)}")
            return False
    
    def run_test_suite(self, suite_name: str, iterations: int = 1, optimize: bool = False) -> bool:
        """运行压力测试套件"""
        if suite_name not in self.test_suites:
            Messages.write_message(f"Test suite '{suite_name}' not found")
            return False
        
        suite = self.test_suites[suite_name]
        results = []
        
        # 确保连接
        if not self.conn_mgr.connect()[0]:
            return False
        
        # 启动后台进程
        self._start_background_processes(suite)
        
        try:
            # 运行多次迭代
            for iteration in range(iterations):
                iter_results = []
                Messages.write_message(f"Starting iteration {iteration+1}/{iterations}")
                
                # 优化参数（如果需要）
                if optimize and self.optimizer:
                    self._optimize_parameters(suite)
                
                # 执行所有命令
                for command_def in suite["commands"]:
                    # 跳过后台命令
                    if command_def.get("background", False):
                        continue
                        
                    command_id = command_def["id"]
                    params = command_def.get("params", {})
                    
                    # 生成命令
                    command_str = self.cmd_manager.generate_command(command_id, params)
                    if not command_str:
                        continue
                    
                    # 执行命令
                    success, result = self.cmd_executor.execute(command_str, command_def.get("timeout", 30))
                    if not success:
                        result["status"] = "error"
                    else:
                        # 解析结果
                        if self.data_parser:
                            try:
                                parsed = self.data_parser.parse_output(command_id, result["output"])
                                result["parsed"] = parsed
                            except:
                                result["parsed"] = {}
                        else:
                            result["parsed"] = {}
                        result["status"] = "completed"
                    
                    # 记录结果
                    iter_results.append({
                        "command_id": command_id,
                        "command": command_str,
                        "result": result,
                        "params": params
                    })
                
                # 保存迭代结果
                results.append(iter_results)
                DataStoreFactory.spec_data_store().put(f"{suite_name}_iteration_{iteration}", iter_results)
            
            # 保存完整结果
            DataStoreFactory.spec_data_store().put(f"{suite_name}_results", results)
            return True
            
        finally:
            # 停止后台进程
            self._stop_background_processes()
    
    def _optimize_parameters(self, suite):
        """为测试套件优化参数"""
        if not self.optimizer:
            Messages.write_message("Optimizer not available, skipping parameter optimization")
            return
            
        for command_def in suite["commands"]:
            command_id = command_def["id"]
            
            try:
                # 获取历史数据
                history = self.cmd_manager.get_history()
                
                # 优化参数
                optimized_params = self.optimizer.optimize(
                    command_id,
                    self.cmd_manager.get_param_space(command_id),
                    history
                )
                
                # 应用优化后的参数
                command_def["params"] = optimized_params
                Messages.write_message(f"Optimized parameters for {command_id}: {json.dumps(optimized_params)}")
            except Exception as e:
                Messages.write_message(f"Error optimizing parameters for {command_id}: {str(e)}")
    
    def _start_background_processes(self, suite):
        """启动后台压力进程"""
        self.background_processes = []
        
        for command_def in suite["commands"]:
            if command_def.get("background", False):
                command_id = command_def["id"]
                params = command_def.get("params", {})
                
                # 生成命令
                command_str = self.cmd_manager.generate_command(command_id, params)
                if command_str:
                    try:
                        # 在后台执行命令
                        process = subprocess.Popen(
                            command_str.split(),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE
                        )
                        self.background_processes.append(process)
                        Messages.write_message(f"Started background process: {command_id}")
                    except Exception as e:
                        Messages.write_message(f"Error starting background process {command_id}: {str(e)}")
    
    def _stop_background_processes(self):
        """停止所有后台进程"""
        for process in self.background_processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass
        
        self.background_processes = []
        Messages.write_message("Stopped all background processes")
