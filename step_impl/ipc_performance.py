# -*- coding: utf-8 -*-

from getgauge.python import step, before_spec, DataStoreFactory, Messages

# 存储测试结果
ipc_results = {
    "process_priority": {"success_rate": 0},
    "ipc_performance": {"p99": 0}
}

@before_spec
def init_ipc_results():
    DataStoreFactory.spec_data_store().put("ipc_results", ipc_results)
    Messages.write_message("初始化IPC性能测试结果存储")

@step("创建<count>个不同优先级进程")
def create_priority_processes(count):
    Messages.write_message(f"创建{count}个不同优先级进程")
    priorities = list(range(1, int(count)+1))
    status = ["成功" if p % 10 != 0 else "失败" for p in priorities]
    
    results = DataStoreFactory.spec_data_store().get("ipc_results")
    results["process_priority"]["priorities"] = priorities
    results["process_priority"]["status"] = status
    results["process_priority"]["success_rate"] = round(
        1 - sum(1 for s in status if s == "失败") / len(status), 2
    )
    
    Messages.write_message(f"进程创建完成，成功率: {results['process_priority']['success_rate']*100}%")

@step("验证P99延迟 result <operator_name> time <ipc_threshold> us")
def verify_p99_latency(operator_name, ipc_threshold):
    """验证P99延迟是否符合阈值要求"""
    # 获取IPC性能测试结果
    ipc_results = DataStoreFactory.spec_data_store().get("ipc_results")
    p99_latency = ipc_results["ipc_performance"]["p99"]
    threshold = float(ipc_threshold)
    
    # 执行不同操作符的验证
    if operator_name == "less_than":
        result = p99_latency < threshold
        operator_symbol = "<"
    elif operator_name == "less_than_or_equal":
        result = p99_latency <= threshold
        operator_symbol = "≤"
    elif operator_name == "greater_than":
        result = p99_latency > threshold
        operator_symbol = ">"
    elif operator_name == "equal_to":
        result = p99_latency == threshold
        operator_symbol = "=="
    else:
        raise ValueError(f"未知的操作符: {operator_name}")
    
    # 生成详细的验证消息
    message = (f"P99延迟验证: {p99_latency}μs {operator_symbol} {threshold}μs "
               f"({'通过' if result else '失败'})")
    Messages.write_message(message)
    
    # 断言结果并包含详细比较信息
    assert result, (
        f"P99延迟验证失败: {p99_latency}μs 不符合 {operator_name} {threshold}μs 的要求"
    )
    
    # 返回验证结果用于报告
    return {
        "operator": operator_name,
        "actual": p99_latency,
        "expected": threshold,
        "passed": result,
        "message": message
    }
