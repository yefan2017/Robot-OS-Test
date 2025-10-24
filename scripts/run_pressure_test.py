#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Progressive Pressure Test Runner
Executes pressure tests in progressive stages from zero to extreme pressure
"""

import json
import time
import argparse
import sys
import os
import gzip
from datetime import datetime
try:
    from getgauge.python import Messages, DataStoreFactory
except ImportError:
    # Fallback for when running outside Gauge context
    class Messages:
        @staticmethod
        def write_message(msg):
            print(f"[INFO] {msg}")
    
    class DataStoreFactory:
        class spec_data_store:
            @staticmethod
            def get(key):
                return None
            @staticmethod
            def put(key, value):
                pass

from connection.connection_manager import ConnectionManager
from command.parametrized_command import EnhancedParametrizedCommand
from pressure_test.pressure_manager import PressureManager

class ProgressivePressureRunner:
    def __init__(self):
        self.conn_mgr = ConnectionManager()
        self.param_cmd = EnhancedParametrizedCommand()
        self.pressure_mgr = PressureManager(self.conn_mgr)
        self.report_gen = ReportGenerator()
        self.progressive_suites = {}
        
    def load_progressive_suites(self, config_path="templates/tool_configs/progressive_pressure_suites.json"):
        """Load progressive pressure test suites"""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                self.progressive_suites = json.load(f)
            Messages.write_message(f"Loaded {len(self.progressive_suites)} progressive pressure suites")
            return True
        except Exception as e:
            Messages.write_message(f"Error loading progressive suites: {str(e)}")
            return False
    
    def run_progressive_pipeline(self, stages=None, iterations=3, optimize=False):
        """Run progressive pressure testing pipeline"""
        if not self.load_progressive_suites():
            return False
        
        # Determine which stages to run
        if stages is None:
            stages = list(self.progressive_suites.keys())
        
        all_results = {}
        
        # Ensure connection
        if not self.conn_mgr.connect()[0]:
            Messages.write_message("Connection failed")
            return False
        
        try:
            # Run each progressive stage
            for stage_name in stages:
                if stage_name not in self.progressive_suites:
                    Messages.write_message(f"Stage '{stage_name}' not found in progressive suites")
                    continue
                
                Messages.write_message(f"\n{'='*60}")
                Messages.write_message(f"Starting Progressive Stage: {stage_name}")
                Messages.write_message(f"Description: {self.progressive_suites[stage_name]['description']}")
                Messages.write_message(f"{'='*60}")
                
                # Run the stage
                stage_start_time = time.time()
                success = self.pressure_mgr.run_test_suite(stage_name, iterations=iterations, optimize=optimize)
                stage_end_time = time.time()
                
                if success:
                    # Collect results
                    results = DataStoreFactory.spec_data_store().get(f"{stage_name}_results")
                    all_results[stage_name] = {
                        "results": results,
                        "duration": stage_end_time - stage_start_time,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                    }
                    
                    Messages.write_message(f"✓ Stage '{stage_name}' completed in {stage_end_time - stage_start_time:.2f} seconds")
                else:
                    Messages.write_message(f"✗ Stage '{stage_name}' failed")
                    all_results[stage_name] = {"error": "Stage execution failed"}
            
            # Generate comprehensive progressive reports in multiple formats
            if all_results:
                # Generate JSONL.gz for Perfetto and flexible analysis
                jsonl_path = self.generate_progressive_report(all_results, format="jsonl.gz")
                
                # Generate JSON for easy parsing
                json_path = self.generate_progressive_report(all_results, format="json")
                
                # Generate Perfetto trace for timeline visualization
                perfetto_path = self.generate_perfetto_trace(all_results)
                
                Messages.write_message(f"✓ Progressive pressure testing completed")
                if jsonl_path:
                    Messages.write_message(f"✓ JSONL.gz report: {jsonl_path}")
                if json_path:
                    Messages.write_message(f"✓ JSON report: {json_path}")
                if perfetto_path:
                    Messages.write_message(f"✓ Perfetto trace: {perfetto_path}")
                
                return True
            else:
                Messages.write_message("✗ No successful stages completed")
                return False
                
        finally:
            # Close connection
            self.conn_mgr.disconnect()
    
    def run_single_stage(self, stage_name, iterations=3, optimize=False):
        """Run a single progressive pressure stage"""
        if not self.load_progressive_suites():
            return False
        
        if stage_name not in self.progressive_suites:
            Messages.write_message(f"Stage '{stage_name}' not found in progressive suites")
            return False
        
        # Ensure connection
        if not self.conn_mgr.connect()[0]:
            Messages.write_message("Connection failed")
            return False
        
        try:
            Messages.write_message(f"\n{'='*60}")
            Messages.write_message(f"Running Single Stage: {stage_name}")
            Messages.write_message(f"Description: {self.progressive_suites[stage_name]['description']}")
            Messages.write_message(f"{'='*60}")
            
            # Run the stage
            start_time = time.time()
            success = self.pressure_mgr.run_test_suite(stage_name, iterations=iterations, optimize=optimize)
            end_time = time.time()
            
            if success:
                # Generate JSON report for the single stage
                results = DataStoreFactory.spec_data_store().get(f"{stage_name}_results")
                stage_data = {
                    "results": results,
                    "duration": end_time - start_time,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                all_results = {stage_name: stage_data}
                json_path = self.generate_progressive_report(all_results, format="json")
                
                Messages.write_message(f"✓ Stage '{stage_name}' completed in {end_time - start_time:.2f} seconds")
                if json_path:
                    Messages.write_message(f"✓ JSON report generated: {json_path}")
                return True
            else:
                Messages.write_message(f"✗ Stage '{stage_name}' failed")
                return False
                
        finally:
            # Close connection
            self.conn_mgr.disconnect()
    
    def generate_progressive_report(self, all_results, format="jsonl.gz"):
        """Generate comprehensive progressive pressure test report in JSON/JSONL.gz format"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create reports directory if it doesn't exist
        os.makedirs("reports", exist_ok=True)
        
        if format == "jsonl.gz":
            report_file = f"reports/progressive_pressure_report_{timestamp}.jsonl.gz"
            return self._generate_jsonl_gz_report(all_results, report_file, timestamp)
        elif format == "json":
            report_file = f"reports/progressive_pressure_report_{timestamp}.json"
            return self._generate_json_report(all_results, report_file, timestamp)
        else:
            Messages.write_message(f"Unsupported format: {format}")
            return None
    
    def _generate_jsonl_gz_report(self, all_results, report_file, timestamp):
        """Generate JSONL.gz report for Perfetto analysis"""
        try:
            with gzip.open(report_file, 'wt', encoding='utf-8') as f:
                # Write metadata as first line
                metadata = {
                    "type": "progressive_pressure_test_metadata",
                    "timestamp": timestamp,
                    "generated_at": datetime.now().isoformat(),
                    "total_stages": len(all_results),
                    "format": "jsonl",
                    "version": "1.0"
                }
                f.write(json.dumps(metadata) + '\n')
                
                # Write each stage's results as separate JSON lines
                for stage_name, stage_data in all_results.items():
                    stage_record = {
                        "type": "pressure_test_stage",
                        "stage_name": stage_name,
                        "timestamp": stage_data.get("timestamp", ""),
                        "duration": stage_data.get("duration", 0),
                        "status": "success" if "error" not in stage_data else "error"
                    }
                    
                    if "error" in stage_data:
                        stage_record["error"] = stage_data["error"]
                    else:
                        stage_record["iterations"] = len(stage_data.get("results", []))
                        stage_record["results"] = stage_data.get("results", [])
                    
                    f.write(json.dumps(stage_record) + '\n')
            
            Messages.write_message(f"✓ Generated JSONL.gz report: {report_file}")
            Messages.write_message(f"  - Compatible with Perfetto analysis")
            Messages.write_message(f"  - Can be loaded into Jupyter notebooks")
            Messages.write_message(f"  - Suitable for markdown report generation")
            return report_file
            
        except Exception as e:
            Messages.write_message(f"Error generating JSONL.gz report: {str(e)}")
            return None
    
    def _generate_json_report(self, all_results, report_file, timestamp):
        """Generate JSON report for flexible data processing"""
        try:
            report_data = {
                "metadata": {
                    "type": "progressive_pressure_test",
                    "timestamp": timestamp,
                    "generated_at": datetime.now().isoformat(),
                    "total_stages": len(all_results),
                    "format": "json",
                    "version": "1.0"
                },
                "stages": {}
            }
            
            for stage_name, stage_data in all_results.items():
                report_data["stages"][stage_name] = {
                    "timestamp": stage_data.get("timestamp", ""),
                    "duration": stage_data.get("duration", 0),
                    "status": "success" if "error" not in stage_data else "error"
                }
                
                if "error" in stage_data:
                    report_data["stages"][stage_name]["error"] = stage_data["error"]
                else:
                    report_data["stages"][stage_name]["iterations"] = len(stage_data.get("results", []))
                    report_data["stages"][stage_name]["results"] = stage_data.get("results", [])
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            Messages.write_message(f"✓ Generated JSON report: {report_file}")
            Messages.write_message(f"  - Easy to parse and analyze")
            Messages.write_message(f"  - Compatible with various tools")
            return report_file
            
        except Exception as e:
            Messages.write_message(f"Error generating JSON report: {str(e)}")
            return None
    
    def generate_perfetto_trace(self, all_results):
        """Generate Perfetto trace from pressure test results"""
        try:
            from utils.perfetto_trace_generator import PerfettoTraceGenerator
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            trace_file = f"reports/pressure_test_trace_{timestamp}.perfetto-trace"
            
            # Create Perfetto trace generator
            trace_gen = PerfettoTraceGenerator()
            
            # Convert pressure test results to Perfetto trace
            for stage_name, stage_data in all_results.items():
                if "error" not in stage_data:
                    # Add stage as a slice in the trace
                    start_time = datetime.now().timestamp() - stage_data.get("duration", 0)
                    end_time = datetime.now().timestamp()
                    
                    trace_gen.add_slice(
                        name=f"Pressure Stage: {stage_name}",
                        start_ns=int(start_time * 1e9),
                        end_ns=int(end_time * 1e9),
                        track_name="Pressure Tests",
                        category="pressure_testing"
                    )
            
            # Save the trace
            trace_path = trace_gen.save(trace_file)
            Messages.write_message(f"✓ Generated Perfetto trace: {trace_path}")
            Messages.write_message(f"  - Can be viewed in Perfetto UI")
            Messages.write_message(f"  - Provides timeline visualization")
            return trace_path
            
        except ImportError:
            Messages.write_message("⚠ Perfetto trace generation not available (missing dependencies)")
            return None
        except Exception as e:
            Messages.write_message(f"Error generating Perfetto trace: {str(e)}")
            return None

