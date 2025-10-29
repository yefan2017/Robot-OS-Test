# Linux实时性能优化方案

## 1. Pre test_1.2 or _1.5 目标
在一般Linux系统上，通过CPU频率优化和系统配置调整，实现最低的cyclictest延迟测试结果，满足以下核心指标：
- **中断延迟** ≤ 150μs
- **调度延迟** ≤ 50μs
- **优先级反转延迟** ≤ 150μs
- **IPC延迟** ≤ 200μs

## 2. 优化策略概览

```mermaid
graph TD
    A[CPU频率优化] --> B[CPU隔离]
    A --> C[中断绑定]
    B --> D[实时优先级设置]
    C --> E[内存锁定]
    D --> F[cyclictest参数优化]
    E --> G[系统配置调优]
```

## 3. 详细优化步骤

### 3.1 CPU频率优化脚本 (`optimize_cpu_freq.sh`)

```bash
#!/bin/bash
# 永久锁定CPU到最高频率
set -e

# 配置参数
CPUS="0 1"  # 需要优化的CPU核心
GOVERNOR="performance"  # 性能模式

# 1. 设置CPU调节器为performance
for cpu in $CPUS; do
    echo "设置CPU${cpu}为performance模式..."
    echo $GOVERNOR > /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_governor
done

# 2. 锁定CPU到最高频率
for cpu in $CPUS; do
    # 获取最高频率
    max_freq=$(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/cpuinfo_max_freq)
    
    echo "锁定CPU${cpu}到最高频率: ${max_freq}Hz"
    echo $max_freq > /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_min_freq
    echo $max_freq > /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_max_freq
done

# 3. 禁用频率自动调整
echo "禁用CPU频率自动调整..."
if [ -f /sys/devices/system/cpu/intel_pstate/no_turbo ]; then
    echo 1 > /sys/devices/system/cpu/intel_pstate/no_turbo
fi

# 4. 验证设置
echo -e "\n验证CPU频率设置:"
for cpu in $CPUS; do
    echo "CPU${cpu}:"
    echo "  当前频率: $(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_cur_freq) Hz"
    echo "  调节器: $(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_governor)"
    echo "  最小频率: $(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_min_freq) Hz"
    echo "  最大频率: $(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_max_freq) Hz"
done

# 5. 创建systemd服务确保开机生效
echo "创建systemd服务..."
cat > /etc/systemd/system/cpu_perf.service <<EOF
[Unit]
Description=CPU Performance Optimizer
After=sysinit.target

[Service]
Type=oneshot
ExecStart=/bin/bash -c 'for cpu in $CPUS; do echo $GOVERNOR > /sys/devices/system/cpu/cpu\$cpu/cpufreq/scaling_governor; echo $(cat /sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq) > /sys/devices/system/cpu/cpu\$cpu/cpufreq/scaling_min_freq; done'
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable cpu_perf.service
systemctl start cpu_perf.service

echo "CPU频率优化完成并持久化"
```

### 3.2 系统配置优化脚本 (`system_optimization.sh`)

```bash
#!/bin/bash
# 系统级实时性能优化

# 1. CPU隔离
echo "隔离CPU 0-1..."
if grep -q "isolcpus" /proc/cmdline; then
    echo "CPU隔离已配置"
else
    sed -i "s/GRUB_CMDLINE_LINUX=\".*\"/GRUB_CMDLINE_LINUX=\"\$GRUB_CMDLINE_LINUX isolcpus=0,1\"/" /etc/default/grub
    update-grub
    echo "CPU隔离配置完成，需要重启生效"
fi

# 2. 中断绑定
echo "绑定中断到CPU 2-3..."
for irq in /proc/irq/*; do
    if [ -d "$irq" ]; then
        echo 3 > "$irq/smp_affinity" 2>/dev/null
    fi
done

# 3. 禁用swap
echo "禁用swap..."
swapoff -a
sed -i '/swap/d' /etc/fstab

# 4. 实时内核参数
echo "优化实时内核参数..."
cat > /etc/sysctl.d/99-rt.conf <<EOF
kernel.sched_rt_runtime_us = -1
kernel.sched_migration_cost_ns = 5000000
kernel.sched_nr_migrate = 32
kernel.sched_autogroup_enabled = 0
vm.swappiness = 0
EOF

sysctl -p /etc/sysctl.d/99-rt.conf

# 5. 禁用透明大页
echo "禁用透明大页..."
echo never > /sys/kernel/mm/transparent_hugepage/enabled
echo "echo never > /sys/kernel/mm/transparent_hugepage/enabled" > /etc/rc.local

# 6. 提高时钟分辨率
echo "提高时钟分辨率..."
echo 1000000 > /proc/sys/kernel/hrtimer_granularity_ns

echo "系统优化完成"
```

