# -*- coding: utf-8 -*-

import os
import argparse
from jinja2 import Environment, FileSystemLoader
import matplotlib as mpl
# 设置非交互式后端
mpl.use('Agg')  # 必须在导入pyplot之前设置
import matplotlib.pyplot as plt
# 设置全局字体为宋体
plt.rcParams['font.sans-serif'] = ['SimSun']  # Windows系统字体名
plt.rcParams['axes.unicode_minus'] = False   # 修复负号显示异常
from matplotlib.font_manager import fontManager
print("可用中文字体:", [f.name for f in fontManager.ttflist if 'Song' in f.name or '宋' in f.name])

import re
import time
import json
import subprocess
import logging
import tarfile
import zipfile
from pathlib import Path
from utils.data_parser import DataParser
from utils.report_generator import ReportGenerator

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from connection.connection_manager import ConnectionManager
from command.parametrized_command import EnhancedParametrizedCommand
from pressure_test.pressure_manager import PressureManager

class DemoRunner:
    def __init__(self, args=None):
        # Handle backward compatibility
        if args is None:
            args = type('Args', (), {
                'remote_shell': False,
                'wsl': False,
                'ssh': False,
                'target_ip': None,
                'target_user': None,
                'target_password': None
            })()
        self.args = args  # Store args for later use
        # Configure environment
        os.environ['DEMO_MODE'] = "false"  # Disable demo mode for real connections
        if args.remote_shell:
            if args.wsl:
                os.environ['use_wsl'] = "true"
                # Clear any SSH environment variables
                os.environ.pop('TARGET_IP', None)
                os.environ.pop('TARGET_USER', None)
                os.environ.pop('TARGET_PASSWORD', None)
            elif args.ssh:
                os.environ['use_ssh'] = "true"
                os.environ['TARGET_IP'] = args.target_ip or os.getenv("TARGET_IP")
                os.environ['TARGET_USER'] = args.target_user or os.getenv("TARGET_USER")
                os.environ['TARGET_PASSWORD'] = args.target_password or os.getenv("TARGET_PASSWORD")
                if args.target_port:
                    os.environ['TARGET_PORT'] = str(args.target_port)

        # Initialize connection manager
        self.conn_mgr = ConnectionManager()
        self.remote_home = None
        self._initialize_connection()

        # 初始化核心组件
        self.param_cmd = EnhancedParametrizedCommand(
            Path("templates")/"tool_configs"/"param_db.json"
        )
        self.load_command_definitions()
        self.pressure_mgr = PressureManager(self.conn_mgr)
        self.report_dir = Path("reports")/"demo"
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def _initialize_connection(self):
        """Initialize connection based on environment settings"""
        success, msg = self.conn_mgr.connect()
        if success:
            # Prioritize SSH if both flags are set
            if os.getenv("use_ssh"):
                self.remote_home = self._get_ssh_home()
                logger.info(f"SSH connection established: {self.remote_home}")
            elif os.getenv("use_wsl"):
                self.remote_home = self._detect_wsl_home()
                logger.info(f"WSL connection established: {self.remote_home}")
        else:
            logger.error(f"Connection failed: {msg}")

    def _get_ssh_home(self):
        """Get SSH home directory"""
        success, output = self.conn_mgr.send_command("echo $HOME")
        return output.strip() if success else "/home/user"

    def _detect_wsl_home(self):
        """动态检测WSL主目录"""
        try:
            result = subprocess.run(
                ['wsl', 'eval', 'echo $HOME'],
                capture_output=True, text=True, timeout=5
            )
            wsl_home = result.stdout.strip()
            if wsl_home:
                return wsl_home
        except Exception as e:
            logger.warning(f"WSL主目录检测失败: {str(e)}")

        #  fallback逻辑
        return f"/home/{os.getlogin()}"

    def run_all_tests(self):
        """运行所有映射的测试脚本"""
        logger.info("运行所有映射的测试脚本")
        test_map_path = Path("tests")/"test_configs"/"script_spec_map.json"

        try:
            with open(test_map_path, "r", encoding="utf-8") as f:
                test_map = json.load(f)

            for script, spec in test_map.items():
                logger.info(f"运行测试: {script} (对应规范: {spec})")
                self.run_script(script, spec)
        except Exception as e:
            logger.error(f"测试计划加载失败: {str(e)}")

    def run_script(self, script_name, spec_name):
        """运行单个测试脚本"""
        # Handle report-only mode
        if self.args.report_only:
            logger.info(f"报告模式: 仅处理本地结果 (跳过远程执行)")
            # Find all tar.gz files that might contain results for this test
            all_archives = list(self.report_dir.glob("*.tar.gz"))
            if not all_archives:
                logger.error(f"找不到结果文件: 请检查reports/demo目录是否有{script_name}的归档文件")
                return
            
            # Extract test type from script name (e.g., "linux_rt_perf" from "test_1.5_linux_rt_perf.sh")
            test_type = "_".join(script_name.split("_")[2:]).replace(".sh", "")
            
            # Filter archives that match the test type pattern (e.g., contain 'linux_rt_perf')
            archives = [f for f in all_archives if test_type in f.name]
            
            if not archives:
                logger.warning(f"找不到匹配测试类型 '{test_type}' 的结果文件，使用最新归档文件")
                archives = all_archives
            
            # Log found archives for debugging
            logger.info(f"找到 {len(archives)} 个可能的结果文件: {[f.name for f in archives]}")
            
            # Get the latest archive by modification time
            archives.sort(key=lambda f: f.stat().st_mtime, reverse=True)
            archive_path = archives[0]
            logger.info(f"使用结果文件: {archive_path.name} (最后修改时间)")
            self.process_linux_rt_results(archive_path, script_name)
            return

        if not self.remote_home:
            logger.error("Remote connection not available, skipping script execution")
            return

        try:
            # Get absolute path to local script
            local_script_path = Path("scripts") / script_name
            if not local_script_path.is_file():
                logger.error(f"Local script not found: {local_script_path}")
                return
                
            # Create dedicated directory for test scripts
            remote_dir = f"{self.remote_home}/test_scripts"
            remote_script = f"{remote_dir}/{script_name}"
            
            # Create remote directory
            success, output = self.conn_mgr.send_command(f"mkdir -p {remote_dir}")
            if not success:
                logger.error(f"Failed to create remote directory: {output}")
                return

            # Use the connection manager to transfer the script
            if not self.conn_mgr.transfer_file(str(local_script_path.absolute()), remote_script):
                logger.error(f"传输脚本 {script_name} 失败")
                return

            # Set execute permission explicitly
            chmod_cmd = f"chmod +x {remote_script}"
            success, output = self.conn_mgr.send_command(chmod_cmd)
            if not success:
                logger.error(f"设置执行权限失败: {output}")
                return

            # 获取预估执行时间（默认为300秒）
            estimated_time = 300
            try:
                config_path = Path("tests") / "test_configs" / "script_timeouts.json"
                with open(config_path, "r") as f:
                    timeouts = json.load(f)
                    estimated_time = timeouts.get(script_name, 300)
            except:
                pass
                
            # 执行脚本并获取输出（包括标准错误）
            output_file = Path(self.report_dir)/f"{script_name}_output.log"
            exec_cmd = f"cd {remote_dir} && ./{script_name} 2>&1"
            
            logger.info(f"开始执行 {script_name}，预估时间: {estimated_time}秒")
            start_time = time.time()
            success, output = self.conn_mgr.send_command(exec_cmd, timeout=estimated_time * 3)
            elapsed = time.time() - start_time
            logger.info(f"脚本执行完成，实际耗时: {elapsed:.2f}秒")
            
            if success:
                # 保存输出到文件
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output)
                logger.info(f"脚本 {script_name} 执行成功 (耗时: {elapsed:.2f}秒)")
                
                # Extract archive name from output (handle metadata)
                if "Results packaged" in output:
                    # Find the line containing the archive name
                    for line in output.splitlines():
                        if "Results packaged:" in line:
                            archive_name = line.split("Results packaged: ")[1].strip()
                            break
                    else:
                        archive_name = None
                    
                    if archive_name:
                        remote_archive = f"{remote_dir}/{archive_name}"
                        local_archive = Path(self.report_dir) / archive_name
                        
                        # Transfer and extract archive
                        if self.conn_mgr.get_file(remote_archive, str(local_archive)):
                            logger.info(f"成功下载结果文件: {archive_name}")
                            
                            # Extract and process results
                            self.process_linux_rt_results(local_archive, script_name)
                            # After processing results
                            perfetto_path = self.generate_perfetto_trace(results, script_name)
                            logger.info(f"Perfetto trace generated: {perfetto_path}")
                        else:
                            logger.error(f"下载结果文件失败: {archive_name}")
                    else:
                        logger.error("无法从输出中提取结果文件名")
                else:
                    logger.info(f"Would process results for {script_name} at {output_file}")
            else:
                if "timeout" in output.lower():
                    logger.error(f"脚本 {script_name} 执行超时 (已运行 {elapsed:.2f}秒)")
                else:
                    logger.error(f"脚本 {script_name} 执行失败: {output}")

        except Exception as e:
            logger.error(f"脚本执行异常: {str(e)}")
            
    def process_linux_rt_results(self, archive_path, script_name):
        """处理Linux RT性能测试结果"""
        try:
            # Extract archive
            extract_dir = archive_path.parent / archive_path.stem
            extract_dir.mkdir(exist_ok=True)
            
            # Handle different archive formats
            if archive_path.suffix == '.gz':
                logger.info(f"Extracting gzip archive: {archive_path}")
                with tarfile.open(archive_path, "r:gz") as tar:
                    tar.extractall(path=extract_dir)
            elif archive_path.suffix == '.zip':
                logger.info(f"Extracting zip archive: {archive_path}")
                import zipfile
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
            else:
                logger.error(f"Unsupported archive format: {archive_path.suffix}")
                return
            
            logger.info(f"结果文件已解压到: {extract_dir}")
            
            # Log extracted files for debugging
            extracted_files = list(extract_dir.rglob("*"))
            logger.info(f"解压后文件列表: {[f.name for f in extracted_files]}")
            
            # Process results using existing utilities
            from utils.data_parser import DataParser
            from utils.report_generator import ReportGenerator
            
            parser = DataParser()
            results = {}
            
            # Parse all log files in the directory
            log_files = list(extract_dir.rglob("*.log"))
            if not log_files:
                logger.warning(f"No log files found in: {extract_dir}")
                
            for log_file in log_files:
                logger.info(f"Processing log file: {log_file}")
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    # Use the new parser method directly
                    parsed = parser.parse_linux_rt(content)
                    results[log_file.name] = parsed
                    logger.debug(f"Parsed result: {json.dumps(parsed, indent=2)}")
                except Exception as e:
                    logger.error(f"处理日志文件 {log_file} 时出错: {str(e)}")
            
            # Check for flame graph
            flamegraph_path = None
            svg_files = list(extract_dir.rglob("*.svg"))
            if svg_files:
                # Copy the first SVG found to report directory
                source_svg = svg_files[0]
                dest_svg = self.report_dir / source_svg.name
                import shutil
                shutil.copy(str(source_svg), str(dest_svg))
                flamegraph_path = dest_svg.name
                logger.info(f"Flame graph saved: {dest_svg}")
            
            # Generate report
            report_gen = ReportGenerator()
            # Add default values for report generation
            report_data = {
                "raw_data": results,
                "script_name": script_name,
                "iterations": 1,  # Default value for iterations
                "flamegraph": flamegraph_path  # Add flame graph path
            }
            report_path = report_gen.generate_demo_report(
                "linux_rt_performance", 
                report_data
            )
            
            logger.info(f"Linux RT性能报告已生成: {report_path}")
            
        except Exception as e:
            logger.error(f"处理结果时出错: {str(e)}", exc_info=True)

    def generate_perfetto_trace(self, results, test_name):
        """Generate Perfetto trace from test results"""
        from utils.report_generator import ReportGenerator
        report_gen = ReportGenerator()
        
        report_data = ReportData(
            report_type="perfetto_trace",
            metrics={},
            raw_data=results
        )
        
        return report_gen.generate_unified_report(report_data)

    def run_demo(self):
        """运行完整演示流程"""
        logger.info("="*50)
        logger.info("开始WSL2 Ubuntu 20.04测试演示")
        logger.info("="*50)
        
        # 1. 加载命令定义
        self.load_command_definitions()
        
        # 2. 运行所有测试脚本
        self.run_all_tests()
        
        # 3. 生成报告
        self.generate_demo_report("all_tests")  # pylint: disable=no-member
        
        logger.info("="*50)
        logger.info("演示完成! 报告保存在 reports/demo 目录")
        logger.info("="*50)
    
    def load_command_definitions(self):
        """加载命令定义"""
        logger.info("\n步骤1: 加载命令定义")
        # Use the correct path to command definitions
        success = self.param_cmd.load_command_definitions(os.path.join("templates", "tool_configs", "test_commands.json"))
        if success:
            logger.info(f"成功加载 {len(self.param_cmd.command_templates)} 个命令模板")
            # 模拟参数优化结果
            self.simulate_optimization()
        else:
            logger.info("命令定义加载失败")
    
    def simulate_optimization(self):
        # 更新时保留原有数据结构
        for cmd, data in [
            ("cyclictest", {
                "optimized_params": {"threads":1, "priority":99, "interval":500, "iterations":5000, "affinity":0},
                "optimization_history": {"best_value":42.5, "iterations":20}
            }),
            ("stress_ng", {
                "optimized_params": {"workers":4, "method":"fft", "duration":30},
                "optimization_history": {"best_value":85.3, "iterations":15}
            })
        ]:
            current = self.param_cmd.db.get_command(cmd) or {}
            current.update(data)
            self.param_cmd.db.add_command(cmd, current)
    
    def load_test_suite(self, suite_name):
        """加载测试套件"""
        logger.info("\n步骤2: 加载测试套件")
        suite_path = os.path.join("tests", "test_configs", "pressure_suites.json")
        if os.path.exists(suite_path):
            with open(suite_path, "r", encoding="utf-8") as f:
                suites = json.load(f)
            
            if suite_name in suites.get("suites", {}):
                self.pressure_mgr.test_suites[suite_name] = suites["suites"][suite_name]
                logger.info(f"成功加载测试套件: {suite_name}")
                logger.info(json.dumps(suites["suites"][suite_name], indent=2))
                return True
        
        logger.info(f"测试套件 {suite_name} 未找到")
        return False
    
    def run_pressure_test(self, suite_name):
        """运行压力测试"""
        logger.info(f"\n步骤3: 运行压力测试套件 {suite_name}")
        
        test_mode = "real"
        test_results = []
        
        try:
            # 运行真实测试
            logger.info("尝试运行真实cyclictest...")
            if self.conn_mgr and os.getenv("use_wsl"):
                # 传输脚本
                if not self.conn_mgr.transfer_file(
                    "scripts/wsl_cyclictest.sh", 
                    f"{self.remote_home}/wsl_cyclictest.sh"
                ):
                    raise RuntimeError("Failed to transfer cyclictest script")
                
                # 设置执行权限
                success, output = self.conn_mgr.send_command(
                    f"chmod +x {self.remote_home}/wsl_cyclictest.sh"
                )
                if not success:
                    raise RuntimeError(f"Failed to set executable permissions: {output}")
                
                # 执行脚本
                success, output = self.conn_mgr.send_command(
                    f"cd {self.remote_home} && ./wsl_cyclictest.sh"
                )
                if not success:
                    raise RuntimeError(f"Failed to execute cyclictest: {output}")
                
                # 下载结果
                if not self.conn_mgr.get_file(
                    f"{self.remote_home}/latency.log", 
                    "latency.log"
                ):
                    raise RuntimeError("Failed to download results")
                
                with open("latency.log", 'r', encoding='utf-8') as f:
                    cyclictest_output = f.read()
            else:
                raise RuntimeError("WSL2连接不可用")
            
            # 提取延迟数据
            latency_match = re.search(r"Min:\s*(\d+)\s*Act:\s*(\d+)\s*Avg:\s*(\d+)\s*Max:\s*(\d+)", cyclictest_output)
            if not latency_match:
                raise ValueError("无法解析cyclictest输出")
                
            min_lat = int(latency_match.group(1))
            avg_lat = int(latency_match.group(3))
            max_lat = int(latency_match.group(4))
            
            test_results = [{
                "command": "sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60",
                "result": {
                    "status": "success",
                    "output": cyclictest_output,
                    "execution_time": 60.0,
                    "parsed": {
                        "min_latency": min_lat,
                        "avg_latency": avg_lat,
                        "max_latency": max_lat
                    }
                }
            }]
            
        except Exception as e:
            print(f"真实测试失败，使用模拟数据: {str(e)}")
            test_mode = "simulated"
            # 模拟测试结果
            test_results = [{
                "command": "sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60",
                "result": {
                    "status": "simulated",
                    "output": "T: 0 (100000) P:90 I:200 C:100000 Min:15 Act:40 Avg:42 Max:80\n",
                    "execution_time": 60.0,
                    "parsed": {
                        "min_latency": 15,
                        "avg_latency": 42,
                        "max_latency": 80
                    }
                }
            }]
            
        # 保存结果和测试模式
        iterations = 3
        all_results = [test_results for _ in range(iterations)]
        self.pressure_mgr.test_results = {
            f"{suite_name}_results": all_results,
            "test_mode": test_mode
        }
        
        logger.info(f"完成测试 ({test_mode}模式)")
        
    def run_linux_rt_performance(self):
        """运行Linux RT性能测试并收集结果"""
        if not self.conn_mgr or not os.getenv("use_wsl"):
            logger.info("WSL connection not available, skipping Linux RT performance test")
            return

        logger.info("\n步骤4: 运行Linux RT性能测试")
        script_name = "linux-rt-performance.sh"
        remote_script_path = f"{self.remote_home}/{script_name}"

        # 传输脚本
        if not self.conn_mgr.transfer_file(f"scripts/{script_name}", remote_script_path):
            logger.info(f"Failed to transfer script {script_name}")
            return

        # 设置可执行权限
        self.conn_mgr.send_command(f"chmod +x {remote_script_path}")

        # 执行脚本
        logger.info(f"执行脚本: {script_name}...")
        self.conn_mgr.send_command(f"cd {self.remote_home} && ./{script_name}")

        # 收集结果（压缩包）
        result_pattern = f"{self.remote_home}/linux_rt_results_*.tar.gz"
        local_result = "linux_rt_results.tar.gz"
        if not self.conn_mgr.get_file(result_pattern, local_result):
            logger.info("Failed to collect test results")
        else:
            logger.info(f"Linux RT test results saved to: {local_result}")
            
    def generate_test_report(self, suite_name):
        """生成测试结果报告"""
        results = self.pressure_mgr.test_results.get(f"{suite_name}_results", [])
        
        if not results:
            logger.info("没有测试结果可生成报告")
            return
        
        # 提取所有指标
        metrics = set()
        for iteration in results:
            for command_result in iteration:
                if "parsed" in command_result["result"]:
                    metrics.update(command_result["result"]["parsed"].keys())

        # 生成HTML报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("test_report.html")
        
        html_content = template.render(
            suite_name=suite_name,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            iterations=len(results),
            metrics=metrics,
            results=results,
            latency_chart=f"{suite_name}_latency_chart.png",  # 添加
            performance_chart=f"{suite_name}_bogo_ops_chart.png",  # 添加
            optimization_chart="optimization_improvement_chart.png",  # 添加
            coverage_chart="coverage_chart.png"  # 添加
        )
        
        report_file = os.path.join(self.report_dir, f"{suite_name}_test_report.html")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        logger.info(f"测试报告已生成: {report_file}")

        # 生成优化图表
        self.generate_test_charts(suite_name, results)
        
    
    def generate_linux_rt_report(self):
        """生成Linux RT性能报告"""
        # 模拟测试结果
        results = {
            "interrupt_latency": 120,
            "scheduling_latency": 45,
            "priority_inversion": 140,
            "ipc_latency": 180
        }
        
        # 检查是否通过
        thresholds = {
            "interrupt_latency": 150,
            "scheduling_latency": 50,
            "priority_inversion": 150,
            "ipc_latency": 200
        }
        
        status = {key: value <= thresholds[key] for key, value in results.items()}
        
        # 准备报告数据
        report_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            **results,
            **{f"{key}_pass": status[key] for key in results},
            "latency_chart": "linux_rt_latency_chart.png",
            "detailed_results": json.dumps(results, indent=2)
        }
        
        # 生成HTML报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("linux_rt_report.html")
        html_content = template.render(report_data)
        
        report_file = os.path.join(self.report_dir, "linux_rt_performance_report.html")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # 生成延迟图表
        self.generate_linux_rt_chart(results)
        
        logger.info(f"Linux RT性能报告已生成: {report_file}")
        return report_file
    
    def generate_linux_rt_chart(self, results):
        """生成Linux RT延迟图表"""
        metrics = list(results.keys())
        values = list(results.values())
        
        plt.figure(figsize=(10, 6))
        plt.bar(metrics, values, color=['skyblue', 'lightgreen', 'salmon', 'gold'])
        plt.title("Linux RT性能指标")
        plt.ylabel("延迟 (μs)")
        plt.grid(axis='y')
        
        # 添加阈值线
        thresholds = [150, 50, 150, 200]
        for i, val in enumerate(values):
            plt.plot([i-0.4, i+0.4], [thresholds[i], thresholds[i]], 'r--')
        
        chart_path = os.path.join(self.report_dir, "linux_rt_latency_chart.png")
        plt.savefig(chart_path, dpi=150)
        plt.close()
        logger.info(f"Linux RT延迟图表已生成: {chart_path}")

    def generate_test_charts(self, suite_name, results):
        """生成测试结果图表"""
        # 收集所有迭代的延迟数据
        min_latencies = []
        max_latencies = []
        avg_latencies = []
        bogo_ops = []
        
        for iteration in results:
            for command_result in iteration:
                parsed = command_result["result"].get("parsed", {})
                if "min_latency" in parsed:
                    min_latencies.append(parsed["min_latency"])
                if "max_latency" in parsed:
                    max_latencies.append(parsed["max_latency"])
                if "avg_latency" in parsed:
                    avg_latencies.append(parsed["avg_latency"])
                if "bogo_ops" in parsed:
                    bogo_ops.append(parsed["bogo_ops"])
        
        # 生成延迟图表
        if min_latencies and max_latencies and avg_latencies:
            plt.figure(figsize=(10, 6))
            iterations = range(1, len(min_latencies) + 1)
            plt.plot(iterations, min_latencies, 'g-', label='Min Latency')
            plt.plot(iterations, avg_latencies, 'b-', label='Avg Latency')
            plt.plot(iterations, max_latencies, 'r-', label='Max Latency')
            plt.title(f"{suite_name} - Latency over Iterations")
            plt.xlabel("Iteration")
            plt.ylabel("Latency (us)")
            plt.legend()
            plt.grid(True)
            
            chart_path = os.path.join(self.report_dir, f"{suite_name}_latency_chart.png")
            plt.savefig(chart_path, dpi=150)
            plt.close()
            logger.info(f"延迟图表已生成: {chart_path}")
        
        # 生成性能图表
        if bogo_ops:
            plt.figure(figsize=(10, 6))
            iterations = range(1, len(bogo_ops) + 1)
            plt.bar(iterations, bogo_ops, color='skyblue')
            plt.title(f"{suite_name} - Bogo Ops per Iteration")
            plt.xlabel("Iteration")
            plt.ylabel("Bogo Operations")
            plt.grid(axis='y')
            
            chart_path = os.path.join(self.report_dir, f"{suite_name}_bogo_ops_chart.png")
            plt.savefig(chart_path, dpi=150)
            plt.close()
            logger.info(f"性能图表已生成: {chart_path}")
    
    def generate_command_coverage_report(self):
        """生成命令覆盖率报告"""
        # 模拟覆盖率数据
        coverage_data = {
            "cyclictest": {
                "template": "cyclictest -t{threads} -p{priority} -i{interval} -l{iterations} -a{affinity}",
                "params_used": ["threads", "priority", "interval", "iterations", "affinity"],
                "params_available": ["threads", "priority", "interval", "iterations", "affinity", "histogram"],
                "coverage_percent": 83.3,
                "param_descriptions": {
                    "threads": "线程数量",
                    "priority": "线程优先级",
                    "interval": "间隔时间(us)",
                    "iterations": "迭代次数",
                    "affinity": "CPU亲和性",
                    "histogram": "延迟直方图"
                }
            },
            "stress_ng": {
                "template": "stress-ng --cpu {workers} --cpu-method {method} --timeout {duration} --metrics-brief",
                "params_used": ["workers", "method", "duration"],
                "params_available": ["workers", "method", "duration", "cpu-load", "metrics"],
                "coverage_percent": 60.0,
                "param_descriptions": {
                    "workers": "工作线程数",
                    "method": "压力测试方法",
                    "duration": "测试时长(秒)",
                    "cpu-load": "CPU负载百分比",
                    "metrics": "性能指标输出"
                }
            }
        }
    
        # 生成HTML报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("coverage_report.html")
    
        html_content = template.render(
            coverage_data=coverage_data,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            coverage_chart="coverage_chart.png"  # 添加覆盖率图表路径
        )
    
        report_file = os.path.join(self.report_dir, "command_coverage_report.html")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
    
        logger.info(f"命令覆盖率报告已生成: {report_file}")
    
        # 生成覆盖率图表
        commands = list(coverage_data.keys())
        coverage_values = [coverage_data[cmd]["coverage_percent"] for cmd in commands]
    
        plt.figure(figsize=(10, 6))
        plt.bar(commands, coverage_values, color=['skyblue', 'lightgreen'])
        plt.title("命令参数覆盖率")
        plt.xlabel("命令")
        plt.ylabel("覆盖率 (%)")
        plt.ylim(0, 100)
        plt.grid(axis='y')
    
        for i, cov_val in enumerate(coverage_values):
            plt.text(i, cov_val + 2, f"{cov_val}%", ha='center')
    
        chart_path = os.path.join(self.report_dir, "coverage_chart.png")
        plt.savefig(chart_path, dpi=150)
        plt.close()
        logger.info(f"覆盖率图表已生成: {chart_path}")
    
    def generate_optimization_report(self):
        """生成参数优化报告"""
        # 获取优化数据
        optimization_data = {}
        
        # cyclictest优化数据
        optimization_data["cyclictest"] = {
            "best_params": {
                "threads": 1,
                "priority": 99,
                "interval": 500,
                "iterations": 5000,
                "affinity": 0
            },
            "best_value": 42.5,
            "iterations": 20,
            "improvement": "延迟减少40%"
        }
        
        # stress_ng优化数据
        optimization_data["stress_ng"] = {
            "best_params": {
                "workers": 4,
                "method": "fft",
                "duration": 30
            },
            "best_value": 85.3,
            "iterations": 15,
            "improvement": "性能提升15%"
        }
        
        # 生成HTML报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("optimization_report.html")
        
        html_content = template.render(
            optimization_data=optimization_data,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            optimization_chart="optimization_improvement_chart.png"  # 添加优化图表路径
        )
        
        report_file = os.path.join(self.report_dir, "optimization_report.html")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        logger.info(f"参数优化报告已生成: {report_file}")
        
        # 生成优化图表
        self.generate_optimization_charts(optimization_data)
    
    def generate_optimization_charts(self, optimization_data):
        """生成参数优化图表"""
        # 性能提升图表
        commands = list(optimization_data.keys())
        improvements = [safe_convert_improvement(optimization_data[cmd]["improvement"]) 
                        for cmd in commands]
        
        plt.figure(figsize=(10, 6))
        plt.bar(commands, improvements, color=['skyblue', 'lightgreen'])
        plt.title("Performance Improvement from Optimization")
        plt.xlabel("Command")
        plt.ylabel("Improvement (%)")
        plt.grid(axis='y')
        
        for i, imp in enumerate(improvements):
            plt.text(i, imp + 2, f"+{imp}%", ha='center')
        
        chart_path = os.path.join(self.report_dir, "optimization_improvement_chart.png")
        plt.savefig(chart_path, dpi=150)
        plt.close()
        logger.info(f"优化改进图表已生成: {chart_path}")
    
    def generate_demo_report(self, suite_name):
        """生成完整的演示报告"""
        # 生成各个子报告
        self.generate_test_report(suite_name)  # pylint: disable=no-member
        self.generate_command_coverage_report()  # pylint: disable=no-member
        self.generate_optimization_report()  # pylint: disable=no-member
        
        # 生成综合报告
        self.generate_demo_summary()  # pylint: disable=no-member
    
    def generate_demo_summary(self):
        """生成综合演示报告"""
        # 创建综合报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("demo_summary.html")
        
        # 收集报告链接
        report_links = [
            {"name": "压力测试报告", "path": "wsl_pressure_test_report.html"},
            {"name": "命令覆盖率报告", "path": "command_coverage_report.html"},
            {"name": "参数优化报告", "path": "optimization_report.html"},
            {"name": "延迟图表", "path": "wsl_pressure_latency_chart.png"},
            {"name": "性能图表", "path": "wsl_pressure_bogo_ops_chart.png"},
            {"name": "覆盖率图表", "path": "coverage_chart.png"},
            {"name": "优化改进图表", "path": "optimization_improvement_chart.png"}
        ]
        
        html_content = template.render(
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            environment="WSL2 Ubuntu 20.04",
            test_suite="wsl_pressure",
            iterations=3,
            report_links=report_links
        )
        
        report_file = os.path.join(self.report_dir, "demo_summary.html")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        logger.info(f"综合演示报告已生成: {report_file}")
        logger.info(f"打开 {report_file} 查看完整结果")

