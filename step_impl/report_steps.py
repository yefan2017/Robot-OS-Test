# -*- coding: utf-8 -*-

from getgauge.python import step, before_spec, after_spec, Messages, DataStoreFactory
from utils.report_generator import ReportGenerator
from utils.data_models import ReportData
import os
import json

@step("生成<report_type>报告")
def generate_report(report_type):
    """生成指定类型的报告"""
    # 从DataStore中获取测试结果
    results = DataStoreFactory.spec_data_store().get("results", {})
    
    # 创建报告数据模型
    report_data = ReportData(
        report_type,
        results.get("metrics", {}),
        results.get("raw_data", {}))
    
    # 生成报告
    report_generator = ReportGenerator()
    report_path = report_generator.generate_unified_report(report_data)
    
    Messages.write_message(f"已生成 {report_type} 报告: {report_path}")
    return report_path

@step("验证报告<report_path>已生成")
def verify_report_generated(report_path):
    """验证报告文件是否已生成"""
    assert os.path.exists(report_path), f"报告文件 {report_path} 不存在"
    Messages.write_message(f"报告验证成功: {report_path}")

@step("保存报告数据")
def save_report_data():
    """保存当前测试结果数据用于报告生成"""
    # 在实际项目中，这里会收集测试结果并保存到DataStore
    # 示例数据
    report_data = {
        "metrics": {
            "min_latency": 15,
            "avg_latency": 42,
            "max_latency": 80,
            "p99_latency": 75
        },
        "raw_data": {
            "test_name": "IPC性能测试",
            "environment": "WSL2 Ubuntu 20.04",
            "timestamp": "2025-07-10 16:30:00",
            "parameters": {
                "message_size": 128,
                "iterations": 1000,
                "process_count": 99
            },
            "results": [
                {"iteration": 1, "latency": 42},
                {"iteration": 2, "latency": 45},
                {"iteration": 3, "latency": 40}
            ]
        }
    }
    
    DataStoreFactory.spec_data_store().put("results", report_data)
    Messages.write_message("报告数据已保存")
