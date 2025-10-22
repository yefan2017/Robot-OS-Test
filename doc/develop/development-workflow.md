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

## Next Steps

1. **Explore Tools**: Use `./docker/dev-scripts.sh status` to see available tools
2. **Run Examples**: Try the quick test commands
3. **Customize Environment**: Modify Dockerfile.dev for specific needs
4. **Integrate Workflow**: Incorporate into your development process

---

*Last Updated: 2025-01-22*  
*Version: 1.0*  
*Maintainer: Development Team*