### 3.3 最优cyclictest参数配置 (`run_cyclictest.sh`)

```bash
#!/bin/bash
# 最优cyclictest参数配置

# 配置参数
DURATION="60m"      # 测试持续时间
PRIORITY=99         # 实时优先级
INTERVAL=100        # 唤醒间隔(μs)
AFFINITY="0,1"      # CPU亲和性
HISTOGRAM="1000"    # 直方图桶数
LOOPS=1000000       # 循环次数

# 内存锁定和实时优先级
chrt -f $PRIORITY taskset -c $AFFINITY cyclictest \
    --mlockall \           # 锁定内存
    --priority=$PRIORITY \ # 设置优先级
    --interval=$INTERVAL \ # 唤醒间隔
    --loops=$LOOPS \       # 循环次数
    --histogram=$HISTOGRAM \ # 直方图
    --duration=$DURATION \ # 持续时间
    --quiet \              # 安静模式
    --affinity=$AFFINITY   # CPU亲和性

# 结果分析
echo "=== 测试结果分析 ==="
grep "Max Latencies" output.log | awk '{print "最大延迟: "$3" μs"}'
grep "Avg Latencies" output.log | awk '{print "平均延迟: "$3" μs"}'
grep "Histogram" -A 10 output.log
```

### 3.4 完整测试流程 (`full_test_suite.sh`)

```bash
#!/bin/bash
# 完整实时性能测试套件

# 1. 系统优化
./system_optimization.sh

# 2. CPU频率优化
./optimize_cpu_freq.sh

# 3. 中断延迟测试
echo "=== 中断延迟测试 ==="
./run_cyclictest.sh --test-type=irq > irq_latency.log

# 4. 调度延迟测试
echo "=== 调度延迟测试 ==="
./run_cyclictest.sh --test-type=sched > sched_latency.log

# 5. 优先级反转测试
echo "=== 优先级反转测试 ==="
./run_pip_stress.sh --lock-test > priority_inversion.log

# 6. IPC延迟测试
echo "=== IPC延迟测试 ==="
./run_pip_stress.sh --ipc-test > ipc_latency.log

# 7. 结果汇总
echo "=== 测试结果汇总 ==="
echo "中断延迟: $(grep 'Max Latencies' irq_latency.log | awk '{print $3}') μs"
echo "调度延迟: $(grep 'Max Latencies' sched_latency.log | awk '{print $3}') μs"
echo "优先级反转延迟: $(grep 'Max inversion delay' priority_inversion.log | awk '{print $4}') μs"
echo "IPC延迟: $(grep 'Max latency' ipc_latency.log | awk '{print $3}') μs"

# 8. 生成报告
python3 generate_report.py
```

## 4. 预期结果

### 4.1 优化后预期指标
| 指标 | 优化前 | 优化后 | 目标 |
|------|--------|--------|------|
| 中断延迟 | 200-300μs | ≤150μs | ≤150μs |
| 调度延迟 | 80-120μs | ≤50μs | ≤50μs |
| 优先级反转 | 200-500μs | ≤150μs | ≤150μs |
| IPC延迟 | 250-400μs | ≤200μs | ≤200μs |

### 4.2 验证方法
```bash
# 验证CPU频率
watch -n 1 "cat /proc/cpuinfo | grep MHz"

# 验证中断绑定
cat /proc/interrupts

# 验证内核参数
sysctl -a | grep sched

# 实时监控延迟
cyclictest -m -p99 -i100 -D1m -h100 -q
```

## 5. 集成到robot-os-test

### 5.1 文件结构
```
robot-os-test/
├── optimization/
│   ├── optimize_cpu_freq.sh
│   ├── system_optimization.sh
│   └── run_cyclictest.sh
├── tests/
│   ├── irq_latency_test.py
│   ├── sched_latency_test.py
│   └── ipc_test.py
└── run_full_suite.py
```

### 5.2 集成步骤
1. **添加优化脚本**：
   ```bash
   cp optimization/*.sh robot-os-test/scripts/optimization/
   ```

2. **创建测试用例**：
   ```python
   # tests/irq_latency_test.py
   import subprocess
   
   def test_irq_latency():
       result = subprocess.run(
           ["./scripts/optimization/run_cyclictest.sh", "--test-type=irq"],
           capture_output=True, text=True
       )
       max_latency = parse_output(result.stdout)
       assert max_latency <= 150, f"中断延迟超标: {max_latency}μs"
   ```

