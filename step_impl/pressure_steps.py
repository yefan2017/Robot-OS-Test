# -*- coding: utf-8 -*-

from getgauge.python import step, before_spec, after_spec
from pressure_test.pressure_manager import PressureManager

pressure_manager = PressureManager()

@before_spec
def setup_pressure_tests():
    # 加载命令定义
    pressure_manager.command_manager.load_command_definitions("config/test_commands.json")
    
    # 加载测试套件
    pressure_manager.load_test_suite("linuxrt_pressure", "config/pressure_suite.json")

@step("运行压力测试套件 <suite_name>")
def run_pressure_suite(suite_name: str):
    iterations = 3
    optimize = True
    success = pressure_manager.run_test_suite(suite_name, iterations, optimize)
    assert success, f"Failed to run test suite {suite_name}"

@step("生成覆盖率报告")
def generate_coverage_report():
    # 这里调用覆盖率报告生成器
    pass