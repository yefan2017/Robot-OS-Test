# -*- coding: utf-8 -*-

import os
import time
import json
import pandas as pd
import matplotlib.pyplot as plt
from getgauge.python import Messages, DataStoreFactory
from jinja2 import Environment, FileSystemLoader

class CoverageReporter:
    def __init__(self):
        self.report_dir = "reports/coverage"
        os.makedirs(self.report_dir, exist_ok=True)
    
    def generate_coverage_report(self, suite_name: str) -> str:
        """生成覆盖率报告"""
        results = DataStoreFactory.spec_data_store().get(f"{suite_name}_results")
        if not results:
            Messages.write_message(f"No results found for suite {suite_name}")
            return ""
        
        # 提取所有指标
        metrics = set()
        for iteration in results:
            for command_result in iteration:
                if "parsed" in command_result["result"]:
                    metrics.update(command_result["result"]["parsed"].keys())
        
        # 为每个指标计算统计信息
        metric_stats = {}
        for metric in metrics:
            values = []
            for iteration in results:
                for command_result in iteration:
                    parsed = command_result["result"].get("parsed", {})
                    if metric in parsed:
                        values.append(parsed[metric])
            
            if values:
                metric_stats[metric] = {
                    "min": min(values),
                    "max": max(values),
                    "mean": sum(values) / len(values),
                    "median": sorted(values)[len(values) // 2],
                    "stddev": np.std(values) if len(values) > 1 else 0
                }
        
        # 生成报告
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(self.report_dir, f"{suite_name}_coverage_{timestamp}.html")
        
        # 渲染HTML报告
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("coverage_report.html")
        
        html_content = template.render(
            suite_name=suite_name,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            iterations=len(results),
            metrics=metrics,
            metric_stats=metric_stats,
            results=results
        )
        
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # 生成图表
        self._generate_coverage_chart(metric_stats, suite_name, timestamp)
        
        Messages.write_message(f"Generated coverage report: {report_file}")
        return report_file
    
    def _generate_coverage_chart(self, metric_stats: dict, suite_name: str, timestamp: str):
        """生成覆盖率图表"""
        if not metric_stats:
            return
        
        plt.figure(figsize=(12, 8))
        
        metrics = list(metric_stats.keys())
        min_values = [stats["min"] for stats in metric_stats.values()]
        max_values = [stats["max"] for stats in metric_stats.values()]
        mean_values = [stats["mean"] for stats in metric_stats.values()]
        
        x = range(len(metrics))
        
        plt.bar(x, mean_values, width=0.6, label='平均值')
        plt.errorbar(x, mean_values, yerr=[np.array(mean_values)-np.array(min_values), 
                                          np.array(max_values)-np.array(mean_values)],
                     fmt='o', color='red', label='范围')
        
        plt.title(f"{suite_name} 测试指标覆盖")
        plt.xlabel("指标")
        plt.ylabel("值")
        plt.xticks(x, metrics, rotation=45)
        plt.legend()
        plt.grid(True, axis='y', linestyle='--', alpha=0.7)
        plt.tight_layout()
        
        chart_path = os.path.join(self.report_dir, f"{suite_name}_coverage_chart_{timestamp}.png")
        plt.savefig(chart_path, dpi=150)
        plt.close()
        
        Messages.write_message(f"Generated coverage chart: {chart_path}")