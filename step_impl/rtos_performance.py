# -*- coding: utf-8 -*-

from getgauge.python import step, Messages, DataStoreFactory
from connection.connection_manager import ConnectionManager
from command.command_executor import CommandExecutor
from pressure_test.pressure_manager import PressureManager
from utils.data_parser import DataParser
import time

# 共享测试上下文
conn_mgr = ConnectionManager()
cmd_executor = CommandExecutor(conn_mgr)
pressure_mgr = PressureManager(conn_mgr)
data_parser = DataParser()

# --------------------- 指标1.1: OpenAMP功能测试 ---------------------
@step("连接宏内核和微内核调试串口")
def connect_debug_ports():
    linux_port = "COM3"
    freertos_port = "COM4"
    baud_rate = 115200
    
    conn_mgr.connect_serial(linux_port, baud_rate)
    conn_mgr.connect_serial(freertos_port, baud_rate)
    Messages.write_message(f"已连接调试串口: {linux_port} 和 {freertos_port}")

@step("验证内核版本信息")
def verify_kernel_versions():
    # LinuxRT版本验证
    linux_result = cmd_executor.execute("uname -a")
    assert "Linux" in linux_result.output, "LinuxRT版本验证失败"
    
    # FreeRTOS版本验证
    freertos_result = cmd_executor.execute("version", target="freertos")
    assert "FreeRTOS" in freertos_result.output, "FreeRTOS版本验证失败"

@step("启动OpenAMP通信")
def start_openamp_communication():
    # Linux端启动OpenAMP
    cmd_executor.execute("modprobe rpmsg_char")
    cmd_executor.execute("echo start > /sys/class/remoteproc/remoteproc0/state")
    
    # 验证FreeRTOS端初始化
    result = cmd_executor.execute("check_openamp", target="freertos")
    assert "OpenAMP Initialized" in result.output, "OpenAMP初始化失败"

@step("执行双向通信测试")
def perform_bidirectional_communication():
    # Linux -> FreeRTOS
    cmd_executor.execute('echo "TEST_MSG_FROM_LINUX" > /dev/rpmsg0')
    result = cmd_executor.execute("read_message", target="freertos")
    assert "TEST_MSG_FROM_LINUX" in result.output, "Linux->FreeRTOS通信失败"
    
    # FreeRTOS -> Linux
    cmd_executor.execute("send_message TEST_MSG_FROM_FREERTOS", target="freertos")
    result = cmd_executor.execute("cat /dev/rpmsg0")
    assert "TEST_MSG_FROM_FREERTOS" in result.output, "FreeRTOS->Linux通信失败"

@step("验证OpenAMP进程状态")
def verify_openamp_process():
    result = cmd_executor.execute("ps aux | grep rpmsg")
    assert "rpmsg" in result.output, "OpenAMP进程未运行"
    
    result = cmd_executor.execute("ls /dev/rpmsg*")
    assert "/dev/rpmsg0" in result.output, "rpmsg设备节点不存在"

# --------------------- 指标1.2: IPC性能测试 ---------------------
@step("配置时间同步服务")
def configure_time_sync():
    cmd_executor.execute("sudo systemctl start ntpd")
    result = cmd_executor.execute("ntpq -p")
    assert "*" in result.output, "NTP时间同步失败"

@step("启动多优先级进程测试")
def start_priority_process_test():
    for prio in range(1, 100):
        cmd = f"taskset -c 0 cyclictest -p {prio} -n -i100 -D1h -q"
        cmd_executor.execute(cmd, background=True)
    Messages.write_message("已启动99个优先级进程")

@step("注入负载压力")
def inject_load_pressure():
    cmd_executor.execute("stress-ng --cpu 1 --io 2 --vm 1 --vm-bytes 512M --timeout 1h", background=True)
    cmd_executor.execute("vmstat 1 600", background=True)
    cmd_executor.execute("iostat -dx 1", background=True)

@step("执行IPC通信测试")
def perform_ipc_test():
    result = cmd_executor.execute("ipc_latency_test -m shmem -p 99 -t 1000 -s 128 -c 1000")
    DataStoreFactory.spec_data_store().put("ipc_results", result)

@step("生成IPC性能报告")
def generate_ipc_report():
    results = DataStoreFactory.spec_data_store().get("ipc_results")
    p99_latency = data_parser.extract_p99_latency(results.output)
    assert p99_latency < 15, f"IPC P99延迟超标: {p99_latency}us"
    
    # 生成图表和报告
    report_path = pressure_mgr.generate_test_report("ipc_performance", results)
    Messages.write_message(f"IPC性能报告已生成: {report_path}")

# --------------------- 指标1.5: LinuxRT实时性能测试 ---------------------
@step("执行中断延迟测试")
def perform_interrupt_latency_test():
    result = cmd_executor.execute("cyclictest -m -p90 -n -h1000 -i200 -D24h")
    DataStoreFactory.spec_data_store().put("interrupt_latency", result)
    
    avg_latency = data_parser.extract_avg_latency(result.output)
    assert avg_latency <= 150, f"平均中断延迟超标: {avg_latency}us"

@step("执行调度延迟测试")
def perform_scheduling_latency_test():
    result = cmd_executor.execute("cyclictest -t5 -m -p95 -n -i1000 -l100000")
    DataStoreFactory.spec_data_store().put("scheduling_latency", result)
    
    max_latency = data_parser.extract_max_latency(result.output)
    assert max_latency <= 50, f"最大调度延迟超标: {max_latency}us"

@step("执行优先级反转测试")
def perform_priority_inversion_test():
    result = cmd_executor.execute("strace -T -ttt -o strace.log hackbench -s 512 -l 2000 -g 10 -f 25")
    max_wait_time = data_parser.extract_max_wait_time(result.output)
    assert max_wait_time <= 150, f"优先级反转延迟超标: {max_wait_time}us"

@step("执行进程通信测试")
def perform_ipc_latency_test():
    result = cmd_executor.execute("pip_stress -t 10 -s 128 -c 10 -m 200")
    max_latency = data_parser.extract_max_latency(result.output)
    assert max_latency <= 200, f"进程通信延迟超标: {max_latency}us"

@step("生成实时性能报告")
def generate_realtime_performance_report():
    interrupt_data = DataStoreFactory.spec_data_store().get("interrupt_latency")
    scheduling_data = DataStoreFactory.spec_data_store().get("scheduling_latency")
    
    report_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "interrupt_latency": data_parser.parse_cyclictest(interrupt_data.output),
        "scheduling_latency": data_parser.parse_cyclictest(scheduling_data.output)
    }
    
    report_path = pressure_mgr.generate_report("linuxrt_performance", report_data)
    Messages.write_message(f"LinuxRT实时性能报告已生成: {report_path}")

# 其他指标#TODO#