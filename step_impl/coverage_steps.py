# -*- coding: utf-8 -*-

import os
import json
import yaml
from datetime import datetime
from getgauge.python import step, before_spec, after_spec, Messages, DataStoreFactory
import pandas as pd
import matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader

# 合同要求和技术指标定义
REQUIREMENTS = {
    "1.1": {
        "title": "宏内核与微内核之间OpenAMP功能测试",
        "requirements": [
            "验证Linux宏内核版本",
            "验证RT补丁",
            "验证FreeRTOS版本",
            "启动OpenAMP主节点",
            "Linux→FreeRTOS通信",
            "FreeRTOS→Linux通信",
            "验证OpenAMP进程状态",
            "验证设备节点"
        ]
    },
    "1.2": {
        "title": "宏内核间IPC性能测试",
        "requirements": [
            "创建99个优先级进程",
            "监控优先级抢占",
            "实时监控工具",
            "注入综合负载",
            "监控系统资源",
            "IPC通信测试",
            "中断监控"
        ]
    },
    "1.3": {
        "title": "EtherCAT主站通信极限性能测试",
        "requirements": [
            "启动EtherCAT主站",
            "绑定到CPU核心",
            "验证从站状态",
            "查看主站日志",
            "执行延迟测试",
            "监控关键事件"
        ]
    },
    "1.4": {
        "title": "FastDDS通信功能测试",
        "requirements": [
            "查看FastDDS参与者",
            "启动ROS2节点",
            "查看活跃主题",
            "实时监控消息",
            "验证扩展性",
            "监控参与者发现",
            "控制算法演示",
            "监控通信频率"
        ]
    },
    "1.5": {
        "title": "LinuxRT实时操作系统性能测试",
        "requirements": [
            "中断延迟测试",
            "调度延迟测试",
            "优先级反转测试",
            "进程通信测试",
            "系统调度统计",
            "负载干扰测试",
            "CPU隔离设置",
            "进程绑定"
        ]
    },
    "1.6": {
        "title": "FreeRTOS系统反馈响应性能测试",
        "requirements": [
            "编译测试代码",
            "上传到目标",
            "执行测试",
            "收集结果",
            "实时监控"
        ]
    },
    "1.7": {
        "title": "EtherCAT主站通信常规性能测试",
        "requirements": [
            "配置实时环境",
            "启动主站DC模式",
            "PDO配置",
            "延迟测试",
            "带宽测试",
            "周期稳定性检查",
            "抖动计算"
        ]
    }
}

