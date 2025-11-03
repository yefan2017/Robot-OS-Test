# Docker Setup for Robot OS Test

## Overview

This directory contains Docker configurations for running Linux Real-Time performance tests in isolated, reproducible environments. The setup includes optimized Docker images and VS Code Remote Containers integration.

 * optimized dev: docker/Dockerfile.dev-optimized
```bash
$ docker images | grep robot-os-test-dev
```
robot-os-test-dev   latest    64ff3d892ebf   50 minutes ago   895MB

 * full dev: docker/Dockerfile.dev
robot-os-test-dev   latest    622052159339   10 minutes ago   1.35GB

## Quick Start

### Option 1: VS Code Remote Containers (Recommended)
```bash
# Install VS Code Remote Containers extension
# Open project in VS Code and use "Reopen in Container"
# Test RT performance directly in container:
sudo cyclictest --duration=5 --priority=80 --interval=1000 --histogram=100
```

### Option 2: Direct Docker Build and Run
```bash
# Build the optimized Docker image
docker build -f docker/Dockerfile.dev-optimized -t robot-os-test-dev:latest .

# Run RT performance test (note: requires root user for RT scheduling)
docker run --rm -it --privileged --cap-add=SYS_ADMIN --cap-add=SYS_PTRACE --cap-add=SYS_NICE --user root robot-os-test-dev:latest cyclictest --duration=5 --priority=80 --interval=1000 --histogram=100
```

**Note**: Without `--user root`, you'll see:
```
Unable to change scheduling policy!
Probably missing capabilities, either run as root or increase RLIMIT_RTPRIO limits.
```

### Option 3: Docker Compose Services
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

## Optimized Docker Image: robot-os-test-dev

### Build Success Summary

The optimized Docker image `robot-os-test-dev:latest` has been successfully built with the following improvements:

**✅ Build Status: SUCCESS**
- **Build Time**: ~233 seconds (optimized from previous failures)
- **Image Size**: Optimized with minimal dependencies
- **Network Issues**: Resolved with proper timeout handling
- **Package Management**: Using uv for faster Python package installation

### Key Optimizations

1. **Minimal Python Dependencies**:
   - Reduced from 14+ packages to 8 core packages
   - Removed unnecessary development tools (Jupyter, pytest, etc.)
   - Kept only essential testing and reporting packages

2. **Fixed Build Issues**:
   - Added `unzip` dependency for Gauge installation
   - Removed unsupported uv flags (`--retries`, `--timeout`)
   - Proper environment variable configuration

3. **Enhanced Toolchain**:
   - Pre-installed RT testing tools (cyclictest, stress-ng, perf)
   - Gauge framework with Python plugin
   - FlameGraph for performance analysis
   - Complete development environment

### Core Package List

```txt
paramiko>=3.5.0      # SSH connections
scp>=0.15.0          # Secure file transfer
pyserial>=3.5        # UART connections
getgauge>=0.4.9      # Testing framework
python-dotenv>=1.0.0 # Environment configuration
pyyaml>=6.0          # YAML config parsing
Jinja2>=3.1.2        # HTML report generation
matplotlib>=3.7.1    # Data visualization
```

### Available Services

| Service | Purpose | Key Tools | Dependencies |
|---------|---------|-----------|--------------|
| **linux-rt-perf** | Primary RT testing | cyclictest, stress-ng, perf, pip_stress | Kernel modules, debugfs |
| **gauge-runner** | Gauge specification execution | Gauge framework, Python | linux-rt-perf |
| **demo-runner** | Report generation | matplotlib, Jinja2 | Existing results |
| **dev-environment** | Development environment | Jupyter, editor, debug tools | All project code |

## VS Code Remote Containers Integration

### Configuration
- **Devcontainer**: `.devcontainer/devcontainer.json`
- **Optimized Dockerfile**: `Dockerfile.dev-optimized`
- **Privileged Access**: Full RT scheduling capabilities
- **VS Code Extensions**: Python, Gauge, debugging tools

### Benefits
- One-click container environment setup
- Full IDE integration with debugging
- Real-time testing with stdout capture
- Consistent environment across systems

## File Structure

```
docker/
├── docker-compose.yml              # Multi-service configuration
├── Dockerfile.dev-optimized        # Optimized development image ✅
├── requirements-minimal.txt        # Minimal Python dependencies ✅
├── Dockerfile.rt-perf              # RT performance testing image
├── Dockerfile.gauge                # Gauge test runner
├── Dockerfile.demo                 # Demo report generator
├── Dockerfile.dev                  # Development environment
├── run-tests.sh                    # Helper script
├── VSCODE_REMOTE_CONTAINERS.md     # VS Code containers guide ✅
└── README.md                       # This file
```

