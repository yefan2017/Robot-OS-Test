# ARM A55嵌入式Linux实时性能优化方案

## 1. 针对ARM A55架构的优化脚本

### 1.1 ARM A55 CPU频率优化脚本 (`optimize_arm_a55_freq.sh`)

```bash
#!/bin/sh
# ARM A55嵌入式系统CPU频率优化脚本
# 针对Yocto/BusyBox嵌入式Linux环境

set -e

echo "=== ARM A55 CPU频率优化开始 ==="

# CPU核心配置
CPUS="0 1"  # 要优化的CPU核心
SYS_CPU_PATH="/sys/devices/system/cpu"

# 检查CPU核心是否存在
for cpu in $CPUS; do
    if [ ! -d "${SYS_CPU_PATH}/cpu${cpu}" ]; then
        echo "错误: CPU${cpu} 不存在"
        exit 1
    fi
done

# 1. 检查并设置CPU频率调节器
echo "设置CPU频率调节器为performance模式..."
for cpu in $CPUS; do
    GOV_PATH="${SYS_CPU_PATH}/cpu${cpu}/cpufreq/scaling_governor"
    if [ -f "$GOV_PATH" ]; then
        echo "performance" > "$GOV_PATH"
        echo "CPU${cpu}: 调节器设置为 $(cat $GOV_PATH)"
    else
        echo "警告: CPU${cpu} 无频率调节器支持"
    fi
done

# 2. 锁定CPU到最高频率
echo "锁定CPU到最高频率..."
for cpu in $CPUS; do
    # 获取可用频率列表
    AVAIL_FREQS_PATH="${SYS_CPU_PATH}/cpu${cpu}/cpufreq/scaling_available_frequencies"
    if [ -f "$AVAIL_FREQS_PATH" ]; then
        # 获取最高频率（列表中的最后一个）
        MAX_FREQ=$(cat "$AVAIL_FREQS_PATH" | tr ' ' '\n' | sort -nr | head -1)
        
        # 设置最小和最大频率
        MIN_FREQ_PATH="${SYS_CPU_PATH}/cpu${cpu}/cpufreq/scaling_min_freq"
        MAX_FREQ_PATH="${SYS_CPU_PATH}/cpu${cpu}/cpufreq/scaling_max_freq"
        
        if [ -f "$MIN_FREQ_PATH" ] && [ -f "$MAX_FREQ_PATH" ]; then
            echo "$MAX_FREQ" > "$MIN_FREQ_PATH"
            echo "$MAX_FREQ" > "$MAX_FREQ_PATH"
            echo "CPU${cpu}: 频率锁定为 ${MAX_FREQ} Hz"
        fi
    else
        echo "警告: CPU${cpu} 无可用频率信息"
    fi
done

# 3. 禁用CPU节能功能
echo "禁用CPU节能功能..."
for cpu in $CPUS; do
    # 尝试禁用CPU空闲状态
    for state in $(ls /sys/devices/system/cpu/cpu${cpu}/cpuidle/ 2>/dev/null | grep state); do
        DISABLE_PATH="/sys/devices/system/cpu/cpu${cpu}/cpuidle/${state}/disable"
        if [ -f "$DISABLE_PATH" ]; then
            echo "1" > "$DISABLE_PATH"
        fi
    done
done

# 4. 禁用CPU热调节
echo "禁用CPU热调节..."
if [ -d "/sys/class/thermal" ]; then
    for zone in $(ls /sys/class/thermal/ 2>/dev/null | grep thermal_zone); do
        MODE_PATH="/sys/class/thermal/${zone}/mode"
        if [ -f "$MODE_PATH" ]; then
            echo "disabled" > "$MODE_PATH" 2>/dev/null || true
        fi
    done
fi

echo "=== CPU频率优化完成 ==="
```

### 1.2 ARM A55系统实时优化脚本 (`optimize_arm_rt_system.sh`)

