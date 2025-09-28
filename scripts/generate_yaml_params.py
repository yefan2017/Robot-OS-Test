# -*- coding: utf-8 -*-
import yaml
from param_management.param_extractor import ParamExtractor
from param_management.param_formatter import ParamFormatter
from connection.connection_manager import ConnectionManager

# Commands to process (same as initialize_param_db.py)
COMMANDS = [
    "cyclictest",
    "stress-ng", 
    "iperf3",
    "ethtool"
]

def generate_yaml_params():
    extractor = ParamExtractor()
    formatter = ParamFormatter()
    conn = ConnectionManager()
    yaml_data = {}

    for command in COMMANDS:
        print(f"Processing command: {command}")
        
        # Get help text via WSL using ConnectionManager
        success, help_text = conn.send_command(f"{command} --help")
        if not success:
            print(f"  Failed to get help for {command}: {help_text}")
            continue
            
        # Print raw help text for debugging
        print(f"\nRaw help text for {command}:")
        print(help_text)
        print("-"*80)
            
        # Extract and format parameters
        raw_params = extractor.parse_help_text(help_text)
        if not raw_params:
            print(f"  No parameters extracted for {command}")
            continue
            
        formatted_params = formatter.format_params(raw_params)
        yaml_data[command] = {
            "parameters": formatted_params,
            "metadata": {
                "version": "1.0"  # Default version
            }
        }

    # Write YAML output
    with open("tool_params.yaml", "w") as f:
        yaml.dump(yaml_data, f, default_flow_style=False, sort_keys=False)
    
    print(f"YAML parameter definitions written to tool_params.yaml")

if __name__ == "__main__":
    generate_yaml_params()
