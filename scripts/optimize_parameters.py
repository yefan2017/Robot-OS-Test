# -*- coding: utf-8 -*-
# scripts/optimize_parameters.py
import json
import numpy as np
from param_management.param_optimizer import ParamOptimizer
from param_management.param_database import ParamDatabase
from connection.connection_manager import ConnectionManager
from command.command_executor import CommandExecutor
from utils.data_parser import DataParser

# 目标函数：最小化延迟
def objective_function(params, command_id, conn_mgr, cmd_executor, data_parser):
    # 生成命令
    command = f"{command_id} "
    for key, value in params.items():
        if isinstance(value, str):
            command += f"--{key} '{value}' "
        else:
            command += f"--{key} {value} "
    
    # 执行命令
    success, result = cmd_executor.execute(command, timeout=60)
    if not success:
        return float('inf')  # 返回一个很大的值表示失败
    
    # 解析结果
    parsed = data_parser.parse_output(command_id, result["output"])
    
    # 提取性能指标（这里以延迟为例）
    latency = parsed.get("max_latency", float('inf'))
    return latency

def optimize_command_parameters(command_id):
    # 初始化组件
    conn_mgr = ConnectionManager()
    cmd_executor = CommandExecutor(conn_mgr)
    data_parser = DataParser()
    optimizer = ParamOptimizer()
    db = ParamDatabase("param_db.json")
    
    # 确保连接
    if not conn_mgr.connect()[0]:
        print("Connection failed")
        return
    
    # 获取参数空间
    command_data = db.get_command(command_id)
    if not command_data:
        print(f"No data found for command: {command_id}")
        return
    
    param_space = command_data["formatted_params"]
    
    # 定义包装函数
    def wrapped_objective(params):
        return objective_function(params, command_id, conn_mgr, cmd_executor, data_parser)
    
    # 优化参数
    best_params = optimizer.optimize_parameters(param_space, wrapped_objective)
    
    # 保存优化结果
    db.update_command(command_id, {"optimized_params": best_params})
    
    print(f"Optimized parameters for {command_id}: {best_params}")
    
    # 关闭连接
    conn_mgr.disconnect()

if __name__ == "__main__":
    commands_to_optimize = ["cyclictest", "stress_ng", "iperf3"]
    for command in commands_to_optimize:
        optimize_command_parameters(command)