```bash
#!/bin/sh
# ARM A55嵌入式实时系统优化
# 针对PREEMPT_RT内核和BusyBox环境

set -e

echo "=== ARM A55实时系统优化开始 ==="

# 1. 检查PREEMPT_RT内核
echo "检查PREEMPT_RT内核..."
if uname -a | grep -q "PREEMPT RT"; then
    echo "✓ 检测到PREEMPT_RT实时内核"
else
    echo "⚠ 未检测到PREEMPT_RT内核，实时性可能受限"
fi

# 2. 设置实时内核参数
echo "设置实时内核参数..."
# 实时调度器参数
echo -1 > /proc/sys/kernel/sched_rt_runtime_us 2>/dev/null || true

# 提高时钟分辨率
echo 1000 > /proc/sys/kernel/hrtimer_granularity_ns 2>/dev/null || true

# 禁用NUMA平衡（如果支持）
echo 0 > /proc/sys/kernel/numa_balancing 2>/dev/null || true

# 3. CPU隔离和中断绑定
echo "配置CPU隔离和中断..."
# 隔离CPU 0,1用于实时任务
if [ -f /proc/cmdline ]; then
    if ! grep -q "isolcpus" /proc/cmdline; then
        echo "建议在内核参数中添加: isolcpus=0,1"
    fi
fi

# 尝试绑定中断到其他CPU
if [ -d "/proc/irq" ]; then
    for irq in /proc/irq/*/smp_affinity; do
        if [ -f "$irq" ]; then
            # 绑定到CPU 2-5 (十六进制掩码: 0x3C = 00111100)
            echo "3c" > "$irq" 2>/dev/null || true
        fi
    done
fi

# 4. 内存优化
echo "配置内存优化..."
# 禁用swap（如果存在）
swapoff -a 2>/dev/null || true

# 设置overcommit内存策略
echo 1 > /proc/sys/vm/overcommit_memory 2>/dev/null || true

# 5. 网络优化（如果使用网络）
echo "配置网络优化..."
# 提高网络缓冲区
echo 1048576 > /proc/sys/net/core/rmem_max 2>/dev/null || true
echo 1048576 > /proc/sys/net/core/wmem_max 2>/dev/null || true

# 6. 文件系统优化
echo "配置文件系统优化..."
# 使用noatime挂载选项（需要在fstab中设置）
mount -o remount,noatime / 2>/dev/null || true

# 7. 禁用透明大页（如果支持）
if [ -d "/sys/kernel/mm/transparent_hugepage" ]; then
    echo never > /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null || true
fi

echo "=== 系统优化完成 ==="
```

### 1.3 ARM A55专用cyclictest脚本 (`run_arm_cyclictest.sh`)

