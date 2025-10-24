# Development Environment Workflow

## Overview

The Robot OS Test project provides a comprehensive Docker-based development environment with all necessary tools for Linux RT performance testing. This document outlines the development workflow and available tools.

## Quick Start

### 1. Build Development Image
```bash
# Build the development image
./docker/dev-scripts.sh build

# Or manually
docker build -f docker/Dockerfile.dev -t robot-os-test-dev:latest .

$ docker run --rm -it --privileged -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest bash scripts/test_1.5_linux_rt_perf.sh
=====================================
步骤 [1/7] | 14%
开始: 中断延迟测试
执行命令: sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60 -q > linu...
✔ 完成! 耗时: 20秒
```

### 2. Start Development Environment
```bash
# Interactive development session
./docker/dev-scripts.sh start

# Jupyter development environment
./docker/dev-scripts.sh jupyter
```

### 3. Run Development Tests
```bash
# Quick RT performance tests
./docker/dev-scripts.sh test rt

# Gauge specification tests
./docker/dev-scripts.sh test gauge

# Python unit tests
./docker/dev-scripts.sh test python

# All tests
./docker/dev-scripts.sh test all
```

## Development Environment Features

### Available Tools

#### RT Performance Testing
- **cyclictest**: Real-time latency measurement
- **stress-ng**: System stress testing
- **strace/ltrace**: System call tracing
- **hwloc**: Hardware locality information
- **numactl**: NUMA configuration
- **iperf3**: Network performance testing

#### Development Tools
- **Python 3.8+**: Full Python environment
- **Jupyter Lab**: Interactive development notebooks
- **Gauge Framework**: Specification-driven testing
- **Development Editors**: vim, nano
- **System Monitoring**: htop, tree

#### Python Ecosystem
- **Data Analysis**: numpy, pandas, matplotlib
- **Web Framework**: Jinja2, requests
- **Testing**: pytest, pytest-cov
- **Code Quality**: pylint, autopep8, black

### Development Scripts

The `docker/dev-scripts.sh` provides the following commands:

| Command | Description | Example |
|---------|-------------|---------|
| `build` | Build development image | `./docker/dev-scripts.sh build` |
| `start` | Interactive development session | `./docker/dev-scripts.sh start` |
| `jupyter` | Start Jupyter Lab | `./docker/dev-scripts.sh jupyter` |
| `test [type]` | Run development tests | `./docker/dev-scripts.sh test rt` |
| `gauge [spec]` | Run Gauge tests | `./docker/dev-scripts.sh gauge specs/1_5_linux_rt_performance.spec` |
| `status` | Show environment status | `./docker/dev-scripts.sh status` |
| `clean` | Clean development environment | `./docker/dev-scripts.sh clean` |

## Development Workflows

### Interactive Development Session

```bash
# Start interactive session
./docker/dev-scripts.sh start

# Inside container, you can:
# - Edit code with vim/nano
# - Run RT tests directly
# - Develop and test Python modules
# - Use Gauge framework
```

### Jupyter Development

```bash
# Start Jupyter Lab
./docker/dev-scripts.sh jupyter

# Access at http://localhost:8888
# Use for:
# - Data analysis and visualization
# - Interactive Python development
# - Experimentation with test results
```

### Test-Driven Development

```bash
# Quick RT test iteration
./docker/dev-scripts.sh test rt

# Gauge specification testing
./docker/dev-scripts.sh test gauge

# Python unit testing
./docker/dev-scripts.sh test python
```

## Development Use Cases

### 1. RT Performance Analysis

```bash
# Start development session
./docker/dev-scripts.sh start

# Inside container, run cyclictest
sudo cyclictest --duration=30s --priority=99 --interval=1000 --histogram=1000

# Analyze results with Python
python -c "
import matplotlib.pyplot as plt
import numpy as np
# Your analysis code here
"
```

### 2. Gauge Specification Development

```bash
# Run specific Gauge spec
./docker/dev-scripts.sh gauge specs/1_5_linux_rt_performance.spec

# Develop new specifications
./docker/dev-scripts.sh start
# Edit specs/*.spec files
# Implement steps in step_impl/*.py
```

### 3. Python Module Development

```bash
# Run Python tests
./docker/dev-scripts.sh test python

# Interactive development
./docker/dev-scripts.sh jupyter
# Use Jupyter for module development and testing
```

