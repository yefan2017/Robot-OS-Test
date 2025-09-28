# -*- coding: utf-8 -*-

import re
import json
import numpy as np
from typing import Dict, Any

class DataParser:
    def parse_output(self, command_id: str, output: str) -> Dict[str, Any]:
        """根据命令ID解析输出"""
        parser_map = {
            "cyclictest": self.parse_cyclictest,
            "stress": self.parse_stress,
            "iperf": self.parse_iperf,
            "ethercat": self.parse_ethercat,
            "openamp": self.parse_openamp,
            "fastdds": self.parse_fastdds,
            "linux_rt": self.parse_linux_rt
        }
        
        # 查找匹配的解析器
        for key, parser in parser_map.items():
            if key in command_id.lower():
                return parser(output)
        
        # 默认解析：返回原始输出的前500个字符
        return {"raw_output": output[:500]}
    
    def parse_cyclictest(self, output: str) -> Dict[str, Any]:
        """解析cyclictest输出"""
        results = {}
        latencies = []
        
        try:
            for line in output.splitlines():
                if line.startswith("T:") and "Latency" in line:
                    parts = line.split()
                    try:
                        latency = int(parts[3])
                        latencies.append(latency)
                    except (IndexError, ValueError):
                        continue
            
            if latencies:
                results["latencies"] = latencies
                results["min_latency"] = min(latencies)
                results["max_latency"] = max(latencies)
                results["avg_latency"] = sum(latencies) / len(latencies)
                results["p99_latency"] = np.percentile(latencies, 99)
            else:
                results["error"] = "No latency data found in cyclictest output"
                results["raw_sample"] = output[:500]
        except Exception as e:
            results["error"] = f"Cyclictest parsing failed: {str(e)}"
            results["raw_output"] = output[:500]
        
        return results
    
    def parse_stress(self, output: str) -> Dict[str, Any]:
        """解析stress-ng输出"""
        results = {}
        for line in output.splitlines():
            if "metrics" in line and "bogo" in line:
                parts = line.split()
                try:
                    results["bogo_ops"] = float(parts[-1])
                except (IndexError, ValueError):
                    continue
        return results
    
    def parse_iperf(self, output: str) -> Dict[str, Any]:
        """解析iperf3输出"""
        try:
            data = json.loads(output)
            return {
                "bandwidth": data["end"]["sum_received"]["bits_per_second"],
                "retransmits": data["end"]["sum_sent"]["retransmits"]
            }
        except:
            return {"raw_output": output[:500]}
    
    def parse_ethercat(self, output: str) -> Dict[str, Any]:
        """解析EtherCAT测试输出"""
        results = {}
        # 解析周期抖动
        jitters = []
        for line in output.splitlines():
            if "Cycle" in line and "jitter" in line:
                try:
                    jitter = float(line.split(":")[1].strip().split()[0])
                    jitters.append(jitter)
                except (IndexError, ValueError):
                    continue
        
        if jitters:
            results["jitters"] = jitters
            results["max_jitter"] = max(jitters)
            results["avg_jitter"] = sum(jitters) / len(jitters)
        
        return results
    
    def parse_openamp(self, output: str) -> Dict[str, Any]:
        """解析OpenAMP测试输出"""
        results = {}
        # 解析通信延迟
        latencies = []
        for line in output.splitlines():
            if "Latency" in line:
                try:
                    latency = float(line.split(":")[1].strip())
                    latencies.append(latency)
                except (IndexError, ValueError):
                    continue
        
        if latencies:
            results["latencies"] = latencies
            results["avg_latency"] = sum(latencies) / len(latencies)
        
        return results
    
    def parse_fastdds(self, output: str) -> Dict[str, Any]:
        """解析FastDDS测试输出"""
        results = {}
        # 解析消息延迟
        latencies = []
        for line in output.splitlines():
            if "Latency" in line and "ms" in line:
                try:
                    latency = float(line.split(":")[1].strip().split()[0])
                    latencies.append(latency)
                except (IndexError, ValueError):
                    continue
        
        if latencies:
            results["latencies"] = latencies
            results["avg_latency"] = sum(latencies) / len(latencies)
        
        return results

    def parse_linux_rt(self, output: str) -> Dict[str, Any]:
        """解析Linux RT性能测试输出"""
        results = {}
        try:
            # 尝试解析JSON格式的输出
            if output.strip().startswith("{"):
                data = json.loads(output)
                return data
            
            # 解析键值对格式的输出
            for line in output.splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    key = key.strip().lower().replace(" ", "_")
                    value = value.strip()
                    
                    # 尝试转换数值类型
                    try:
                        value = float(value) if "." in value else int(value)
                    except ValueError:
                        pass
                    
                    results[key] = value
        
        except Exception as e:
            results["error"] = f"解析失败: {str(e)}"
            results["raw_output"] = output[:500]
        
        return results
