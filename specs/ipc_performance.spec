# 1.2 宏内核间IPC性能测试
Tags: ipc, performance, latency

测试目标
验证IPC满足以下指标：
- 具有IPC和共享内存的高速核间通信功能
- 支持99个进程抢占优先级
- IPC微系统级反馈响应指标 < 15μs

## 设置测试环境
Tags: ipc, setup, environment
* 创建99个不同优先级进程
* 绑定到CPU核心0
* 开启性能监控

## 验证进程抢占行为
Tags: process, priority, scheduling
* 启动perf监控进程调度
* 运行stress-ng注入系统负载
* 监控top输出确认优先级抢占

## 测试IPC通信性能
Tags: ipc, shared-memory, latency
* 执行共享内存IPC测试
* 运行1000次128字节消息传递
* 记录P99延迟值
* 验证P99延迟 "小于" 15us

## 生成IPC性能报告并保存数据
Tags: reporting, data-persistence
* 生成IPC性能报告
* 保存测试数据