```bash
#!/bin/sh
# ARM A55专用cyclictest测试脚本
# 针对嵌入式环境优化

set -e

echo "=== ARM A55 cyclictest测试开始 ==="

# 测试参数配置
DURATION="10m"          # 测试持续时间
PRIORITY=99             # 实时优先级
INTERVAL=100           # 间隔(微秒)
AFFINITY="0,1"         # CPU亲和性
LOOPS=1000000          # 循环次数
HISTOGRAM_BUCKETS=1000 # 直方图桶数

# 输出文件
OUTPUT_FILE="/tmp/cyclictest_$(date +%Y%m%d_%H%M%S).log"

# 1. 检查cyclictest是否可用
if ! command -v cyclictest >/dev/null 2>&1; then
    echo "错误: cyclictest 未找到"
    echo "请安装rt-tests包或交叉编译cyclictest"
    exit 1
fi

# 2. 检查实时权限
if [ "$(id -u)" -ne 0 ]; then
    echo "警告: 非root用户运行，实时性可能受限"
    echo "尝试继续执行..."
fi

# 3. 显示当前CPU状态
echo "=== 当前CPU状态 ==="
for cpu in 0 1; do
    if [ -f "/sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_cur_freq" ]; then
        CUR_FREQ=$(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_cur_freq)
        GOV=$(cat /sys/devices/system/cpu/cpu${cpu}/cpufreq/scaling_governor 2>/dev/null || echo "unknown")
        echo "CPU${cpu}: ${CUR_FREQ} Hz, 调节器: ${GOV}"
    else
        echo "CPU${cpu}: 频率信息不可用"
    fi
done

# 4. 运行cyclictest
echo "=== 开始cyclictest测试 ==="
echo "参数: 持续时间=${DURATION}, 间隔=${INTERVAL}μs, 优先级=${PRIORITY}, 亲和性=${AFFINITY}"

# 构建cyclictest命令
CMD="cyclictest"
CMD="$CMD --duration=${DURATION}"
CMD="$CMD --interval=${INTERVAL}"
CMD="$CMD --priority=${PRIORITY}"
CMD="$CMD --affinity=${AFFINITY}"
CMD="$CMD --loops=${LOOPS}"
CMD="$CMD --histogram=${HISTOGRAM_BUCKETS}"
CMD="$CMD --quiet"
CMD="$CMD --mlockall"  # 锁定内存

# 添加taskset绑定（如果cyclictest不支持--affinity）
if ! cyclictest --help 2>&1 | grep -q affinity; then
    echo "使用taskset进行CPU绑定"
    CMD="taskset -c ${AFFINITY} $CMD"
fi

echo "执行命令: $CMD"
echo "输出文件: $OUTPUT_FILE"

# 执行测试
$CMD > "$OUTPUT_FILE" 2>&1 &

TEST_PID=$!
echo "测试进程PID: $TEST_PID"

# 5. 实时监控
echo "=== 实时监控 ==="
echo "时间戳,     CPU0频率, CPU1频率, 测试状态"

counter=0
while kill -0 $TEST_PID 2>/dev/null; do
    # 获取CPU频率
    FREQ0="N/A"
    FREQ1="N/A"
    
    if [ -f "/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq" ]; then
        FREQ0=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq)
        FREQ0=$((FREQ0 / 1000))  # 转换为MHz
    fi
    
    if [ -f "/sys/devices/system/cpu/cpu1/cpufreq/scaling_cur_freq" ]; then
        FREQ1=$(cat /sys/devices/system/cpu/cpu1/cpufreq/scaling_cur_freq)
        FREQ1=$((FREQ1 / 1000))  # 转换为MHz
    fi
    
    echo "$(date '+%H:%M:%S'), ${FREQ0}MHz, ${FREQ1}MHz, 运行中..."
    
    counter=$((counter + 1))
    if [ $counter -ge 60 ]; then  # 每60秒显示一次详细状态
        counter=0
        echo "=== 详细状态 ==="
        # 显示系统负载
        if command -v uptime >/dev/null 2>&1; then
            uptime
        fi
        # 显示中断统计
        if [ -f "/proc/interrupts" ]; then
            echo "中断统计:"
            head -5 /proc/interrupts
        fi
    fi
    
    sleep 1
done

# 6. 测试完成，分析结果
wait $TEST_PID
TEST_STATUS=$?

echo "=== 测试完成 ==="
echo "退出码: $TEST_STATUS"

# 分析结果
if [ -f "$OUTPUT_FILE" ]; then
    echo "=== 测试结果分析 ==="
    
    # 提取关键指标
    if grep -q "Max Latencies" "$OUTPUT_FILE"; then
        MAX_LATENCY=$(grep "Max Latencies" "$OUTPUT_FILE" | awk '{print $3}')
        AVG_LATENCY=$(grep "Avg Latencies" "$OUTPUT_FILE" | awk '{print $3}')
        MIN_LATENCY=$(grep "Min Latencies" "$OUTPUT_FILE" | awk '{print $3}')
        
        echo "最大延迟: ${MAX_LATENCY} μs"
        echo "平均延迟: ${AVG_LATENCY} μs" 
        echo "最小延迟: ${MIN_LATENCY} μs"
        
        # 合格性判断
        if [ "$MAX_LATENCY" -le 150 ]; then
            echo "✓ 中断延迟测试通过 (≤150μs)"
        else
            echo "✗ 中断延迟测试失败: ${MAX_LATENCY}μs > 150μs"
        fi
    fi
    
    # 显示直方图摘要
    if grep -q "Histogram" "$OUTPUT_FILE"; then
        echo "=== 延迟分布直方图 ==="
        grep -A 10 "Histogram" "$OUTPUT_FILE" | head -11
    fi
    
    echo "详细结果文件: $OUTPUT_FILE"
else
    echo "错误: 未找到输出文件"
fi

echo "=== cyclictest测试结束 ==="
```

## 2. CPU频率监控和状态检查脚本

### 2.1 CPU频率状态监控脚本 (`monitor_arm_cpu.sh`)

