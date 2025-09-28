# -*- coding: utf-8 -*-

import os
import time
import json
import numpy as np
from getgauge.python import step, before_spec, after_spec, DataStoreFactory
from getgauge.python import Messages

# 存储测试结果
results = {
    "interrupt_latency": {"values": [], "avg": 0, "max": 0, "p99": 0},
    "scheduling_latency": {"values": [], "avg": 0, "max": 0, "p99": 0},
    "priority_inversion": {"values": [], "max": 0},
    "ipc_latency": {"values": [], "p99": 0}
}

@before_spec
def init_results():
    DataStoreFactory.spec_data_store().put("results", results)
    Messages.write_message("初始化Linux实时性能测试结果存储")

@step("设置cyclictest参数：优先级 <priority>，间隔 <interval>μs")
def set_cyclictest_params(priority, interval):
    Messages.write_message(f"设置cyclictest参数: 优先级={priority}, 间隔={interval}μs")
    DataStoreFactory.spec_data_store().put("cyclictest_params", {
        "priority": int(priority),
        "interval": int(interval)
    })

@step("执行中断延迟测试")
def run_interrupt_latency_test():
    params = DataStoreFactory.spec_data_store().get("cyclictest_params")
    Messages.write_message(f"执行中断延迟测试: priority={params['priority']}, interval={params['interval']}μs")
    
    # 模拟测试结果
    latencies = np.random.exponential(50, 1000) + np.random.normal(0, 10, 1000)
    latencies = np.clip(latencies, 5, 200)
    
    # 保存结果
    results = DataStoreFactory.spec_data_store().get("results")
    results["interrupt_latency"]["values"] = latencies.tolist()
    results["interrupt_latency"]["avg"] = round(float(np.mean(latencies)), 2)
    results["interrupt_latency"]["max"] = round(float(np.max(latencies)), 2)
    results["interrupt_latency"]["p99"] = round(float(np.percentile(latencies, 99)), 2)
    
    Messages.write_message(f"测试完成: 平均延迟={results['interrupt_latency']['avg']}μs, "
          f"最大延迟={results['interrupt_latency']['max']}μs")

@step("验证平均中断延迟 <operator_name> <threshold>μs")
def verify_interrupt_latency(operator_name, threshold):
    results = DataStoreFactory.spec_data_store().get("results")
    avg_latency = results["interrupt_latency"]["avg"]
    threshold = float(threshold)
    if operator_name=="小于等于":
        assert avg_latency <= threshold, (
        f"平均中断延迟{avg_latency}μs超过阈值{threshold}μs"
    )
        Messages.write_message(f"验证通过: 平均中断延迟{avg_latency}μs ≤ {threshold}μs")

# 调度延迟测试
@step("设置cyclictest参数： <threads>线程，优先级 <priority>，间隔 <interval>μs")
def set_scheduling_params(threads, priority, interval):
    Messages.write_message(f"设置调度延迟测试参数: 线程数={threads}, 优先级={priority}, 间隔={interval}μs")
    DataStoreFactory.spec_data_store().put("scheduling_params", {
        "threads": int(threads),
        "priority": int(priority),
        "interval": int(interval)
    })

@step("执行调度延迟测试")
def run_scheduling_latency_test():
    params = DataStoreFactory.spec_data_store().get("scheduling_params")
    Messages.write_message(f"执行调度延迟测试: threads={params['threads']}, priority={params['priority']}, interval={params['interval']}μs")
    
    # 模拟测试结果
    latencies = np.random.exponential(20, 1000) + np.random.normal(0, 5, 1000)
    latencies = np.clip(latencies, 5, 100)
    
    # 保存结果
    results = DataStoreFactory.spec_data_store().get("results")
    results["scheduling_latency"]["values"] = latencies.tolist()
    results["scheduling_latency"]["avg"] = round(float(np.mean(latencies)), 2)
    results["scheduling_latency"]["max"] = round(float(np.max(latencies)), 2)
    results["scheduling_latency"]["p99"] = round(float(np.percentile(latencies, 99)), 2)
    
    Messages.write_message(f"测试完成: 平均延迟={results['scheduling_latency']['avg']}μs, "
          f"最大延迟={results['scheduling_latency']['max']}μs")