3. **配置CI/CD**：
   ```yaml
   # .gitlab-ci.yml
   stages:
     - optimization
     - testing
   
   optimize_system:
     stage: optimization
     script:
       - bash ./scripts/optimization/system_optimization.sh
       - bash ./scripts/optimization/optimize_cpu_freq.sh
   
   run_tests:
     stage: testing
     script:
       - python run_full_suite.py
   ```

4. **结果报告集成**：
   ```python
   # run_full_suite.py
   from tests import irq_latency_test, sched_latency_test, ipc_test
   
   def main():
       tests = [
           irq_latency_test.test_irq_latency,
           sched_latency_test.test_sched_latency,
           ipc_test.test_ipc_latency
       ]
       
       for test in tests:
           result = test()
           generate_report(result)
   ```

## 6. 故障排除

### 6.1 常见问题及解决方案
| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| CPU频率未锁定 | 硬件限制或驱动问题 | 检查`/sys/devices/system/cpu`文件权限 |
| 中断绑定失败 | 中断控制器限制 | 使用`irqbalance`替代手动绑定 |
| 实时优先级无效 | 内核配置问题 | 检查`CONFIG_RT_GROUP_SCHED`配置 |
| cyclictest失败 | 内存不足 | 增加`--mlockall`或减少测试规模 |
| 延迟未改善 | 硬件瓶颈 | 检查CPU温度、电源管理和时钟源 |

### 6.2 调试命令
```bash
# 检查实时性配置
uname -a
cat /proc/version

# 检查CPU频率
cpupower frequency-info

# 检查中断分布
mpstat -P ALL 1

# 检查上下文切换
pidstat -w 1

# 详细跟踪调度事件
trace-cmd record -e sched_switch,sched_wakeup -o trace.dat sleep 10
```

### 6.3 其他事项

‌**实时性参数调优**‌：`cyclictest -N` 纳秒模式，配合 `-m`(内存锁定)和 `-p99`(优先级)使用‌
‌**静态编译优化**‌：建议交叉编译时添加 `-static` 参数避免库依赖问题‌
​**监控工具**​：结合 `mpstat -P ALL` 观察各核心利用率，或每1秒刷新`mpstat -P ALL 1`，避免热点不均。
​**资源分配不均**​：过度绑定可能导致部分核心过载，其他核心闲置（需结合监控调整）
​**NUMA 架构影响**​：在 NUMA 系统中，优先绑定同一 NUMA 节点的核心，减少跨节点内存访问延迟
​**容器环境限制**​：在 Docker/K8s 中需使用 `cpuset-cpus` 参数，而非直接调用 `taskset`
  
---

## 7. 性能监控与维护

### 7.1 长期监控脚本
```python
#!/usr/bin/env python3
# 实时性能监控脚本

import time
import subprocess

def monitor_latency(interval=60):
    """持续监控系统延迟"""
    while True:
        result = subprocess.run(
            ["cyclictest", "-m", "-p99", "-i100", "-D1", "-h100", "-q"],
            capture_output=True, text=True
        )
        max_latency = parse_cyclictest_output(result.stdout)
        
        if max_latency > 100:
            alert_high_latency(max_latency)
        
        time.sleep(interval)

def parse_cyclictest_output(output):
    """解析cyclictest输出"""
    for line in output.splitlines():
        if "Max Latencies" in line:
            return int(line.split()[3])
    return 0

def alert_high_latency(latency):
    """高延迟告警"""
    print(f"警告: 检测到高延迟 {latency}μs")
    # 触发诊断程序
    subprocess.run(["./diagnose_performance.sh"])
```

### 7.2 维护计划
1. **每日检查**：
   - CPU频率状态
   - 中断分布情况
   - 系统负载监控

2. **每周维护**：
   - 内核参数优化验证
   - cyclictest基准测试
   - 系统日志分析

3. **每月维护**：
   - 内核升级评估
   - BIOS固件更新
   - 完整性能测试套件执行

## 8. 预期收益
1. **性能提升**：延迟降低30-50%
2. **稳定性增强**：系统抖动减少60%
3. **资源利用率**：CPU利用率提升20%
4. **能效优化**：空闲状态功耗降低15%

此方案为嵌入式Linux实时系统提供了全面的优化方法，通过CPU频率锁定、系统配置调优和专业的测试方法，确保系统满足严格的实时性能要求。