```bash
#!/bin/sh
# ARM A55 CPU频率和状态监控

echo "=== ARM A55 CPU状态监控 ==="

# 检查CPU数量
CPU_COUNT=$(ls -d /sys/devices/system/cpu/cpu[0-9]* 2>/dev/null | wc -l)
echo "系统CPU数量: $CPU_COUNT"

# 检查每个CPU的状态
for cpu in $(seq 0 $((CPU_COUNT - 1))); do
    CPU_PATH="/sys/devices/system/cpu/cpu${cpu}"
    
    echo "--- CPU ${cpu} 状态 ---"
    
    # 检查在线状态
    if [ -f "${CPU_PATH}/online" ]; then
        ONLINE=$(cat "${CPU_PATH}/online")
        echo "在线状态: $([ "$ONLINE" -eq 1 ] && echo "在线" || echo "离线")"
    else
        echo "在线状态: 始终在线"
    fi
    
    # 检查频率信息
    if [ -d "${CPU_PATH}/cpufreq" ]; then
        # 当前频率
        if [ -f "${CPU_PATH}/cpufreq/scaling_cur_freq" ]; then
            CUR_FREQ=$(cat "${CPU_PATH}/cpufreq/scaling_cur_freq")
            echo "当前频率: $((CUR_FREQ / 1000)) MHz"
        fi
        
        # 最小频率
        if [ -f "${CPU_PATH}/cpufreq/scaling_min_freq" ]; then
            MIN_FREQ=$(cat "${CPU_PATH}/cpufreq/scaling_min_freq")
            echo "最小频率: $((MIN_FREQ / 1000)) MHz"
        fi
        
        # 最大频率
        if [ -f "${CPU_PATH}/cpufreq/scaling_max_freq" ]; then
            MAX_FREQ=$(cat "${CPU_PATH}/cpufreq/scaling_max_freq")
            echo "最大频率: $((MAX_FREQ / 1000)) MHz"
        fi
        
        # 调节器
        if [ -f "${CPU_PATH}/cpufreq/scaling_governor" ]; then
            GOVERNOR=$(cat "${CPU_PATH}/cpufreq/scaling_governor")
            echo "频率调节器: $GOVERNOR"
        fi
        
        # 可用频率
        if [ -f "${CPU_PATH}/cpufreq/scaling_available_frequencies" ]; then
            AVAIL_FREQS=$(cat "${CPU_PATH}/cpufreq/scaling_available_frequencies")
            echo "可用频率: $AVAIL_FREQS"
        fi
    else
        echo "频率信息: 不可用"
    fi
    
    # 检查CPU负载（如果可用）
    if [ -f "/proc/stat" ]; then
        CPU_LOAD=$(grep "^cpu${cpu}" /proc/stat | awk '{usage=($2+$4)*100/($2+$4+$5)} END {printf "%.1f%%", usage}')
        echo "CPU负载: $CPU_LOAD"
    fi
    
    echo
done

# 检查温度（如果可用）
if [ -d "/sys/class/thermal" ]; then
    echo "=== 温度信息 ==="
    for zone in thermal_zone*; do
        if [ -f "/sys/class/thermal/${zone}/temp" ]; then
            TEMP=$(cat "/sys/class/thermal/${zone}/temp")
            TYPE=$(cat "/sys/class/thermal/${zone}/type" 2>/dev/null || echo "unknown")
            echo "${TYPE}: $((TEMP / 1000))°C"
        fi
    done
fi

# 检查当前中断分布
if [ -f "/proc/interrupts" ]; then
    echo "=== 中断分布摘要 ==="
    head -n 5 /proc/interrupts
fi
```

### 2.2 自动频率策略检测脚本 (`detect_cpu_policy.sh`)

