# -*- coding: utf-8 -*-
#!/bin/bash

# 检查必要工具
check_tool() {
    if ! command -v $1 &> /dev/null 2>&1; then
        echo "ERROR: $1 not installed!" >&2
        exit 127
    fi
}

check_tool cyclictest
check_tool hackbench
check_tool pip_stress
check_tool perf
check_tool stress-ng
check_tool timeout

# Create timestamped output directory
timestamp=$(date +%Y%m%d_%H%M%S)
output_dir="linux_rt_perf_$timestamp"
mkdir -p $output_dir

# 分步执行函数（全自动）
run_step() {
    local step_num=$1
    local total_steps=$2
    local description=$3
    local command=$4
    
    # 计算进度百分比
    local progress=$((step_num * 100 / total_steps))
    
    echo "====================================="
    echo "步骤 [$step_num/$total_steps] | ${progress}%"
    echo "开始: $description"
    echo "执行命令: ${command:0:60}..."  # 显示命令前60个字符
    
    # 执行命令并捕获输出
    local start_time=$(date +%s)
    eval "$command" > /dev/null 2>&1
    local status=$?
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    if [ $status -eq 0 ]; then
        echo "✔ 完成! 耗时: ${duration}秒"
    else
        echo "✘ 失败! 退出码: $status | 耗时: ${duration}秒"
        # 可选: 失败时退出脚本
        # exit $status
    fi
    echo "====================================="
    echo
}

# 定义总步骤数
TOTAL_STEPS=7

# 步骤1: 中断延迟测试
run_step 1 $TOTAL_STEPS "中断延迟测试" \
    "sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60 -q > $output_dir/latency.log"

# 步骤2: 调度延迟测试
run_step 2 $TOTAL_STEPS "调度延迟测试" \
    "sudo cyclictest -t5 -m -p95 -N -i1000 -l100000 > $output_dir/sched_latency.log"

# 步骤3: 优先级反转测试
run_priority_inversion_test() {
    # 运行优先级反转测试并实时监控延迟
    sudo cyclictest -m -p95 -D 30s -i 1000 -H 10000 -q > $output_dir/priority_inversion_latency.log &
    local stress_pid=$!
    sudo pip_stress --lock-test -i 1000 > $output_dir/priority_inversion.log
    kill $stress_pid
    
    # 提取关键指标
    MAX_INVERSION=$(grep "Max Latencies" $output_dir/priority_inversion_latency.log | awk '{print $3}')
    AVG_INVERSION=$(grep "Avg Latencies" $output_dir/priority_inversion_latency.log | awk '{print $3}')
    echo "最大优先级反转延迟: ${MAX_INVERSION}μs" | tee -a $output_dir/results.log
    echo "平均优先级反转延迟: ${AVG_INVERSION}μs" | tee -a $output_dir/results.log
}

run_step 3 $TOTAL_STEPS "优先级反转测试" \
    "run_priority_inversion_test"

# 步骤4: IPC消息延迟测试
run_ipc_test() {
    # 运行IPC测试并实时监控延迟
    sudo cyclictest -m -p95 -D 30s -i 1000 -H 10000 -q > $output_dir/ipc_latency.log &
    local stress_pid=$!
    sudo pip_stress -i 1000 > $output_dir/ipc.log
    kill $stress_pid
    
    # 提取关键指标
    MAX_IPC=$(grep "Max Latencies" $output_dir/ipc_latency.log | awk '{print $3}')
    AVG_IPC=$(grep "Avg Latencies" $output_dir/ipc_latency.log | awk '{print $3}')
    echo "最大IPC延迟: ${MAX_IPC}μs" | tee -a $output_dir/results.log
    echo "平均IPC延迟: ${AVG_IPC}μs" | tee -a $output_dir/results.log
}

run_step 4 $TOTAL_STEPS "IPC消息延迟测试" \
    "run_ipc_test"

# 步骤5: 收集系统信息
run_step 5 $TOTAL_STEPS "收集系统信息" \
    "uname -a > $output_dir/system_info.txt && cat /proc/version >> $output_dir/system_info.txt"

# 步骤6: 火焰图生成（安全增强版）
echo "====================================="
echo "步骤 6/$TOTAL_STEPS | 85%"
echo "开始: 火焰图生成"