## Environment Configuration

### Volume Mounts

The development environment mounts:
- **Project Code**: `/app` (read-write)
- **Kernel Modules**: `/lib/modules` (read-only)
- **Debug Filesystem**: `/sys/kernel/debug` (read-write)

### Network Ports

- **Jupyter Lab**: Port 8888
- **Web Reports**: Port 8080 (if needed)

### Security Configuration

- **Privileged Mode**: Required for RT tools
- **Capabilities**: SYS_ADMIN, SYS_PTRACE, SYS_NICE
- **Security Options**: seccomp:unconfined, apparmor:unconfined

## Testing Integration

### Quick RT Testing

```bash
# Quick performance validation
./docker/dev-scripts.sh test rt

# Output includes:
# - cyclictest latency measurements
# - stress-ng system stress results
# - Tool availability verification
```

### Gauge Integration

```bash
# Run all Gauge specs
./docker/dev-scripts.sh gauge

# Run specific spec
./docker/dev-scripts.sh gauge specs/1_2_ipc_performance.spec

# Output includes:
# - Specification execution results
# - Step implementation status
# - HTML report generation
```

### Python Testing

```bash
# Run unit tests
./docker/dev-scripts.sh test python

# Output includes:
# - Test execution results
# - Coverage reports
# - Performance metrics
```

## Troubleshooting

### Common Issues

**Development Image Not Found:**
```bash
# Build the image first
./docker/dev-scripts.sh build
```

**Permission Issues:**
```bash
# Ensure proper Docker permissions
sudo usermod -aG docker $USER
```

**Port Conflicts:**
```bash
# Use different ports
docker run -p 8889:8888 ...  # For Jupyter
```

**RT Tool Issues:**
```bash
# Check kernel module access
./docker/dev-scripts.sh start
ls -la /lib/modules
```

### Debug Commands

```bash
# Check environment status
./docker/dev-scripts.sh status

# View container logs
docker logs jupyter-dev

# Interactive debugging
./docker/dev-scripts.sh start
# Then run debugging commands inside container
```

## Best Practices

### 1. Development Workflow

1. **Start with Quick Tests**: Use `./docker/dev-scripts.sh test rt` for quick validation
2. **Use Jupyter for Exploration**: Interactive development for data analysis
3. **Iterate with Gauge**: Specification-driven development cycle
4. **Validate with Unit Tests**: Ensure code quality with Python tests

### 2. Environment Management

- **Regular Cleanup**: Use `./docker/dev-scripts.sh clean` to remove old containers
- **Image Updates**: Rebuild image when dependencies change
- **Volume Management**: Ensure proper volume mounts for data persistence

### 3. Testing Strategy

- **Quick Validation**: Use RT tests for performance validation
- **Specification Testing**: Use Gauge for behavior-driven development
- **Unit Testing**: Use pytest for code quality assurance
- **Integration Testing**: Combine all testing approaches

## Integration with CI/CD

The development environment can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Build Development Image
  run: ./docker/dev-scripts.sh build

- name: Run Development Tests
  run: ./docker/dev-scripts.sh test all
```

## Progressive Pressure Testing Pipeline

### Overview
The project now includes a comprehensive progressive pressure testing pipeline with 5-stage escalation from zero to extreme pressure, fully compatible with Docker testing.

### Key Features
- ✅ **Fixed Priority 99 Usage**: Now uses priority 98 (corrected from 99)
- ✅ **Proper IPC Testing Tools**: Added pmqtest, hackbench (replaced incorrect pip_stress)
- ✅ **System Load Simulation**: Background processes for realistic testing
- ✅ **JSON/JSONL.gz Outputs**: Perfetto-compatible formats for analysis
- ✅ **5-Stage Progressive Testing**: Zero → Light → Medium → High → Extreme pressure

### Docker Testing Commands

#### Validation Test
```bash
# Run validation test in Docker
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/test_progressive_pressure.py
```

#### Progressive Pipeline Execution
```bash
# Execute complete progressive pipeline
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --progressive --all-stages