```bash
#!/bin/sh
# 检测ARM A55 CPU频率策略和优化建议

echo "=== ARM A55 CPU频率策略检测 ==="

# 检测CPU架构
ARCH=$(uname -m)
echo "CPU架构: $ARCH"

# 检测内核版本和配置
KERNEL=$(uname -r)
echo "内核版本: $KERNEL"

# 检查PREEMPT_RT支持
if uname -a | grep -q "PREEMPT RT"; then
    echo "实时性: PREEMPT_RT实时内核 ✓"
else
    echo "实时性: 标准内核 ⚠"
fi

# 检查CPU频率驱动支持
echo "=== CPU频率驱动检测 ==="
if [ -d "/sys/devices/system/cpu/cpu0/cpufreq" ]; then
    echo "CPU频率驱动: 已加载"
    
    # 检查支持的调节器
    if [ -f "/sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors" ]; then
        GOVERNORS=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors)
        echo "可用调节器: $GOVERNORS"
        
        if echo "$GOVERNORS" | grep -q "performance"; then
            echo "性能模式: 支持 ✓"
        else
            echo "性能模式: 不支持 ⚠"
        fi
    fi
    
    # 检查当前调节器
    if [ -f "/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor" ]; then
        CURRENT_GOV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)
        echo "当前调节器: $CURRENT_GOV"
    fi
else
    echo "CPU频率驱动: 未加载或不可用"
fi

# 检查CPU空闲状态
echo "=== CPU空闲状态检测 ==="
if [ -d "/sys/devices/system/cpu/cpu0/cpuidle" ]; then
    echo "CPU空闲状态: 支持"
    for state in /sys/devices/system/cpu/cpu0/cpuidle/state*; do
        if [ -d "$state" ]; then
            STATE_NAME=$(basename "$state")
            if [ -f "$state/name" ]; then
                NAME=$(cat "$state/name")
                echo "  $STATE_NAME: $NAME"
            fi
        fi
    done
else
    echo "CPU空闲状态: 不支持或已禁用"
fi

# 生成优化建议
echo "=== 优化建议 ==="
if [ -f "/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor" ]; then
    CURRENT_GOV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)
    if [ "$CURRENT_GOV" != "performance" ]; then
        echo "1. 建议设置CPU频率调节器为performance模式"
        echo "   echo performance > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"
    else
        echo "1. CPU频率调节器已设置为performance模式 ✓"
    fi
else
    echo "1. 无法设置CPU频率调节器（驱动不可用）"
fi

if uname -a | grep -q "PREEMPT RT"; then
    echo "2. 已使用PREEMPT_RT实时内核 ✓"
else
    echo "2. 考虑使用PREEMPT_RT实时内核以获得更好实时性"
fi

echo "3. 建议隔离CPU 0,1用于实时任务（在内核参数添加isolcpus=0,1）"
echo "4. 考虑绑定中断到其他CPU核心"

echo "=== 检测完成 ==="
```

## 3. 完整优化测试流程

### 3.1 一键优化和测试脚本 (`full_arm_optimization.sh`)

```bash
#!/bin/sh
# ARM A55完整优化和测试流程

set -e

echo "=== ARM A55完整实时性能优化开始 ==="
echo "时间: $(date)"

# 创建输出目录
OUTPUT_DIR="/tmp/arm_optimization_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUTPUT_DIR"
echo "输出目录: $OUTPUT_DIR"

# 1. 记录初始状态
echo "=== 1. 记录初始系统状态 ==="
./monitor_arm_cpu.sh > "$OUTPUT_DIR/01_initial_status.log"
./detect_cpu_policy.sh > "$OUTPUT_DIR/02_initial_policy.log"

# 2. 执行CPU频率优化
echo "=== 2. 执行CPU频率优化 ===""
./optimize_arm_a55_freq.sh > "$OUTPUT_DIR/03_cpu_optimization.log" 2>&1

# 3. 执行系统优化
echo "=== 3. 执行系统实时优化 ==="
./optimize_arm_rt_system.sh > "$OUTPUT_DIR/04_system_optimization.log" 2>&1

# 4. 记录优化后状态
echo "=== 4. 记录优化后状态 ==="
./monitor_arm_cpu.sh > "$OUTPUT_DIR/05_optimized_status.log"

# 5. 运行cyclictest基准测试
echo "=== 5. 运行cyclictest基准测试 ==="
echo "测试将运行10分钟，请耐心等待..."
./run_arm_cyclictest.sh > "$OUTPUT_DIR/06_cyclictest_results.log" 2>&1

# 6. 生成测试报告
echo "=== 6. 生成优化报告 ==="
cat > "$OUTPUT_DIR/07_optimization_report.txt" << EOF
ARM A55实时性能优化报告
生成时间: $(date)
测试设备: $(uname -a)

优化项目:
1. CPU频率优化 - 锁定CPU0,1到最高频率
2. 系统实时优化 - 内核参数调优
3. CPU隔离和中断绑定
4. cyclictest基准测试

测试结果摘要:
EOF

# 提取测试结果
if [ -f "$OUTPUT_DIR/06_cyclictest_results.log" ]; then
    grep -E "(最大延迟|平均延迟|测试通过|测试失败)" "$OUTPUT_DIR/06_cyclictest_results.log" >> "$OUTPUT_DIR/07_optimization_report.txt"
fi

cat >> "$OUTPUT_DIR/07_optimization_report.txt" << EOF

详细日志文件:
- 初始状态: 01_initial_status.log
- 优化策略: 02_initial_policy.log  
- CPU优化: 03_cpu_optimization.log
- 系统优化: 04_system_optimization.log
- 优化后状态: 05_optimized_status.log
- 测试结果: 06_cyclictest_results.log

优化建议:
1. 监控系统温度，避免过热降频
2. 考虑在生产环境中持久化优化设置
3. 定期运行测试验证系统稳定性

EOF

echo "=== 优化完成 ==="
echo "报告文件: $OUTPUT_DIR/07_optimization_report.txt"
echo "所有日志文件保存在: $OUTPUT_DIR"

# 显示关键结果
echo "=== 关键测试结果 ==="
tail -20 "$OUTPUT_DIR/06_cyclictest_results.log" | grep -A 10 "测试结果分析" || true
```

