# -*- coding: utf-8 -*-
# scripts/initialize_param_db.py
import os
import json
import re
import subprocess
from param_management.param_extractor import ParamExtractor
from param_management.param_formatter import ParamFormatter
from param_management.param_database import ParamDatabase
from connection.connection_manager import ConnectionManager

# 要初始化的命令列表 (仅包含WSL中确认可用的命令)
COMMANDS = [
    "cyclictest",  # rt-tests套件中的命令
    "stress-ng",
    "iperf3",
    "ethtool"
    # 其他未确认可用的命令已移除
]

# IPC命令的元数据配置
IPC_METADATA = {
    "lmbench": {
        "ipc_type": ["shmem", "pipe", "socket"],
        "test_scenarios": ["latency", "bandwidth"],
        "min_version": "3.0"
    },
    "rt-tests": {
        "ipc_type": ["msg_queue", "shmem"],
        "test_scenarios": ["latency"],
        "min_version": "0.85",
        "custom_test": "cyclictest --shared-mem -a [cpus] -i [interval]"
    },
    "msg_bench": {
        "ipc_type": ["msg_queue"],
        "test_scenarios": ["throughput"],
        "min_version": "1.2"
    },
    "shm_bench": {
        "ipc_type": ["shmem"],
        "test_scenarios": ["latency", "throughput"],
        "min_version": "1.1"
    }
}

def initialize_db():
    extractor = ParamExtractor()
    formatter = ParamFormatter()
    db = ParamDatabase("param_db.json")
    
    # 加载现有的命令定义
    with open("tests/test_configs/test_commands.json", "r", encoding="utf-8") as f:
        test_commands = json.load(f)
    
    for command in COMMANDS:
        print(f"Processing command: {command}")
        
        # 使用ConnectionManager执行WSL命令
        conn = ConnectionManager()
        
        # 提取参数信息
        success, help_text = conn.send_command(f"{command} --help")
        if not success:
            print(f"  Failed to extract parameters for {command}: {help_text}")
            continue
            
        # 打印原始帮助文本用于调试
        print(f"\nRaw help text for {command}:")
        print(help_text)
        print("-"*80)
            
        # 直接解析帮助文本
        raw_params = extractor.parse_help_text(help_text)
        if not raw_params:
            print(f"  No parameters extracted for {command}")
            continue

        # 格式化参数
        formatted_params = formatter.format_params(raw_params)
        json_schema = formatter.to_json_schema(formatted_params)
        
        # 获取模板（如果存在）
        template = test_commands.get("commands", {}).get(command, {}).get("template", "")
        
        # 尝试提取版本信息
        version = None
        version_checks = [
            f"{command} --version",
            f"{command} --help"
        ]
        
        for check in version_checks:
            try:
                success, result = conn.send_command(check)
                if success:
                    version_match = re.search(r'(\d+\.\d+(?:\.\d+)?)', result)
                    if version_match:
                        version = version_match.group(1)
                        break
            except Exception as e:
                print(f"Version check failed for {command} with '{check}': {str(e)}")

        # 保存到数据库 (匹配ParamDatabase期望的格式)
        params = {
            "template": template,
            "raw_params": raw_params,
            "formatted_params": formatted_params,
            "json_schema": json_schema
        }
        
        # 添加基本元数据 (ToolMetadata需要的字段)
        metadata = {
            "version": version or "1.0",
            "min_version": IPC_METADATA.get(command, {}).get("min_version", "1.0"),
            "version_checks": []
        }
        
        # 将ipc_info直接存储在params中
        params["ipc_info"] = IPC_METADATA.get(command, {})
        
        db.add_command(command, params, metadata=metadata)
        print(f"  Added {len(raw_params)} parameters for {command} (version: {version or 'unknown'})")
    
    print("Database initialization completed.")

if __name__ == "__main__":
    initialize_db()