def main():
    parser = argparse.ArgumentParser(description="Progressive Pressure Test Runner")
    parser.add_argument("--progressive", action="store_true", 
                       help="Run complete progressive pipeline")
    parser.add_argument("--stage", type=str,
                       help="Run specific progressive stage")
    parser.add_argument("--all-stages", action="store_true",
                       help="Run all progressive stages")
    parser.add_argument("--iterations", type=int, default=3,
                       help="Number of iterations per stage")
    parser.add_argument("--optimize", action="store_true",
                       help="Enable parameter optimization")
    parser.add_argument("--format", type=str, default="jsonl.gz",
                       choices=["json", "jsonl.gz"],
                       help="Output format for reports")
    
    args = parser.parse_args()
    
    runner = ProgressivePressureRunner()
    
    # Load command definitions
    runner.param_cmd.load_command_definitions("templates/tool_configs/test_commands.json")
    
    if args.progressive or args.all_stages:
        # Run complete progressive pipeline
        runner.run_progressive_pipeline(iterations=args.iterations, optimize=args.optimize)
    elif args.stage:
        # Run specific stage
        runner.run_single_stage(args.stage, iterations=args.iterations, optimize=args.optimize)
    else:
        # Default: run complete progressive pipeline
        runner.run_progressive_pipeline(iterations=args.iterations, optimize=args.optimize)

if __name__ == "__main__":
    main()