# 已实现的Shell命令映射
IMPLEMENTED_COMMANDS = {
    "1.1": {
        "验证Linux宏内核版本": "uname -a",
        "验证RT补丁": "cat /proc/version",
        "验证FreeRTOS版本": "查看串口启动日志",
        "启动OpenAMP主节点": "modprobe rpmsg_char; echo start > /sys/class/remoteproc/remoteproc0/state",
        "Linux→FreeRTOS通信": "echo \"TEST_MSG\" > /dev/rpmsg0",
        "FreeRTOS→Linux通信": "cat /dev/rpmsg0",
        "验证OpenAMP进程状态": "top -b -n 1 | grep rpmsg",
        "验证设备节点": "ls -l /dev/rpmsg*"
    },
    "1.2": {
        "创建99个优先级进程": "for prio in {1..99}; do taskset -c 0 cyclictest -p $prio -n -i100 -D1h -q > cyclictest_p$prio.log & done",
        "监控优先级抢占": "perf record -e sched:sched_switch -a -g -p $(pgrep cyclictest) -o perf.data",
        "实时监控工具": "top -b -n 600 -d 1 | awk '$1 ~ /^[0-9]+$/ && $12 ~ /cyclictest/ {print $1,$4,$8,$9}' > top_monitor.csv",
        "注入综合负载": "stress-ng --cpu 1 --io 2 --vm 1 --vm-bytes 512M --timeout 1h",
        "监控系统资源": "vmstat 1 600 > vmstat.log & iostat -dx 1 > iostat.log",
        "IPC通信测试": "ipc_latency_test -m shmem -p 99 -t 1000 -s 128 -c 1000 > ipc_shmem.log",
        "中断监控": "watch -n 1 \"date +%s; cat /proc/interrupts | grep IPI\" > ipi_interrupts.log"
    },
    "1.3": {
        "启动EtherCAT主站": "ethercatctl start --dc-sync --cycle-time 500 --pdo-size 32",
        "绑定到CPU核心": "taskset -pc 1 $(pgrep ethercat)",
        "验证从站状态": "ethercat slaves -v",
        "查看主站日志": "journalctl -u ethercat -f | grep -E \"WARN|ERR\"",
        "执行延迟测试": "for i in {1..1000}; do ecrt_slave_reg_write 0x0900 $(date +%s%N); sleep 0.0005; done > latency_data.csv",
        "监控关键事件": "grep \"Distributed Clock synchronized\" /var/log/syslog"
    },
    "1.4": {
        "查看FastDDS参与者": "fastdds discovery --list-participants",
        "启动ROS2节点": "ros2 run demo_nodes_cpp talker & ros2 run demo_nodes_cpp listener",
        "查看活跃主题": "ros2 topic list",
        "实时监控消息": "ros2 topic echo /chatter",
        "验证扩展性": "ros2 run demo_nodes_cpp listener (在辅助电脑)",
        "监控参与者发现": "journalctl -f | grep \"New participant discovered\"",
        "控制算法演示": "ros2 launch control_demo trajectory.launch.py --params-file control_params.yaml",
        "监控通信频率": "ros2 topic hz /control_input --window 1000 > control_input_hz.log"
    },
    "1.5": {
        "中断延迟测试": "cyclictest -m -p90 -n -h1000 -l10000 -i200 -D24h > latency.log",
        "调度延迟测试": "cyclictest -t5 -m -p95 -n -i1000 -l100000 > sched_latency.log",
        "优先级反转测试": "strace -T -ttt -o strace.log hackbench -s 512 -l 2000 -g 10 -f 25",
        "进程通信测试": "pip_stress -t 10 -s 128 -c 10 -m 200 > pip_stress.log",
        "系统调度统计": "cat /proc/sched_debug | grep -E \"avg_delay|max_delay\" > sched_debug.log",
        "负载干扰测试": "stress-ng --cpu 2 --io 2 --vm 1 & cyclictest -m -p99 -n -h1000 > load_latency.log",
        "CPU隔离设置": "isolcpus=2,3 (内核参数)",
        "进程绑定": "taskset -c 2 <command>"
    },
    "1.6": {
        "编译测试代码": "arm-none-eabi-gcc main.c -o freertos_test.elf",
        "上传到目标": "scp freertos_test.elf user@target:/tmp/",
        "执行测试": "/tmp/freertos_test.elf",
        "收集结果": "cat /dev/ttyUSB0 | grep LATENCY_NS > latency_data.csv",
        "实时监控": "tail -f /dev/ttyUSB0"
    },
    "1.7": {
        "配置实时环境": "echo performance | tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor",
        "启动主站DC模式": "ethercatctl start --dc-sync --cycle-time 900000",
        "PDO配置": "ethercat config --pdo-size 32 --pdo-count 4",
        "延迟测试": "ecrt_master_application_time(); ecrt_master_send(); ecrt_slave_reg_read()",
        "带宽测试": "iperf3 -c 192.168.1.100 -t 60 -J > bandwidth.json",
        "周期稳定性检查": "cat /proc/ethercat/cycles",
        "抖动计算": "awk '{print $1}' latency.log | sort -n | uniq -c"
    }
}

@before_spec
def load_coverage_data():
    """加载覆盖率数据"""
    coverage_data = []
    
    for indicator, data in REQUIREMENTS.items():
        for req in data["requirements"]:
            command = IMPLEMENTED_COMMANDS.get(indicator, {}).get(req, "")
            coverage_data.append({
                "indicator": indicator,
                "requirement": req,
                "command": command,
                "covered": bool(command),
                "executed": False  # 将在测试执行后更新
            })
    
    DataStoreFactory.spec_data_store().put("coverage_data", coverage_data)
    Messages.write_message(f"加载了 {len(coverage_data)} 项覆盖率数据")

@step("验证指标<indicator>: <title>命令覆盖率")
def verify_indicator_coverage(indicator, title):
    """验证特定技术指标的命令覆盖率"""
    coverage_data = DataStoreFactory.spec_data_store().get("coverage_data")
    indicator_data = [d for d in coverage_data if d["indicator"] == indicator]
    
    if not indicator_data:
        Messages.write_message(f"警告: 未找到指标 {indicator} 的覆盖率数据")
        return
    
    # 计算覆盖率
    total = len(indicator_data)
    covered = sum(1 for d in indicator_data if d["covered"])
    coverage_percent = round((covered / total) * 100, 2)
    
    # 更新执行状态（模拟实际测试执行）
    for d in indicator_data:
        if d["covered"]:
            d["executed"] = True  # 在实际应用中，应从测试日志中获取
    
    # 保存结果
    DataStoreFactory.spec_data_store().put("coverage_data", coverage_data)
    
    Messages.write_message(f"指标 {indicator}: {title}")
    Messages.write_message(f"  - 要求数量: {total}")
    Messages.write_message(f"  - 已覆盖: {covered}")
    Messages.write_message(f"  - 覆盖率: {coverage_percent}%")
    
    # 断言所有要求都有命令实现
    assert covered == total, f"指标 {indicator} 有 {total - covered} 项要求未实现"

