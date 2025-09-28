import os
import time
import json
import pandas as pd
import matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader, UndefinedError
import logging
from getgauge.python import Messages
from .data_models import ReportData
from .perfetto_trace_generator import PerfettoTraceGenerator

class ReportGenerator:
    def __init__(self, report_dir="reports"):
        self.report_dir = report_dir
        os.makedirs(report_dir, exist_ok=True)

    def generate_perfetto_trace(self, report_data: ReportData) -> str:
        """Generate Perfetto trace from test results"""
        trace_gen = PerfettoTraceGenerator(self.report_dir)
        
        # Convert test results to Perfetto format
        trace_gen.generate_from_test_results(report_data.raw_data)
        
        # Save trace
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        trace_path = trace_gen.save(f"perfetto_trace_{timestamp}.perfetto-trace")
        
        return trace_path

    def generate_unified_report(self, report_data: ReportData) -> str:
        """
        Unified report generation interface
        Supports coverage, IPC performance, and custom reports
        """
        # Use existing methods for known report types
        if report_data.report_type in ["coverage", "ipc_performance", "test"]:
            return self.generate_report(report_data.report_type, report_data.raw_data)
        elif report_data.report_type == "perfetto_trace":
            return self.generate_perfetto_trace(report_data)
        else:
            return self.generate_custom_report(report_data)
    
    def generate_custom_report(self, report_data: ReportData) -> str:
        """Generate custom report based on ReportData"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(self.report_dir, f"custom_{report_data.report_type}_report_{timestamp}.html")
        
        # 使用模板匹配报告类型或回退到通用模板
        template_name = f"{report_data.report_type}.html"
        if not os.path.exists(os.path.join("templates", template_name)):
            template_name = "test_report.html"
        
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template(template_name)
        
        # Create context with both structured data and raw_data
        context = {
            "data": report_data.to_dict(),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "report_type": report_data.report_type
        }
        # Merge raw_data keys directly into context
        if isinstance(report_data.raw_data, dict):
            context.update(report_data.raw_data)
        
        # Initialize logger
        logger = logging.getLogger(__name__)
        
        # Add default values for common variables
        context.setdefault('iterations', 1)
        
        try:
            html_content = template.render(**context)
        except UndefinedError as e:
            # Log missing variable and provide default
            logger.error(f"Missing template variable: {str(e)}")
            missing_var = str(e).split("'")[1]
            context.setdefault(missing_var, None)
            html_content = template.render(**context)
        
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        return report_file
    
    def generate_demo_report(self, report_type: str, data: dict) -> str:
        """Generate report for demo environment (non-Gauge)"""
        report_data = ReportData(
            report_type=report_type,
            metrics=data.get("metrics", {}),
            raw_data=data
        )
        return self.generate_unified_report(report_data)
    
    # Existing methods kept for compatibility
    def generate_test_report(self, test_name: str, results: list) -> str:
        """生成测试报告"""
        report_data = ReportData(
            report_type="test",
            metrics={},  # Empty metrics dictionary
            raw_data={"test_name": test_name, "results": results}
        )
        return self.generate_unified_report(report_data)
    
    def generate_report(self, report_type: str, data: dict) -> str:
        """统一报告生成方法 (兼容旧版)"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        template_map = {
            "coverage": "coverage_report.html",
            "ipc_performance": "ipc_performance.html",
            "test": "test_report.html"
        }
        
        if report_type not in template_map:
            raise ValueError(f"Unsupported report type: {report_type}")
            
        template_name = template_map[report_type]
        report_file = os.path.join(self.report_dir, f"{report_type}_report_{timestamp}.html")
        
        # 使用Jinja2模板生成报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template(template_name)
        
        html_content = template.render(
            data=data,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            report_type=report_type
        )
        
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        Messages.write_message(f"Generated {report_type} report: {report_file}")
        return report_file
    
    # Keep existing helper methods
    def _flatten_result(self, result: dict) -> dict:
        """展平结果字典用于表格展示"""
        flat = {}
        for key, value in result.items():
            if isinstance(value, dict):
                for subkey, subvalue in value.items():
                    flat[f"{key}_{subkey}"] = subvalue
            else:
                flat[key] = value
        return flat
    
    def _generate_result_chart(self, results: list, test_name: str, timestamp: str) -> str:
        """生成结果图表"""
        if not results:
            return ""
        
        # 提取所有指标
        metrics = set()
        for result in results:
            if "parsed" in result:
                metrics.update(result["parsed"].keys())
        
        # 为每个指标生成图表
        for metric in metrics:
            values = []
            for result in results:
                if "parsed" in result and metric in result["parsed"]:
                    values.append(result["parsed"][metric])
            
            if values:
                plt.figure()
                plt.plot(values, 'o-')
                plt.title(f"{test_name} - {metric}")
                plt.xlabel("Iteration")
                plt.ylabel(metric)
                plt.grid(True)
                
                chart_file = os.path.join(self.report_dir, f"{test_name}_{metric}_{timestamp}.png")
                plt.savefig(chart_file)
                plt.close()
        
        # 返回最后一个图表的路径（示例）
        return chart_file
