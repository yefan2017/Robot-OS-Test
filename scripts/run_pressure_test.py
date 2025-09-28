# run_pressure_test.py
import json
import time
from getgauge.python import Messages, DataStoreFactory
from connection.connection_manager import ConnectionManager
from command.parametrized_command import EnhancedParametrizedCommand
from pressure_test.pressure_manager import PressureManager
from utils.report_generator import ReportGenerator

def run_pressure_test(suite_name):
    # 初始化组件
    conn_mgr = ConnectionManager()
    param_cmd = EnhancedParametrizedCommand()
    pressure_mgr = PressureManager(conn_mgr)
    report_gen = ReportGenerator()
    
    # 加载命令定义
    param_cmd.load_command_definitions("tests/test_configs/test_commands.json")
    
    # 加载测试套件
    with open("tests/test_configs/pressure_suites.json", "r") as f:
        suites = json.load(f)
    
    suite_config = suites["suites"].get(suite_name)
    if not suite_config:
        Messages.write_message(f"Test suite '{suite_name}' not found")
        return
    
    # 确保连接
    if not conn_mgr.connect()[0]:
        Messages.write_message("Connection failed")
        return
    
    # 运行测试套件
    start_time = time.time()
    success = pressure_mgr.run_test_suite(suite_name, iterations=3, optimize=True)
    end_time = time.time()
    
    if not success:
        Messages.write_message(f"Failed to run test suite: {suite_name}")
        return
    
    # 生成报告
    results = DataStoreFactory.spec_data_store().get(f"{suite_name}_results")
    report_path = report_gen.generate_test_report(suite_name, results)
    
    Messages.write_message(f"Test suite '{suite_name}' completed in {end_time - start_time:.2f} seconds")
    Messages.write_message(f"Report generated: {report_path}")
    
    # 关闭连接
    conn_mgr.disconnect()

if __name__ == "__main__":
    run_pressure_test("linuxrt_pressure")