# Run individual stages
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --stage zero_pressure_baseline
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --stage light_pressure
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --stage medium_pressure
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --stage high_pressure
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --stage extreme_pressure
```

### 5-Stage Progressive Testing

#### Stage 1: Zero Pressure Baseline
- **Objective**: Establish baseline performance in ideal conditions
- **Tools**: cyclictest (1 thread), pmqtest (2 threads)
- **Expected Latency**: <50μs (interrupt), <15μs (IPC)

#### Stage 2: Light Pressure
- **Objective**: Validate performance under normal system load
- **Tools**: stress-ng (2 workers), cyclictest (2 threads), pmqtest (4 threads)
- **Expected Latency**: <80μs (interrupt), <25μs (IPC)

#### Stage 3: Medium Pressure
- **Objective**: Test performance under moderate system stress
- **Tools**: stress-ng (4 workers), hackbench, cyclictest (4 threads), pmqtest (8 threads)
- **Expected Latency**: <120μs (interrupt), <40μs (IPC)

#### Stage 4: High Pressure
- **Objective**: Validate stability under heavy system load
- **Tools**: stress-ng (8 workers), hackbench, cyclictest (8 threads), pmqtest (16 threads)
- **Expected Latency**: <150μs (interrupt), <60μs (IPC)

#### Stage 5: Extreme Pressure
- **Objective**: Test limits under extreme system conditions
- **Tools**: stress-ng (16 workers), hackbench, cyclictest (16 threads), pmqtest (32 threads)
- **Expected Latency**: <200μs (interrupt), <100μs (IPC)

### Data Output Formats

#### JSON/JSONL.gz for Perfetto
```bash
# Reports generated in ./reports/ directory
ls -la reports/
# progressive_pressure_report_*.jsonl.gz  # Perfetto-compatible
# progressive_pressure_report_*.json      # Easy parsing
# progressive_pressure_report_*.md        # Human-readable
```

#### Perfetto Trace Generation
```bash
# Perfetto traces for timeline visualization
ls -la reports/pressure_test_trace_*.perfetto-trace
```

### Integration with 7 Test Goals

All 7 test goals are validated across progressive stages:
- **Goal 1.1**: OpenAMP Functionality
- **Goal 1.2**: IPC Performance (<15μs)
- **Goal 1.3**: EtherCAT Extreme Performance (<15μs)
- **Goal 1.4**: FastDDS Communication
- **Goal 1.5**: LinuxRT Real-time Performance
- **Goal 1.6**: FreeRTOS Response (≤15μs)
- **Goal 1.7**: EtherCAT Performance

### Docker Testing Workflow

#### Phase 1: Environment Setup
```bash
# Verify Docker image exists
docker images | grep robot-os-test-dev

# Run validation test
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/test_progressive_pressure.py
```

#### Phase 2: Progressive Pipeline
```bash
# Execute complete progressive testing
docker run --rm -it -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest python3 scripts/run_pressure_test.py --progressive --all-stages
```

#### Phase 3: Data Analysis
```bash
# Analyze generated reports
ls -la reports/
# Use JSON/JSONL.gz files with Perfetto UI
# Generate markdown reports from JSON data
```

### Configuration Files

#### Progressive Pressure Suites
- **Location**: `templates/tool_configs/progressive_pressure_suites.json`
- **Structure**: 5-stage progressive testing configuration
- **Features**: Expected metrics, timeouts, completion patterns

#### Test Commands
- **Location**: `templates/tool_configs/test_commands.json`
- **Tools**: cyclictest, stress-ng, pmqtest, hackbench
- **Parameters**: Priority 98 (corrected from 99)

### Development Documentation

For detailed implementation details and issue tracking:
- **[DEVELOP-README.md](./DEVELOP-README.md)** - Main entry point
- **[Issues Fixed Summary](./issues-fixed-summary.md)** - Comprehensive fixes
- **[Pipeline Implementation](./pipeline-to-do.md)** - Progressive testing strategy

## Next Steps

1. **Explore Progressive Testing**: Use Docker commands above to test the pipeline
2. **Validate 7 Test Goals**: Ensure all goals meet performance requirements
3. **Generate Reports**: Use JSON/JSONL.gz outputs for Perfetto analysis
4. **Customize Parameters**: Modify configuration files for specific needs

---

*Last Updated: 2025-01-24*  
*Version: 2.0 (Progressive Pressure Testing)*  
*Maintainer: Development Team*