def safe_convert_improvement(s):
    """安全提取百分比数值：'延迟减少40%' -> 40.0"""
    try:
        # 提取数字部分（包括小数点和负号）
        num_str = re.search(r'[-]?\d+\.?\d*', s.replace('%', '')).group()
        return float(num_str)
    except (TypeError, AttributeError):
        return 0.0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run system performance tests')
    # Connection type arguments (mutually exclusive)
    connection_group = parser.add_mutually_exclusive_group()
    connection_group.add_argument('--wsl', action='store_true', help='Use WSL connection')
    connection_group.add_argument('--ssh', action='store_true', help='Use SSH connection')
    
    # SSH-specific arguments
    parser.add_argument('--target-ip', help='Target IP for SSH connection')
    parser.add_argument('--target-user', help='Username for SSH connection')
    parser.add_argument('--target-password', help='Password for SSH connection')
    parser.add_argument('--target-port', type=int, help='Port for SSH connection')
    
    # Flag to indicate remote execution
    parser.add_argument('--remote-shell', action='store_true', help='Enable remote execution mode')
    
    # Test selection argument
    parser.add_argument('--test', type=str, help='Specify a single test script to run')
    
    # Report-only mode for local processing
    parser.add_argument('--report-only', action='store_true', 
                        help='Process existing results without remote execution')
    
    args = parser.parse_args()
    demo = DemoRunner(args)
    if args.test:
        # Run single test
        demo.run_script(args.test, "")
    else:
        demo.run_demo()
