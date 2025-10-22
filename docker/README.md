# Docker Setup for Linux RT Performance Testing

This directory contains Docker Compose configurations for running Linux Real-Time performance tests in isolated containers.

## Quick Start

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 2GB RAM available for containers

### Running Tests

1. **Run the main Linux RT performance test:**
   ```bash
   docker-compose up linux-rt-perf
   ```

2. **Run the alternative test script:**
   ```bash
   docker-compose up linux-rt-performance
   ```

3. **Run Gauge tests:**
   ```bash
   docker-compose up gauge-runner
   ```

4. **Run demo with existing results:**
   ```bash
   docker-compose up demo-runner
   ```

5. **Start development environment:**
   ```bash
   docker-compose up dev-environment
   ```

## Service Descriptions

### linux-rt-perf
- Runs the main test script: `scripts/test_1.5_linux_rt_perf.sh`
- Includes full RT tool suite (cyclictest, stress-ng, perf, etc.)
- Generates flame graphs and detailed performance reports
- Results saved to `../reports/` directory

### linux-rt-performance
- Runs the alternative test script: `scripts/linux-rt-performance.sh`
- Focuses on comprehensive system monitoring
- Results saved to `../reports/` directory

### gauge-runner
- Executes Gauge specifications for Linux RT performance
- Generates HTML reports
- Depends on linux-rt-perf service

### demo-runner
- Processes existing test results without remote execution
- Generates demo reports and visualizations
- Useful for analyzing previously collected data

### dev-environment
- Interactive development environment
- Includes all development tools and RT testing utilities
- Mounts the entire project for live development
- Accessible via bash shell

## Configuration

### Environment Variables
- `FLAMEGRAPH_DIR`: Path to FlameGraph tools (default: `/app/FlameGraph`)
- `DEMO_MODE`: Enable/disable demo mode for run_demo.py
- `PYTHONPATH`: Python module search path

### Volume Mounts
- `../scripts`: Test scripts (read-only)
- `../reports`: Test results and reports (read-write)
- `../specs`: Gauge specifications (read-only)
- `/lib/modules`: Kernel modules (read-only)
- `/sys/kernel/debug`: Kernel debug filesystem (read-write)

### Security Configuration
Services requiring RT tools run with:
- `privileged: true` for full system access
- `cap_add: SYS_ADMIN, SYS_PTRACE, SYS_NICE` for specific capabilities
- `security_opt: seccomp:unconfined` for performance monitoring

## Building Images

To build all images:
```bash
docker-compose build
```

To build specific services:
```bash
docker-compose build linux-rt-perf
docker-compose build gauge-runner
docker-compose build demo-runner
docker-compose build dev-environment
```

## Useful Commands

### View logs
```bash
docker-compose logs linux-rt-perf
docker-compose logs -f gauge-runner  # Follow logs
```

### Clean up
```bash
docker-compose down  # Stop and remove containers
docker-compose down -v  # Also remove volumes
docker system prune  # Clean up unused Docker resources
```

### Interactive access
```bash
# Access running container
docker exec -it linux-rt-perf-test /bin/bash

# Start development environment
docker-compose run --rm dev-environment
```

## Troubleshooting

### Permission Issues
If you encounter permission issues with mounted volumes:
```bash
sudo chown -R $USER:$USER ../reports
```

### Performance Monitoring
For accurate performance measurements, ensure:
- Host system has real-time kernel installed
- Containers have sufficient CPU and memory resources
- No other heavy processes are running on the host

### Tool Availability
Some RT tools require specific kernel configurations:
- `perf` requires kernel debugging symbols
- `cyclictest` requires real-time kernel patches
- `pip_stress` may need to be built from source

## File Structure
```
docker/
├── docker-compose.yml          # Main compose configuration
├── Dockerfile.rt-perf          # RT performance testing image
├── Dockerfile.gauge            # Gauge test runner image
├── Dockerfile.demo             # Demo runner image
├── Dockerfile.dev              # Development environment image
└── README.md                   # This file
```

## Notes
- Test results are saved to the host's `reports/` directory
- Flame graphs and performance data are generated automatically
- The development environment includes Jupyter for interactive analysis
- All services use non-root users where possible for security
