#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script for progressive pressure testing
Validates the implementation and generates sample data
"""

import json
import os
import sys
import time
from datetime import datetime

def create_test_data():
    """Create sample test data for validation"""
    test_data = {
        "metadata": {
            "type": "progressive_pressure_test_validation",
            "timestamp": datetime.now().isoformat(),
            "description": "Sample test data for progressive pressure testing validation"
        },
        "stages": {
            "zero_pressure_baseline": {
                "status": "success",
                "duration": 45.2,
                "iterations": 3,
                "metrics": {
                    "cyclictest_max_latency": 42,
                    "cyclictest_avg_latency": 18,
                    "pmqtest_max_latency": 12,
                    "pmqtest_avg_latency": 7
                }
            },
            "light_pressure": {
                "status": "success",
                "duration": 78.5,
                "iterations": 3,
                "metrics": {
                    "cyclictest_max_latency": 75,
                    "cyclictest_avg_latency": 28,
                    "pmqtest_max_latency": 22,
                    "pmqtest_avg_latency": 11
                }
            },
            "medium_pressure": {
                "status": "success",
                "duration": 125.8,
                "iterations": 3,
                "metrics": {
                    "cyclictest_max_latency": 115,
                    "cyclictest_avg_latency": 42,
                    "pmqtest_max_latency": 38,
                    "pmqtest_avg_latency": 17
                }
            }
        }
    }
    
    return test_data

def validate_configurations():
    """Validate all configuration files"""
    print("🔍 Validating configurations...")
    
    # Check test commands configuration
    try:
        with open("templates/tool_configs/test_commands.json", "r") as f:
            test_commands = json.load(f)
        print("✓ test_commands.json loaded successfully")
        
        # Check for priority 99 usage
        for cmd_name, cmd_config in test_commands.items():
            if "priority" in cmd_config.get("formatted_params", {}):
                choices = cmd_config["formatted_params"]["priority"]["choices"]
                if 99 in choices:
                    print(f"✗ ERROR: Priority 99 found in {cmd_name}")
                    return False
                else:
                    print(f"✓ {cmd_name}: Priority choices are safe ({choices})")
        
    except Exception as e:
        print(f"✗ Error loading test_commands.json: {e}")
        return False
    
    # Check progressive pressure suites
    try:
        with open("templates/tool_configs/progressive_pressure_suites.json", "r") as f:
            progressive_suites = json.load(f)
        print("✓ progressive_pressure_suites.json loaded successfully")
        
        # Check stages
        stages = list(progressive_suites.keys())
        print(f"✓ Found {len(stages)} progressive stages: {', '.join(stages)}")
        
    except Exception as e:
        print(f"✗ Error loading progressive_pressure_suites.json: {e}")
        return False
    
    return True

def generate_sample_reports():
    """Generate sample reports in different formats"""
    print("\n📊 Generating sample reports...")
    
    # Create reports directory
    os.makedirs("reports", exist_ok=True)
    
    # Generate sample data
    test_data = create_test_data()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Generate JSON report
    json_file = f"reports/sample_progressive_report_{timestamp}.json"
    with open(json_file, "w") as f:
        json.dump(test_data, f, indent=2)
    print(f"✓ Sample JSON report: {json_file}")
    
    # Generate JSONL.gz report
    import gzip
    jsonl_file = f"reports/sample_progressive_report_{timestamp}.jsonl.gz"
    with gzip.open(jsonl_file, 'wt', encoding='utf-8') as f:
        # Write metadata
        f.write(json.dumps(test_data["metadata"]) + '\n')
        
        # Write each stage
        for stage_name, stage_data in test_data["stages"].items():
            stage_record = {
                "type": "pressure_test_stage",
                "stage_name": stage_name,
                "timestamp": datetime.now().isoformat(),
                "duration": stage_data["duration"],
                "status": stage_data["status"],
                "metrics": stage_data["metrics"]
            }
            f.write(json.dumps(stage_record) + '\n')
    
    print(f"✓ Sample JSONL.gz report: {jsonl_file}")
    
    # Generate simple markdown report
    md_file = f"reports/sample_progressive_report_{timestamp}.md"
    with open(md_file, "w") as f:
        f.write("# Progressive Pressure Test Sample Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for stage_name, stage_data in test_data["stages"].items():
            f.write(f"## {stage_name.replace('_', ' ').title()}\n\n")
            f.write(f"- **Status:** {stage_data['status']}\n")
            f.write(f"- **Duration:** {stage_data['duration']:.1f} seconds\n")
            f.write(f"- **Iterations:** {stage_data['iterations']}\n\n")
            
            f.write("### Performance Metrics\n")
            for metric, value in stage_data["metrics"].items():
                f.write(f"- `{metric}`: {value}μs\n")
            f.write("\n")
    
    print(f"✓ Sample Markdown report: {md_file}")
    
    return True

def test_progressive_runner():
    """Test the progressive pressure runner"""
    print("\n🧪 Testing progressive pressure runner...")
    
    try:
        # Import the runner
        from scripts.run_pressure_test import ProgressivePressureRunner
        
        # Create runner instance
        runner = ProgressivePressureRunner()
        print("✓ ProgressivePressureRunner initialized successfully")
        
        # Test loading progressive suites
        if runner.load_progressive_suites():
            print("✓ Progressive suites loaded successfully")
            print(f"  - Available stages: {list(runner.progressive_suites.keys())}")
        else:
            print("✗ Failed to load progressive suites")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing progressive runner: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Progressive Pressure Testing Implementation Test")
    print("=" * 60)
    
    # Step 1: Validate configurations
    if not validate_configurations():
        print("\n❌ Configuration validation failed")
        return 1
    
    # Step 2: Test progressive runner
    if not test_progressive_runner():
        print("\n❌ Progressive runner test failed")
        return 1
    
    # Step 3: Generate sample reports
    if not generate_sample_reports():
        print("\n❌ Sample report generation failed")
        return 1
    
    print("\n🎉 All tests passed! Progressive pressure testing is ready.")
    print("\n📋 Next steps:")
    print("1. Run: python scripts/run_pressure_test.py --progressive")
    print("2. Check generated reports in ./reports/ directory")
    print("3. Use JSON/JSONL.gz files with Perfetto or Jupyter")
    print("4. Generate markdown reports from JSON data")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
