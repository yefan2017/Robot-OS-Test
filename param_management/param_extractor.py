# -*- coding: utf-8 -*-

import re
import subprocess
import json
from typing import Dict, List, Tuple, Any

class ParamExtractor:
    def __init__(self):
        self.param_patterns = {}
    
    def extract_params(self, command: str) -> Dict[str, Dict]:
        """提取命令的参数信息"""
        try:
            # 处理WSL命令
            if command.startswith("bash "):
                cmd_parts = command.split()
                cmd_parts.append("--help")
            else:
                cmd_parts = [command, "--help"]
            
            # 执行命令获取帮助信息
            result = subprocess.run(
                cmd_parts,
                capture_output=True,
                text=True,
                check=True
            )
            help_text = result.stdout
            
            # 解析帮助文本
            return self.parse_help_text(help_text)
        except Exception as e:
            print(f"Error extracting parameters for {command}: {str(e)}")
            return {}
    
    def parse_help_text(self, help_text: str) -> Dict[str, Dict]:
        """解析帮助文本提取参数信息"""
        params = {}
        lines = help_text.splitlines()
        
        for line in lines:
            line = line.strip()
            
            # 匹配短参数格式: -f, --foo
            if line.startswith('-'):
                parts = line.split(maxsplit=2)
                if len(parts) >= 2:
                    # 处理短参数 (-f) 和长参数 (--foo)
                    options = parts[0].split(',')
                    description = parts[1] if len(parts) > 1 else ""
                    
                    param_info = {
                        "description": description.strip(),
                        "value_type": "bool"  # Default to boolean flag
                    }
                    
                    # Check if description suggests a value is needed
                    if "=" in description or "N" in description or "string" in description.lower():
                        param_info["value_type"] = "string"
                    
                    # Add all option variants
                    for opt in options:
                        opt = opt.strip()
                        if opt.startswith('--'):
                            param_info["long"] = opt[2:]
                        elif opt.startswith('-'):
                            param_info["short"] = opt[1:]
                    
                    # Use first option as key
                    key = options[0].strip().lstrip('-')
                    params[key] = param_info
        
        return params
