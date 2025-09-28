# -*- coding: utf-8 -*-

import os
import json
from typing import Dict, List, Any
from getgauge.python import Messages
from command.command_optimizer import CommandOptimizer
from param_management.param_database import ParamDatabase
from param_management.param_validator import ParamValidator

class ParametrizedCommand:
    def __init__(self):
        self.command_templates = {}
        self.param_spaces = {}
        self.command_history = []
        self.optimizer = CommandOptimizer()
    
    def get_history(self) -> list:
        """Get the history of commands executed"""
        return self.command_history
    
    def load_command_definitions(self, file_path: str):
        """从JSON文件加载命令定义"""
        try:
            if not os.path.exists(file_path):
                return False
            
            with open(file_path, 'r', encoding="utf-8") as f:
                data = json.load(f)
            
            # 添加schema加载逻辑
            for command, config in data.items():
                # 确保包含必需的schema字段
                if "json_schema" not in config:
                    # 转换文档格式
                    if "formatted_params" in config:
                        config["json_schema"] = self._generate_schema(config["formatted_params"])
                self.db.add_command(command, config)
        
            # 初始化validator
            self._init_validator()
            Messages.write_message(f"Loaded {len(self.command_templates)} command templates")
            return True
        except Exception as e:
            Messages.write_message(f"Error loading command definitions: {str(e)}")
            return False
    
    def _init_validator(self):
        """初始化参数验证器"""
        for command in self.db.list_commands():
            command_data = self.db.get_command(command)
            if command_data and "json_schema" in command_data:
                self.validator.load_schema(command, command_data["json_schema"])

    def _generate_schema(self, formatted_params: dict) -> dict:
        """将formatted_params转换为json schema格式"""
        properties = {}
        for param, config in formatted_params.items():
            schema = {
                "type": config.get("type", "string"),
                "description": config.get("description", ""),
                "default": config.get("default")
            }
            if "choices" in config:
                schema["enum"] = config["choices"]
            properties[param] = schema
    
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": properties,
            "additionalProperties": False
        }

    def generate_command(self, command_id: str, params: Dict[str, Any] = None) -> str:
        """生成参数化命令"""
        if command_id not in self.command_templates:
            Messages.write_message(f"Unknown command ID: {command_id}")
            return ""
        
        template = self.command_templates[command_id]
        
        # 如果未提供参数，使用默认值
        if params is None:
            params = self.get_default_params(command_id)
        
        # 应用参数到模板
        try:
            command = template.format(**params)
            self.command_history.append({
                "command_id": command_id,
                "params": params,
                "command": command
            })
            return command
        except KeyError as e:
            Messages.write_message(f"Missing parameter for command: {str(e)}")
            return ""
    
    def get_default_params(self, command_id: str) -> Dict[str, Any]:
        """获取命令的默认参数"""
        if command_id in self.param_spaces:
            return {k: v[0] for k, v in self.param_spaces[command_id].items()}
        return {}
    
    def get_param_space(self, command_id: str) -> Dict[str, List]:
        """获取参数的搜索空间"""
        return self.param_spaces.get(command_id, {})
    
    def optimize_parameters(self, command_id: str, history: List[Dict], objective: str = "minimize") -> Dict[str, Any]:
        """优化命令参数"""
        return self.optimizer.optimize(command_id, self.param_spaces.get(command_id, {}), history, objective)
    

class EnhancedParametrizedCommand:
    def __init__(self, db_path="templates/tool_configs/param_db.json"):
        self.db = ParamDatabase(db_path)
        self.validator = ParamValidator()
        self.command_history = []
    
    def load_command_definitions(self, file_path: str):
        """从JSON文件加载命令定义"""
        try:
            if not os.path.exists(file_path):
                return False
            
            with open(file_path, 'r', encoding="utf-8") as f:
                data = json.load(f)
            
            # 添加schema加载逻辑
            for command, config in data.items():
                # 确保包含必需的schema字段
                if "json_schema" not in config and "formatted_params" in config:
                    config["json_schema"] = self._generate_schema(config["formatted_params"])
                self.db.add_command(command, config)
        
            # 初始化validator
            self._init_validator()
            Messages.write_message(f"Loaded {len(self.command_templates)} command templates")
            return True
        except Exception as e:
            Messages.write_message(f"Error loading command definitions: {str(e)}")
            return False
    
    def _init_validator(self):
        """初始化参数验证器"""
        for command in self.db.list_commands():
            command_data = self.db.get_command(command)
            if command_data and "json_schema" in command_data:
                self.validator.load_schema(command, command_data["json_schema"])

    def _generate_schema(self, formatted_params: dict) -> dict:
        """将formatted_params转换为json schema格式"""
        properties = {}
        for param, config in formatted_params.items():
            schema = {
                "type": config.get("type", "string"),
                "description": config.get("description", ""),
                "default": config.get("default")
            }
            if "choices" in config:
                schema["enum"] = config["choices"]
            properties[param] = schema
    
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": properties,
            "additionalProperties": False
        }
    
    def generate_command(self, command_id: str, params: Dict[str, Any] = None) -> str:
        """生成参数化命令"""
        command_data = self.db.get_command(command_id)
        if not command_data:
            Messages.write_message(f"Unknown command ID: {command_id}")
            return ""
        
        template = command_data.get("template", "")
        if not template:
            Messages.write_message(f"No template found for command: {command_id}")
            return ""
        
        # 如果未提供参数，使用默认值
        if params is None:
            params = self.get_default_params(command_id)
        
        # 验证参数
        if not self.validator.validate_params(command_id, params):
            Messages.write_message(f"Invalid parameters for command {command_id}")
            return ""
        
        # 应用参数到模板
        try:
            command = template.format(**params)
            self.command_history.append({
                "command_id": command_id,
                "params": params,
                "command": command
            })
            return command
        except KeyError as e:
            Messages.write_message(f"Missing parameter for command: {str(e)}")
            return ""
    
    def get_default_params(self, command_id: str) -> Dict[str, Any]:
        """获取命令的默认参数"""
        return self.validator.generate_default_params(command_id)
    
    def get_param_space(self, command_id: str) -> Dict[str, List]:
        """获取参数的搜索空间"""
        command_data = self.db.get_command(command_id)
        if not command_data:
            return {}
        
        param_space = {}
        for param, config in command_data["formatted_params"].items():
            if "choices" in config:
                param_space[param] = config["choices"]
            elif "values" in config:
                param_space[param] = config["values"]
            else:
                param_space[param] = [config.get("default", "")]
        
        return param_space
    
    def get_optimized_params(self, command_id: str) -> Dict[str, Any]:
        """获取优化后的参数"""
        command_data = self.db.get_command(command_id)
        return command_data.get("optimized_params", {})
