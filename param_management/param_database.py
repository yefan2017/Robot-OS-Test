# -*- coding: utf-8 -*-

import os
import json
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from .tool_metadata import ToolMetadata
from .exceptions import VersionError, ConfigError

class ParamDatabase:
    def __init__(self, db_path: str = "param_db.json"):
        self.db_path = db_path
        self.data = {}
        self._load_db()
    
    def _load_db(self):
        """加载数据库"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except:
                self.data = {}

    def load_yaml_config(self, path: str) -> None:
        """从YAML文件加载配置"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            for cmd in config.get('commands', []):
                self.add_command(
                    command=cmd['name'],
                    params=cmd.get('params', {}),
                    metadata=cmd.get('metadata')
                )
                
        except yaml.YAMLError as e:
            raise ConfigError(f"Invalid YAML file: {str(e)}")
        except KeyError as e:
            raise ConfigError(f"Missing required field: {str(e)}")
        except Exception as e:
            raise ConfigError(f"Error loading YAML config: {str(e)}")
    
    def save_db(self):
        """保存数据库"""
        # Convert ToolMetadata objects to dicts for JSON serialization
        serializable_data = {}
        for cmd, cmd_data in self.data.items():
            serializable_data[cmd] = {
                'params': cmd_data['params'],
                'metadata': vars(cmd_data['metadata']) if cmd_data['metadata'] else None
            }
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(serializable_data, f, indent=2)
    
    def add_command(self, command: str, params: Dict, metadata: Optional[Dict] = None):
        """添加命令参数配置"""
        self.data[command] = {
            'params': params,
            'metadata': ToolMetadata(**metadata) if metadata else None
        }
        self.save_db()

    def get_command_metadata(self, command: str) -> Optional[ToolMetadata]:
        """获取命令的元数据"""
        cmd_data = self.data.get(command)
        return cmd_data.get('metadata') if cmd_data else None

    def validate_version(self, command: str, version: str) -> bool:
        """验证版本兼容性"""
        metadata = self.get_command_metadata(command)
        if not metadata:
            return True
        return metadata.is_version_compatible(version)
    
    def get_command(self, command: str) -> Dict:
        """获取命令参数配置"""
        cmd_data = self.data.get(command, {})
        return cmd_data.get('params', {}) if isinstance(cmd_data, dict) else cmd_data
    
    def update_command(self, command: str, updates: Dict):
        """更新命令参数配置"""
        if command in self.data:
            self.data[command].update(updates)
            self.save_db()
    
    def list_commands(self) -> List[str]:  # 修复了类型注解
        """列出所有存储的命令"""
        return list(self.data.keys())