## Testing Workflow

### Basic RT Performance Test
```bash
# Run cyclictest with real-time scheduling
sudo cyclictest --duration=10 --priority=99 --interval=1000 --histogram=100
```

### Stress Test with Monitoring
```bash
# Start stress test
stress-ng --cpu 4 --io 2 --vm 1 --timeout 30s &

# Monitor during stress
sudo cyclictest --duration=30 --priority=80 --interval=1000
```

### Gauge Specification Tests
```bash
# Run all Gauge tests
gauge run specs/

# Run specific RT performance test
gauge run specs/1_5_linux_rt_performance.spec
```

## Troubleshooting

### Common Issues

**Permission Issues:**
```bash
# If RT scheduling fails, run as root
sudo cyclictest --duration=5 --priority=80 --interval=1000
```

**Container Build Issues:**
- Ensure Docker is running
- Check available disk space
- Verify network connectivity for package downloads

**Performance Counters:**
```bash
# Enable perf in container
echo 1 | sudo tee /proc/sys/kernel/perf_event_paranoid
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

## Performance Metrics

The container environment supports comprehensive RT performance testing:

- **Interrupt Latency**: Target ≤ 150μs
- **Scheduling Latency**: Target ≤ 50μs
- **Priority Inversion**: Target ≤ 150μs
- **IPC Message Latency**: Target ≤ 200μs

## Progressive Pressure Testing

**Latest Development:** The project now includes a comprehensive progressive pressure testing pipeline with 5-stage escalation from zero to extreme pressure.

**Key Features:**
- ✅ Fixed critical priority 99 usage errors (now 98)
- ✅ Added proper IPC testing tools (pmqtest, hackbench)
- ✅ Implemented system load simulation
- ✅ JSON/JSONL.gz outputs for Perfetto analysis
- ✅ 5-stage progressive testing strategy

## EtherCAT Testing Integration

**Latest Development:** Complete EtherCAT IGH 1.5.3 testing pipeline with simulation/loopback testing capabilities.

**Key Features:**
- ✅ EtherCAT IGH 1.5.3 from local GitLab repository
- ✅ Simulation mode without real-time kernel requirement
- ✅ Extreme performance testing (test_1.3) - P99 latency focus
- ✅ General performance testing (test_1.7) - All metrics
- ✅ Pure shell/C++ testing with no Python dependencies
- ✅ Virtual network interfaces for loopback testing
- ✅ User-space tools only (no kernel modules required)

**Build Success Summary:**
- **Image Size**: 1.22GB optimized
- **Build Method**: Local repository `/home/shenli/Documents/Gitlab/ethercat`
- **Fixed Issues**: Permission handling, dependency resolution
- **Verified**: EtherCAT tools working at `/usr/local/bin/ethercat`

**Docker Image:** `docker/Dockerfile.dev-ethercat`
```bash
# Build EtherCAT environment
docker build -f docker/Dockerfile.dev-ethercat -t robot-os-test-dev-ethercat:latest .

# Quick test - verify all components
docker run --rm robot-os-test-dev-ethercat:latest /bin/bash -c "echo '=== EtherCAT Docker Image Test ===' && ethercat version && echo '✓ EtherCAT tools working' && python3 --version && echo '✓ Python available' && which ethercat && echo '✓ EtherCAT path configured'"

# Verify EtherCAT installation
docker run --rm robot-os-test-dev-ethercat:latest ethercat version

# Run EtherCAT tests
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.3_ethercat_perf.sh
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.7_ethercat_performance.sh
```

**Documentation:** See [EtherCAT Testing Guide](../doc/develop/ethercat-testing-guide.md) for detailed implementation details, issues fixed, and Docker testing instructions.

## Next Steps

1. **Start with VS Code Remote Containers** for seamless development
2. **Explore the test scripts** in the `scripts/` directory
3. **Run the progressive pressure tests**: `python scripts/run_pressure_test.py --progressive`
4. **Generate performance reports** using the built-in reporting tools
5. **Customize test parameters** in the configuration files

---

*Last Updated: 2025-01-24*  
*Version: 2.1 (Progressive Pressure Testing)*  
*Maintainer: Development Team*
