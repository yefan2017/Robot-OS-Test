#!/usr/bin/env python3

"""
EtherCAT Health Check Script
Verifies EtherCAT IGH 1.5.2 installation and basic functionality
"""

import subprocess
import sys
import os

def run_command(cmd, check=True):
    """Run a shell command and return result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=check)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return False, e.stdout, e.stderr

def check_ethercat_tools():
    """Check if EtherCAT tools are available"""
    print("1. Checking EtherCAT tools...")
    
    # Check if ethercat command exists
    success, stdout, stderr = run_command("which ethercat", check=False)
    if success:
        print("   ✓ ethercat command found")
        
        # Get version information
        success, stdout, stderr = run_command("ethercat version", check=False)
        if success:
            print(f"   ✓ EtherCAT version: {stdout.strip()}")
        else:
            print("   ⚠ Could not get version information")
        return True
    else:
        print("   ✗ ethercat command not found")
        return False

def check_ethercat_modules():
    """Check if EtherCAT modules are loaded"""
    print("2. Checking EtherCAT modules...")
    
    success, stdout, stderr = run_command("lsmod | grep -i ec_master", check=False)
    if success and "ec_master" in stdout:
        print("   ✓ EtherCAT master module loaded")
        
        # Check for additional modules
        success, stdout, stderr = run_command("lsmod | grep -i ec_", check=False)
        if success:
            modules = [line.split()[0] for line in stdout.strip().split('\n') if line]
            print(f"   ✓ Additional modules: {', '.join(modules)}")
        return True
    else:
        print("   ⚠ EtherCAT modules not loaded (simulation mode)")
        return False

def check_simulation_environment():
    """Check simulation environment setup"""
    print("3. Checking simulation environment...")
    
    # Check if simulation mode is enabled
    simulation_mode = os.environ.get('EC_SIMULATION', '0')
    if simulation_mode == '1':
        print("   ✓ Simulation mode enabled")
    else:
        print("   ⚠ Simulation mode not enabled")
    
    # Check virtual interface
    success, stdout, stderr = run_command("ip link show type dummy", check=False)
    if success and "eth_sim" in stdout:
        print("   ✓ Virtual interface eth_sim found")
        return True
    else:
        print("   ⚠ Virtual interface not configured")
        return False

def check_performance_tools():
    """Check if performance measurement tools are available"""
    print("4. Checking performance tools...")
    
    tools_available = True
    
    # Check for bc (calculator)
    success, stdout, stderr = run_command("which bc", check=False)
    if success:
        print("   ✓ bc calculator available")
    else:
        print("   ⚠ bc calculator not available")
        tools_available = False
    
    # Check for awk
    success, stdout, stderr = run_command("which awk", check=False)
    if success:
        print("   ✓ awk available")
    else:
        print("   ⚠ awk not available")
        tools_available = False
    
    # Check for high-precision timing
    success, stdout, stderr = run_command("date +%s%N", check=False)
    if success and len(stdout.strip()) > 10:
        print("   ✓ High-precision timing available")
    else:
        print("   ⚠ High-precision timing not available")
        tools_available = False
    
    return tools_available

def main():
    """Main health check function"""
    print("=== EtherCAT Health Check ===\n")
    
    all_checks_passed = True
    
    # Run all checks
    if not check_ethercat_tools():
        all_checks_passed = False
    
    if not check_ethercat_modules():
        all_checks_passed = False  # Warning but not failure
    
    if not check_simulation_environment():
        all_checks_passed = False  # Warning but not failure
    
    if not check_performance_tools():
        all_checks_passed = False
    
    print("\n=== Health Check Summary ===")
    if all_checks_passed:
        print("✓ All health checks passed")
        print("✓ EtherCAT environment is ready for testing")
        return 0
    else:
        print("⚠ Some health checks have warnings")
        print("⚠ Review warnings above before running performance tests")
        return 1

if __name__ == "__main__":
    sys.exit(main())
