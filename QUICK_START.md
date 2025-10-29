# Robot OS Test - Quick Start Guide

## Overview

This project provides comprehensive Linux Real-Time performance testing with multiple execution modes. Choose the method that best fits your environment and testing needs.

## Prerequisites

### System Requirements
- **Python 3.8+** with virtual environment support
- **Docker 20.10+** (for containerized testing)
- **Docker Compose 2.0+** (for multi-service testing)
- **Real-time Linux kernel** (recommended for accurate measurements)

### Environment Setup

1. **Navigate to project directory:**
   ```bash
   cd ~/Documents/Gitlab/robot-os-test
   ```

2. **Set up Python environment:**
   ```bash
   # Option 1: Use existing virtual environment
   source ~/Documents/Gitlab/token_python_test/datatrove_test/.venv/bin/activate
   
   # Option 2: Create new conda environment
   conda create -n robot-os-test python=3.8
   conda activate robot-os-test
   
   # Install dependencies
   pip install -r requirements.txt
   ```

## Testing Modes

### 1. VS Code Remote Containers Mode (Recommended for Development)

**Use Case:** Seamless development and testing with VS Code integration

```bash
# Install VS Code Remote Containers extension
# Open project in VS Code and use "Reopen in Container"
# Test RT performance directly in container:
sudo cyclictest --duration=5 --priority=80 --interval=1000 --histogram=100
```

**Features:**
- One-click container environment setup
- Full VS Code IDE integration with debugging
- Pre-installed RT testing tools (cyclictest, stress-ng, perf)
- Real-time testing with stdout capture
- Consistent environment across systems

### 2. Gauge Test Mode (Specification-Driven Testing)

**Use Case:** Structured testing with specification-driven approach

```bash
# Copy environment configuration
cp .env.example .env

# Configure connection method in .env file
# Options: WSL2, SSH, or UART connection

# Run all tests
./run_gauge.sh

# Run specific test
gauge run specs/1_5_linux_rt_performance.spec
```

**Features:**
- Specification-driven testing with Gauge framework
- Real-time monitoring and integrated reporting
- Dynamic command execution
- HTML/MD/PDF report generation

### 3. Remote Shell Mode (WSL/SSH Testing)

**Use Case:** Testing on remote systems or WSL environments

```bash
# Test on WSL2 Ubuntu
python run_demo.py --remote-shell --wsl

# Test via SSH
python run_demo.py --remote-shell --ssh --target-ip <IP> --target-user <USER>
```

**Features:**
- Remote script execution and data collection
- Automated file transfer and result collection
- System monitoring during tests
- Comprehensive result packaging

### 4. Docker Container Mode (Isolated Testing)

**Use Case:** Consistent, reproducible testing environments

```bash
# Navigate to docker directory
cd docker

# Run main RT performance test
./run-tests.sh run rt-perf

# Run Gauge specifications in container
./run-tests.sh run gauge

# Start development environment
./run-tests.sh run dev
```

**Available Services:**
- `linux-rt-perf`: Primary RT testing with full tool suite
- `gauge-runner`: Gauge specification execution
- `demo-runner`: Report generation from existing results
- `dev-environment`: Interactive development with all tools

## Quick Testing Pipeline

### Step 1: Environment Preparation
```bash
# Navigate to project
cd ~/Documents/Gitlab/robot-os-test
```

### Step 2: Choose Testing Method