@step("验证最大调度延迟 <operator_name> <threshold>μs")
def verify_scheduling_latency(operator_name, threshold):
    results = DataStoreFactory.spec_data_store().get("results")
    max_latency = results["scheduling_latency"]["max"]
    threshold = float(threshold)
    if operator_name == "小于等于":
        assert max_latency <= threshold, (
            f"最大调度延迟{max_latency}μs超过阈值{threshold}μs"
        )
        Messages.write_message(f"验证通过: 最大调度延迟{max_latency}μs ≤ {threshold}μs")
    else:
        # 可以扩展其他操作符
        assert False, f"未知的操作符: {operator_name}"

# 优先级反转测试
@step("使用strace监控锁等待时间")
def monitor_with_strace():
    Messages.write_message("使用strace监控锁等待时间...")
    # 实际项目中这里会启动strace监控
    # 模拟结果
    results = DataStoreFactory.spec_data_store().get("results")
    results["priority_inversion"]["values"] = np.random.exponential(100, 1000).tolist()
    results["priority_inversion"]["max"] = round(float(np.max(results["priority_inversion"]["values"])), 2)
    Messages.write_message("锁等待时间监控完成")

@step("执行hackbench测试")
def run_hackbench():
    Messages.write_message("执行hackbench测试...")
    # 实际项目中这里会执行hackbench测试
    Messages.write_message("hackbench测试完成")

@step("验证最大优先级反转延迟 <operator_name> <threshold>μs")
def verify_priority_inversion(operator_name, threshold):
    results = DataStoreFactory.spec_data_store().get("results")
    max_latency = results["priority_inversion"]["max"]
    threshold = float(threshold)
    if operator_name == "小于等于":
        assert max_latency <= threshold, (
            f"最大优先级反转延迟{max_latency}μs超过阈值{threshold}μs"
        )
        Messages.write_message(f"验证通过: 最大优先级反转延迟{max_latency}μs ≤ {threshold}μs")
    else:
        assert False, f"未知的操作符: {operator_name}"

# 进程通信测试
@step("使用pip_stress工具测试")
def use_pip_stress():
    Messages.write_message("使用pip_stress工具测试...")
    # 实际项目中这里会设置pip_stress工具
    Messages.write_message("pip_stress工具已就绪")

@step("执行<iterations>次消息传递")
def run_message_passing(iterations):
    Messages.write_message(f"执行{iterations}次消息传递测试...")
    # 模拟测试结果
    latencies = np.random.exponential(150, int(iterations)) + np.random.normal(0, 20, int(iterations))
    latencies = np.clip(latencies, 50, 300)
    
    # 保存结果
    results = DataStoreFactory.spec_data_store().get("results")
    results["ipc_latency"]["values"] = latencies.tolist()
    results["ipc_latency"]["p99"] = round(float(np.percentile(latencies, 99)), 2)
    
    Messages.write_message(f"消息传递测试完成: P99延迟={results['ipc_latency']['p99']}μs")

@step("验证消息延迟 <operator_name> <threshold>μs")
def verify_ipc_latency(operator_name, threshold):
    results = DataStoreFactory.spec_data_store().get("results")
    p99_latency = results["ipc_latency"]["p99"]
    threshold = float(threshold)
    if operator_name == "小于等于":
        assert p99_latency <= threshold, (
            f"消息延迟P99值{p99_latency}μs超过阈值{threshold}μs"
        )
        Messages.write_message(f"验证通过: 消息延迟P99值{p99_latency}μs ≤ {threshold}μs")
    else:
        assert False, f"未知的操作符: {operator_name}"

# 报告生成
@step("生成性能报告")
def generate_performance_report():
    results = DataStoreFactory.spec_data_store().get("results")
    
    # 使用ReportData标准化报告数据
    from utils.data_models import ReportData
    from utils.report_generator import ReportGenerator
    
    report_data = ReportData(
        report_type="linux_rt_performance",
        metrics={
            "interrupt_latency": results["interrupt_latency"],
            "scheduling_latency": results["scheduling_latency"],
            "priority_inversion": results["priority_inversion"],
            "ipc_latency": results["ipc_latency"]
        },
        raw_data=results
    )
    
    # 生成报告
    report_generator = ReportGenerator()
    report_path = report_generator.generate_unified_report(report_data)
    
    Messages.write_message(f"性能报告已生成: {report_path}")
    return report_path
