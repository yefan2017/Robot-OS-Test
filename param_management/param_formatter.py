# -*- coding: utf-8 -*-

import json
from typing import Dict, Any

class ParamFormatter:
    def __init__(self):
        self.type_mapping = {
            "int": "integer",
            "float": "number",
            "str": "string",
            "string": "string",
            "path": "string",
            "file": "string",
            "dir": "string",
            "choice": "enum",
            "choices": "enum",
            "bool": "boolean"
        }
    
    def format_params(self, raw_params: Dict[str, Dict]) -> Dict[str, Dict]:
        """格式化参数信息为标准化结构"""
        formatted = {}
        
        for param_name, param_info in raw_params.items():
            formatted_param = {
                "name": param_name,
                "description": param_info.get("description", ""),
                "type": self._determine_type(param_info),
                "required": False,
                "default": param_info.get("default"),
                "choices": param_info.get("choices")
            }
            
            # 设置别名
            if "short" in param_info and "long" in param_info:
                formatted_param["aliases"] = [param_info["short"], param_info["long"]]
            elif "short" in param_info:
                formatted_param["aliases"] = [param_info["short"]]
            elif "long" in param_info:
                formatted_param["aliases"] = [param_info["long"]]
            
            formatted[param_name] = formatted_param
        
        return formatted
    
    def _determine_type(self, param_info: Dict) -> str:
        """确定参数类型"""
        # 如果提供了值类型
        if "value_type" in param_info:
            value_type = param_info["value_type"].lower()
            return self.type_mapping.get(value_type, value_type)
        
        # 如果有可选值，则视为枚举类型
        if "choices" in param_info:
            return "enum"
        
        # 根据描述推断类型
        description = param_info.get("description", "").lower()
        if "integer" in description or "int" in description:
            return "integer"
        if "float" in description or "number" in description:
            return "number"
        if "boolean" in description or "flag" in description:
            return "boolean"
        if "file" in description or "path" in description:
            return "string"
        
        return "string"
    
    def to_json_schema(self, formatted_params: Dict[str, Dict]) -> Dict[str, Any]:
        """转换为JSON Schema格式"""
        properties = {}
        required = []
        
        for param_name, param_info in formatted_params.items():
            prop = {
                "type": param_info["type"],
                "description": param_info["description"]
            }
            
            if param_info["type"] == "enum" and "choices" in param_info:
                prop["enum"] = param_info["choices"]
            
            if "default" in param_info:
                prop["default"] = param_info["default"]
            
            properties[param_name] = prop
            
            if param_info.get("required", False):
                required.append(param_name)
        
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": properties,
            "required": required
        }