**Option A - Quick Docker Embedded Test (Recommended):**
*[See detailed documentation in README.md - 嵌入式Linux实时性能测试脚本](#)*

```bash
# Linux RT Performance Test (Embedded Root)
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.5_linux_rt_perf_embedded_root.sh

# IPC Performance Test (Embedded Root)
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.2_ipc_perf_embedded_root.sh

# Fix file ownership after Docker tests
sudo chown -R $USER:$USER linux_rt_perf_embedded_root_*/
sudo chown -R $USER:$USER ipc_perf_embedded_root_*/
```

**Option B - Standard Docker Test:**
```bash
cd docker
./run-tests.sh run rt-perf
```

**Option C - Gauge Specification Test:**
```bash
./run_gauge.sh
```

**Option D - Remote WSL Test:**
```bash
python run_demo.py --remote-shell --wsl
```

### Step 3: View Results
```bash
# Results are saved to reports/ directory
ls -la reports/

# Open generated HTML reports
open reports/demo/demo_summary.html
```

## Test Specifications

The project includes comprehensive RT performance tests:

| Test | Specification | Tools Used |
|------|---------------|------------|
| **Linux RT Performance** | `specs/1_5_linux_rt_performance.spec` | cyclictest, stress-ng, perf |
| **IPC Performance** | `specs/1_2_ipc_performance.spec` | pip_stress, message queues |
| **OpenAMP Functionality** | `specs/1_1_openamp_functionality.spec` | OpenAMP framework |
| **EtherCAT Performance** | `specs/1_7_ethercat_performance.spec` | EtherCAT tools |
| **FreeRTOS Performance** | `specs/1_6_freertos_performance.spec` | FreeRTOS emulation |

## Performance Metrics

### Key RT Performance Indicators
- **Interrupt Latency**: Target ≤ 150μs
- **Scheduling Latency**: Target ≤ 50μs  
- **Priority Inversion**: Target ≤ 150μs
- **IPC Message Latency**: Target ≤ 200μs

### Tools Integration
- **RT Testing**: cyclictest, stress-ng, rt-tests
- **Performance Analysis**: perf, strace, FlameGraph
- **System Monitoring**: top, vmstat, hwloc
- **Network Testing**: iperf3, network tools

## Development Workflow

### Interactive Development
```bash
# Start development container
cd docker
docker-compose up dev-environment

# Access Jupyter at http://localhost:8080
# Or connect to container shell
docker exec -it rt-test-dev bash
```

### Adding New Tests
1. Create specification in `specs/` directory
2. Implement steps in `step_impl/` Python files
3. Add test scripts to `scripts/` directory
4. Update configuration in `tests/test_configs/`

### Custom Tool Integration
1. Extend appropriate Dockerfile with tool installation
2. Update test scripts to use new tools
3. Add tool parameters to `param_management/`
4. Update reporting templates if needed

## Troubleshooting

### Common Issues

**Python Environment:**
```bash
# Verify Python environment
python --version
pip list | grep gauge

# Reinstall dependencies if needed
pip install -r requirements.txt
```

**Docker Issues:**
```bash
# Check Docker service
docker --version
docker-compose --version

# Build images if needed
cd docker
docker-compose build
```

**Permission Issues:**
```bash
# Fix report directory permissions
sudo chown -R $USER:$USER reports/
```

**Performance Counters:**
```bash
# Enable perf in containers
echo 1 > /proc/sys/kernel/perf_event_paranoid
```

### Debug Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs linux-rt-perf

# Resource monitoring
docker stats

# Interactive debugging
docker-compose run --rm dev-environment
```

## Advanced Usage

### CI/CD Integration
```yaml
# Example GitHub Actions workflow
- name: Run RT Performance Tests
  run: |
    cd docker
    ./run-tests.sh run rt-perf
```

### Custom Test Suites
```bash
# Create custom pressure test suite
python scripts/run_pressure_test.py --suite custom_suite

# Parameter optimization
python scripts/optimize_parameters.py --tool cyclictest
```

### Multi-Node Testing
```bash
# Distributed testing setup
python run_demo.py --remote-shell --ssh --target-ip 192.168.1.100
python run_demo.py --remote-shell --ssh --target-ip 192.168.1.101
```

## Support Resources

- **Main Documentation**: `README.md` (Chinese)
- **Technical Details**: `doc/develop/` directory
- **Docker Setup**: `docker/README.md`
- **Issue Tracking**: Project repository issues

## Next Steps

1. **Start with Docker testing** for quick setup and consistent results
2. **Explore Gauge specifications** for structured testing approach
3. **Customize test parameters** for your specific RT requirements
4. **Integrate with CI/CD** for automated performance regression testing

---

*Last Updated: 2025-01-22*  
*Version: 1.0*  
*Maintainer: Development Team*