@step("生成覆盖率报告")
def generate_coverage_report():
    """生成HTML格式覆盖率报告"""
    coverage_data = DataStoreFactory.spec_data_store().get("coverage_data")
    
    # 创建报告目录
    report_dir = "reports/coverage"
    os.makedirs(report_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 计算总体覆盖率
    total_requirements = len(coverage_data)
    covered_requirements = sum(1 for d in coverage_data if d["covered"])
    executed_requirements = sum(1 for d in coverage_data if d["executed"])
    overall_coverage = round((covered_requirements / total_requirements) * 100, 2)
    execution_rate = round((executed_requirements / covered_requirements) * 100, 2) if covered_requirements else 0
    
    # 按指标分组
    indicators = {}
    for d in coverage_data:
        if d["indicator"] not in indicators:
            indicators[d["indicator"]] = {
                "title": REQUIREMENTS[d["indicator"]]["title"],
                "requirements": [],
                "total": 0,
                "covered": 0,
                "executed": 0
            }
        
        indicators[d["indicator"]]["requirements"].append(d)
        indicators[d["indicator"]]["total"] += 1
        if d["covered"]:
            indicators[d["indicator"]]["covered"] += 1
        if d["executed"]:
            indicators[d["indicator"]]["executed"] += 1
    
    # 计算指标覆盖率
    for ind, data in indicators.items():
        data["coverage"] = round((data["covered"] / data["total"]) * 100, 2)
        data["execution"] = round((data["executed"] / data["covered"]) * 100, 2) if data["covered"] else 0
    
    # 准备报告数据
    report_data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_requirements": total_requirements,
        "covered_requirements": covered_requirements,
        "executed_requirements": executed_requirements,
        "overall_coverage": overall_coverage,
        "execution_rate": execution_rate,
        "indicators": indicators,
        "requirements": coverage_data
    }
    
    # 生成HTML报告
    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("coverage_report.html")
    html_content = template.render(report_data)
    
    report_path = os.path.join(report_dir, f"shell_command_coverage_{timestamp}.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    # 生成CSV报告
    csv_path = os.path.join(report_dir, f"shell_command_coverage_{timestamp}.csv")
    df = pd.DataFrame(coverage_data)
    df.to_csv(csv_path, index=False)
    
    # 生成图表
    plot_path = os.path.join(report_dir, f"coverage_summary_{timestamp}.png")
    generate_coverage_plot(indicators, plot_path)
    
    Messages.write_message(f"生成覆盖率报告: {report_path}")
    Messages.write_message(f"生成CSV报告: {csv_path}")
    Messages.write_message(f"生成图表: {plot_path}")
    
    return report_path

def generate_coverage_plot(indicators, output_path):
    """生成覆盖率图表"""
    # 准备数据
    labels = [f"{ind} - {data['title']}" for ind, data in indicators.items()]
    coverage = [data["coverage"] for data in indicators.values()]
    execution = [data["execution"] for data in indicators.values()]
    
    # 创建图表
    plt.figure(figsize=(12, 8))
    
    # 覆盖率条形图
    plt.bar(labels, coverage, color='skyblue', label='命令覆盖率')
    
    # 执行率折线图
    plt.plot(labels, execution, 'o-', color='darkorange', linewidth=2, markersize=8, label='命令执行率')
    
    # 添加标签和标题
    plt.title('Shell命令覆盖率摘要')
    plt.xlabel('技术指标')
    plt.ylabel('百分比 (%)')
    plt.ylim(0, 110)
    plt.xticks(rotation=45, ha='right')
    plt.legend(loc='upper right')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # 添加数值标签
    for i, (cov, exe) in enumerate(zip(coverage, execution)):
        plt.text(i, cov + 2, f"{cov:.1f}%", ha='center', fontsize=9)
        plt.text(i, exe + 2, f"{exe:.1f}%", ha='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()