## 4. 使用说明

### 4.1 快速开始
```bash
# 1. 给脚本执行权限
chmod +x *.sh

# 2. 运行完整优化测试
./full_arm_optimization.sh

# 3. 或者分步执行
./monitor_arm_cpu.sh                    # 检查当前状态
./detect_cpu_policy.sh                  # 检测频率策略  
./optimize_arm_a55_freq.sh              # 优化CPU频率
./optimize_arm_rt_system.sh             # 优化系统配置
./run_arm_cyclictest.sh                 # 运行性能测试
```

### 4.2 关键文件说明
- `optimize_arm_a55_freq.sh` - ARM A55专用CPU频率优化
- `optimize_arm_rt_system.sh` - 实时系统内核参数优化  
- `run_arm_cyclictest.sh` - 针对嵌入式环境的cyclictest测试
- `monitor_arm_cpu.sh` - CPU状态监控和频率检查
- `detect_cpu_policy.sh` - 频率策略检测和优化建议

### 4.3 预期优化效果
经过优化后，ARM A55系统的cyclictest延迟预期：
- **优化前**: 通常200-500μs
- **优化后目标**: ≤150μs

## 5 其他验证事项

### 5.1 调试验证记录

**CPU+RT补丁验证**：
```sh
root@nom-r001dp:~# cat /proc/cpuinfo | grep "processor"
processor         :0
processor         :1
processor         :2
processor         :3
processor         :4
processor         :5

root@nom-r001dp:~# cat /sys/devices/system/cpu/cpu0/power
auto

root@nom-r001dp:~# cat /proc/sys/kernel/sched_rt_runtime_us
950000
((-1)?)

root@nom-r001dp:~# cat /proc/sys/kernel/numa_balancing
0

root@nom-r001dp:~# cat /proc/cmdline
skip_initramfs noinitrd root=/dev/mmcblk0p27 rootfstype=ext4 rootwait rw init=/sbin/init highres=1 earlycon loglevel=4 nr_uarts=16 console=ttyS0,115200n8 fbcon=map:1 androidboot.mode=normal androidboot.selinux=permissive androidboot.debuggable=1 androidboot.serialno=1717313655433106 androidboot.dm_verity=disable psplash=false global_reset androidboot.slot_suffix=_a sdcard_burn=0 isolcpus=1,2,3,4 necro.supported_cpus=0xFF nohz_full=1,2,3,4 quiet loglevel=0

root@nom-r001dp:~# cat /proc/irq/33/smp_affinity
3f

root@nom-r001dp:~# swapoff --help

root@nom-r001dp:~# cat /proc/sys/vm/overcommit_memory
0
((1))

root@nom-r001dp:~# uname -a | grep PREEMPT_RT
root@nom-r001dp:~# dmesg | grep PREEMPT_RT

root@nom-r001dp:~# cat /sys/kernel/debug/sched_features | grep RT_RUNTIME_SHARE
GENTLE_FAIR_SLEEPERS START_DEBIT NO_NEXT_BUDDY LAST_BUDDY CACHE_HOT_BUDDY WAKEUP_PREEMPTION NO_HRTICK NO_DOUBLE_TICK NONTASK_CAPACITY TTWU_QUEUE NO_SIS_AVG_CPU SIS_PROP NO_WARN_DOUBLE_CLOCK RT_PUSH_IPI NO_RT_RUNTIME_SHARE NO_LB_MIN ATTACH_AGE_LOAD WA_IDLE WA_WEIGHT WA_BIAS UTIL_EST UTIL_EST_FASTUP ALT_PERIOD BASE_SLICE
```