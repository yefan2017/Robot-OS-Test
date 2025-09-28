# -*- coding: utf-8 -*-
#!/bin/bash

# 检查必要工具
check_tool() {
    if ! command -v $1 &> /dev/null 2>&1; then
        echo "ERROR: $1 not installed!" >&2
        exit 127
    fi
}

check_tool perf
check_tool stress-ng
check_tool timeout

# 步骤6: 火焰图生成（安全增强版）
echo "====================================="
echo "步骤 6/$TOTAL_STEPS | 85%"
echo "开始: 火焰图生成"

# 记录开始时间
start_time_step6=$(date +%s)

FLAMEGRAPH_DIR="$HOME/Document/Gitlab/FlameGraph"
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
            
            # 第一步：受限的perf record
            timeout 40 sudo perf record -F 99 -g -p "$CPU_PID" -o "$PERF_DATA" -- sleep 30
            
            # 第二步：受限的perf script转储
            if [[ -s "$PERF_DATA" ]]; then
                timeout 120 sudo perf script -i "$PERF_DATA" > "$PERF_SCRIPT"
                
                # 第三步：分步处理避免管道阻塞
                if [[ -s "$PERF_SCRIPT" ]]; then
                    timeout 60 perl "$STACKCOLLAPSE" "$PERF_SCRIPT" \
                        | timeout 60 perl "$FLAMEGRAPH" \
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
            timeout 60 sudo perf record -F 99 -g -- stress-ng --cpu 1 --timeout 30
            timeout 180 sudo perf script | perl "$STACKCOLLAPSE" | perl "$FLAMEGRAPH" > "$output_dir/baseline_flamegraph.svg"
        fi
    else
        echo "⚠ FlameGraph 脚本缺失"
    fi
else
    echo "⚠ FlameGraph 目录不存在"
fi

# 计算并显示耗时
end_time_step6=$(date +%s)
duration_step6=$((end_time_step6 - start_time_step6))
echo "火焰图生成耗时: ${duration_step6}秒"
echo "====================================="