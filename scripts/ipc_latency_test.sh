#!/bin/bash
# 支持命令行参数的IPC延迟测试脚本
# 用法: sudo ./ipc_latency_test [选项]

# 默认值
MODE="shmem"          # 默认使用共享内存模式
PRIORITY=99           # 默认优先级
THREADS=1             # 默认线程数 (1个写入者)
SIZE=128              # 默认消息大小(字节)
ITERATIONS=1000       # 默认迭代次数
DURATION=0            # 默认持续时间(0表示不限制)
WRITER_CPU=0          # 默认写入者CPU
READER_CPU=1          # 默认读取者CPU
SHM_KEY=0x1234        # 共享内存键
LOG_DIR="./ipc_logs"  # 日志目录
STRESS_LOAD="--cpu 2 --io 1 --vm 1 --vm-bytes 512M"  # 系统负载参数

# 解析命令行参数
while [[ "$#" -gt 0 ]]; do
    case $1 in
        -m) MODE="$2"; shift ;;
        -p) PRIORITY="$2"; shift ;;
        -t) THREADS="$2"; shift ;;
        -s) SIZE="$2"; shift ;;
        -c) ITERATIONS="$2"; shift ;;
        -d) DURATION="$2"; shift ;;
        -w) WRITER_CPU="$2"; shift ;;
        -r) READER_CPU="$2"; shift ;;
        *) echo "未知参数: $1"; exit 1 ;;
    esac
    shift
done

# 验证环境
check_environment() {
    # 检查root权限
    [ "$EUID" -eq 0 ] || { echo -e "\033[31m错误: 请使用sudo运行\033[0m"; exit 1; }

    # 检查必需工具
    for cmd in cyclictest stress-ng dstat perf; do
        if ! command -v $cmd &> /dev/null; then
            echo -e "\033[31m错误: 未找到$cmd. 安装命令: sudo apt install rt-tests stress-ng dstat linux-tools-common\033[0m"
            exit 1
        fi
    done
    
    # 验证模式
    if [[ "$MODE" != "shmem" ]]; then
        echo -e "\033[33m警告: 不支持的模式 '$MODE', 使用默认的'shmem'\033[0m"
        MODE="shmem"
    fi
}

# 初始化共享内存
init_shared_memory() {
    echo -e "\033[34m[初始化] 创建共享内存 (键: $SHM_KEY, 大小: ${SIZE}K)\033[0m"
    dd if=/dev/zero of=/dev/shm/$SHM_KEY bs=${SIZE}K count=1 2>/dev/null || {
        echo -e "\033[31m错误: 创建共享内存失败\033[0m"
        exit 1
    }
}

# 清理函数
cleanup() {
    killall -9 cyclictest stress-ng dstat perf 2>/dev/null
    rm -f /dev/shm/$SHM_KEY
    echo -e "\033[33m[清理] 已停止所有测试进程并删除共享内存\033[0m"
}

# 启动测试进程
start_test_processes() {
    # 写入进程 (高优先级)
    writer_priority=$PRIORITY
    reader_priority=$((PRIORITY - 1))
    
    # 设置cyclictest参数
    common_params="-m -a -D$DURATION -h1000 -q"
    if [[ "$ITERATIONS" -gt 0 ]]; then
        common_params+=" -l$ITERATIONS"
    fi
    
    echo -e "\033[32m[配置] 使用$THREADS个线程, 优先级$writer_priority/$reader_priority, 大小${SIZE}字节, 迭代${ITERATIONS}次\033[0m"
    
    # 启动写入者
    taskset -c $WRITER_CPU cyclictest \
        -p $writer_priority $common_params \
        --shared-mem=$SHM_KEY > "$LOG_DIR/writer.log" &
    WRITER_PID=$!
    echo -e "\033[32m[进程] 写入者已启动 (PID:$WRITER_PID) 在CPU$WRITER_CPU\033[0m"

    # 启动读取者
    taskset -c $READER_CPU cyclictest \
        -p $reader_priority $common_params \
        --shared-mem=$SHM_KEY > "$LOG_DIR/reader.log" &
    READER_PID=$!
    echo -e "\033[32m[进程] 读取者已启动 (PID:$READER_PID) 在CPU$READER_CPU\033[0m"
}

# 注入系统负载
inject_load() {
    echo -e "\033[33m[负载] 注入系统压力: $STRESS_LOAD\033[0m"
    stress-ng $STRESS_LOAD > "$LOG_DIR/stress.log" &
    STRESS_PID=$!
}

# 启动监控
start_monitoring() {
    # 系统级监控
    dstat -tcmnd --disk-util --output "$LOG_DIR/dstat.csv" 1 >/dev/null &
    
    # 调度事件
    perf record -e sched:sched_switch -ag -o "$LOG_DIR/perf.data" &
    
    # IPI中断
    watch -n 1 "date +%s; cat /proc/interrupts | grep IPI" > "$LOG_DIR/ipi.log" &
    
    echo -e "\033[36m[监控] 系统监控工具已启动\033[0m"
}

# 生成报告
generate_report() {
    echo -e "\n\033[1;35m========== IPC延迟测试报告 ==========\033[0m"
    echo -e "模式: $MODE"
    echo -e "优先级: 写入者=$PRIORITY, 读取者=$((PRIORITY - 1))"
    echo -e "消息大小: $SIZE 字节"
    echo -e "迭代次数: $ITERATIONS"
    echo -e "持续时间: ${DURATION:-"无限"} 秒"
    echo -e "写入者CPU: $WRITER_CPU"
    echo -e "读取者CPU: $READER_CPU"
    
    # 提取延迟指标
    writer_p99=$(awk '/# 99th percentile latency/ {print $4}' "$LOG_DIR/writer.log" 2>/dev/null)
    reader_max=$(awk '/# Max Latencies/ {print $3}' "$LOG_DIR/reader.log" 2>/dev/null)
    
    echo -e "\n\033[1;34m延迟指标:\033[0m"
    echo -e "写入者P99延迟: ${writer_p99:-"N/A"} μs"
    echo -e "读取者最大延迟: ${reader_max:-"N/A"} μs"
    
    echo -e "\n\033[1;34m日志文件:\033[0m"
    echo -e "写入者日志: $LOG_DIR/writer.log"
    echo -e "读取者日志: $LOG_DIR/reader.log"
    echo -e "系统指标: $LOG_DIR/dstat.csv"
    echo -e "调度事件: $LOG_DIR/perf.data (使用'perf report'分析)"
}

# 主执行函数
main() {
    check_environment
    mkdir -p "$LOG_DIR"
    trap cleanup EXIT
    
    echo -e "\n\033[1;32m===== 开始IPC延迟测试 =====\033[0m"
    echo -e "开始时间: $(date)"
    
    init_shared_memory
    start_test_processes
    inject_load
    start_monitoring
    
    # 计算预期等待时间
    if [[ "$DURATION" -gt 0 ]]; then
        echo -e "\n\033[33m测试运行中 (约需${DURATION}秒)...\033[0m"
        sleep $DURATION
    elif [[ "$ITERATIONS" -gt 0 ]]; then
        estimated_time=$((ITERATIONS * 200 / 1000000))  # 基于200μs间隔估算
        echo -e "\n\033[33m测试运行中 (约需${estimated_time}秒)...\033[0m"
        wait $WRITER_PID $READER_PID
    else
        echo -e "\n\033[33m测试运行中 (按Ctrl+C停止)...\033[0m"
        wait
    fi
    
    generate_report
}

# 执行主函数
main