# 记录开始时间
start_time_step6=$(date +%s)

# 验证关键参数
validate_params() {
    local param=$1
    local min=$2
    local max=$3
    if [[ $param -lt $min || $param -gt $max ]]; then
        echo "错误: 参数超出范围 ($min-$max)"
        return 1
    fi
    return 0
}

# 设置合理的默认值
FLAMEGRAPH_DIR="${FLAMEGRAPH_DIR:-$HOME/Documents/GitLab/FlameGraph}"
if [ ! -d "$FLAMEGRAPH_DIR" ]; then
    FLAMEGRAPH_DIR="$HOME/Document/GitLab/FlameGraph"
fi

if [ -d "$FLAMEGRAPH_DIR" ]; then
    STACKCOLLAPSE="$FLAMEGRAPH_DIR/stackcollapse-perf.pl"
    FLAMEGRAPH="$FLAMEGRAPH_DIR/flamegraph.pl"
    
    if [[ -f "$STACKCOLLAPSE" && -f "$FLAMEGRAPH" ]]; then
        # 动态选择CPU占用最高的进程
        CPU_PID=$(ps -eo pid,%cpu --sort=-%cpu | awk 'NR==2 && $2>5 {print $1}')
        
        if [ -n "$CPU_PID" ]; then
            echo "分析进程 PID: $CPU_PID (CPU占用最高)"
            
            # 使用临时文件避免管道阻塞
            PERF_DATA="$output_dir/perf.data"
            PERF_SCRIPT="$output_dir/perf.script"
            
            # 验证超时参数
            validate_params 40 1 300 || timeout=30
            validate_params 120 1 300 || timeout=60
            validate_params 60 1 180 || timeout=30
            
            # 第一步：受限的perf record
            timeout ${timeout:-40} sudo perf record -F 99 -g -p "$CPU_PID" -o "$PERF_DATA" -- sleep 30
            
            # 第二步：受限的perf script转储
            if [[ -s "$PERF_DATA" ]]; then
                timeout ${timeout:-120} sudo perf script -i "$PERF_DATA" > "$PERF_SCRIPT"
                
                # 第三步：分步处理避免管道阻塞
                if [[ -s "$PERF_SCRIPT" ]]; then
                    timeout ${timeout:-60} perl "$STACKCOLLAPSE" "$PERF_SCRIPT" \
                        | timeout ${timeout:-60} perl "$FLAMEGRAPH" \
                        > "$output_dir/cpu_flamegraph.svg" 2> "$output_dir/flamegraph.log"
                    
                    if [[ -s "$output_dir/cpu_flamegraph.svg" ]]; then
                        echo "✔ 火焰图生成成功"
                        # 清理临时文件
                        rm -f "$PERF_DATA" "$PERF_SCRIPT"
                    else
                        echo "⚠ 火焰图文件为空 (检查 $output_dir/flamegraph.log)"
                    fi
                else
                    echo "⚠ perf script 输出为空"
                fi
            else
                echo "⚠ perf record 未生成有效数据"
            fi
        else
            echo "⚠ 警告: 未找到CPU占用>5%的活跃进程，执行基准进程"
            timeout ${timeout:-60} sudo perf record -F 99 -g -- stress-ng --cpu 1 --timeout 30
            timeout ${timeout:-180} sudo perf script | perl "$STACKCOLLAPSE" | perl "$FLAMEGRAPH" > "$output_dir/baseline_flamegraph.svg"
        fi
    else
        echo "⚠ FlameGraph 脚本缺失: 在 $FLAMEGRAPH_DIR 中找不到必要的Perl脚本"
    fi
else
    echo "⚠ FlameGraph 目录不存在: $FLAMEGRAPH_DIR"
fi

# 计算并显示耗时
end_time_step6=$(date +%s)
duration_step6=$((end_time_step6 - start_time_step6))
echo "火焰图生成耗时: ${duration_step6}秒"
echo "====================================="

# 步骤7: 打包结果
run_step 7 $TOTAL_STEPS "打包测试结果" \
    "tar -czf $output_dir.tar.gz $output_dir"

# 最终输出
echo "=== 测试完成 ==="
echo "Results packaged: $output_dir.tar.gz"
echo "Metadata: {\"test\":\"linux_rt_perf\", \"iterations\":1000, \"duration\":600}"
