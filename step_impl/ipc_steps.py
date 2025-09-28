# -*- coding: utf-8 -*-

from getgauge.python import step, before_scenario, after_scenario, Messages
from connection.connection_manager import ConnectionManager
import time
import json
import os

conn_mgr: ConnectionManager = ConnectionManager()

@before_scenario
def setup():
    Messages.write_message("Starting IPC performance test")

@step("执行99个优先级进程测试")
def run_priority_processes():
    # 在目标系统上创建99个不同优先级的进程
    command = """
    for i in {1..99}; do
        cyclictest -p $i -n -i100 -D1h -q > /tmp/cyclictest_p$i.log &
        echo "Started priority $i process"
    done
    """
    result = conn_mgr.execute_command(command)
    assert result["status"] == 0, f"Failed to start processes: {result['stderr']}"
    Messages.write_message("Started 99 priority processes")

@step("运行IPC性能测试")
def run_ipc_performance():
    # 执行IPC性能测试
    command = "ipc_latency_test -m shmem -p 99 -t 1000 -s 128 -c 1000 > /tmp/ipc_results.log"
    result = conn_mgr.execute_command(command)
    assert result["status"] == 0, f"IPC test failed: {result['stderr']}"
    Messages.write_message("Completed IPC performance test")

@step("验证P99延迟 <operator_name> <threshold> μs")
def verify_p99_latency(operator_name, threshold):
    # 获取测试结果
    command = "cat /tmp/ipc_results.log"
    result = conn_mgr.execute_command(command)
    assert result["status"] == 0, f"Failed to get results: {result['stderr']}"
    
    # 解析结果
    p99 = None
    for line in result["stdout"].split("\n"):
        if "99th percentile latency" in line:
            p99 = float(line.split()[3])
            break
    
    assert p99 is not None, "P99 latency not found in results"
    
    # 获取阈值
    threshold = float(os.getenv("ipc_threshold", 15))
    
    # 验证
    assert p99 < threshold, f"P99 latency {p99}μs exceeds threshold {threshold}μs"
    Messages.write_message(f"Verified P99 latency: {p99}μs < {threshold}μs")

@step("生成IPC性能报告")
def generate_ipc_report():
    """生成完整的IPC性能测试报告"""
    # 收集所有测试结果
    ipc_results = DataStoreFactory.spec_data_store().get("ipc_results")
    latency_data = DataStoreFactory.spec_data_store().get("latency_results")
    
    # 获取验证结果
    verification_results = []
    for result in DataStoreFactory.spec_data_store().get("verification_results", []):
        verification_results.append({
            "operator": result.get("operator", ""),
            "actual": result.get("actual", 0),
            "expected": result.get("expected", 0),
            "passed": result.get("passed", False),
            "message": result.get("message", "")
        })
    
    # 准备报告数据
    report_data = {
        "test": "IPC Performance",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "environment": {
            "connection_type": conn_mgr.get_connection(),
            "system_info": conn_mgr.get_status()
            "system_info": conn_mgr.get_status()
        },
        "test_parameters": {
            "message_size": 128,
            "iterations": 1000,
            "process_count": 99
        },
        "results": ipc_results,
        "latency_distribution": latency_data,
        "verification": verification_results
    }
    
    # 使用报告生成器
    from utils.report_generator import ReportGenerator
    report_generator = ReportGenerator()
    report_file = report_generator.generate_report("ipc_performance", report_data)
    
    Messages.write_message(f"生成IPC性能报告: {report_file}")
    return report_file

@after_scenario
def cleanup():
    """Close the connection manager after each scenario."""
    conn_mgr.close()  # type: ignore[attr-defined]
