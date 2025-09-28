# -*- coding: utf-8 -*-

import json
import jsonschema
from typing import Dict, Any, Optional
from .exceptions import VersionError
from .param_database import ParamDatabase

class ParamValidator:
    def __init__(self, param_db: Optional[ParamDatabase] = None):
        self.schemas = {}
        self.param_db = param_db
    
    def load_schema(self, command: str, schema: Dict):
        """加载JSON Schema"""
        self.schemas[command] = schema
    
    def validate_params(self, command: str, params: Dict, version: Optional[str] = None) -> bool:
        """验证参数是否符合模式"""
        if command not in self.schemas:
            return False
        
        # First validate version if available
        if version and self.param_db:
            if not self.param_db.validate_version(command, version):
                raise VersionError(f"Version {version} is not compatible for command {command}")
        
        # Then validate schema
        try:
            jsonschema.validate(params, self.schemas[command])
            return True
        except jsonschema.ValidationError as e:
            print(f"参数验证失败: {str(e)}")
            return False
    
    def generate_default_params(self, command: str) -> Dict:
        """生成默认参数配置"""
        if command not in self.schemas:
            return {}
        
        schema = self.schemas[command]
        defaults = {}
        
        for param, config in schema["properties"].items():
            if "default" in config:
                defaults[param] = config["default"]
            elif config["type"] == "boolean":
                defaults[param] = False
            elif config["type"] == "integer":
                defaults[param] = 0
            elif config["type"] == "number":
                defaults[param] = 0.0
            elif config["type"] == "string":
                defaults[param] = ""
            elif config["type"] == "enum":
                defaults[param] = config["enum"][0]
        
        return defaults
