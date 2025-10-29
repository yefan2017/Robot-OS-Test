# RT-Tests Version 1.00 - Comprehensive Tool Documentation

## Overview

RT-Tests is a collection of tools for testing real-time Linux performance characteristics. This documentation covers version 1.00 specifically, which includes 11 core testing utilities optimized for embedded Linux environments.

## Available Tools (11 Total)

### 1. cyclictest
**Purpose**: Measures interrupt and scheduling latency
**Usage**:
```bash
# Basic interrupt latency test
cyclictest -m -p90 -N -h1000 -l100000 -i200 -D60 -q

# Scheduling latency test
cyclictest -t5 -m -p95 -N -i1000 -l100000

# Real-time stress testing
cyclictest -a -t1 -p99 -N -i120 -l10000 --policy=fifo --histogram=10000
```
**Key Parameters**:
- `-m`: Lock memory to prevent swapping
- `-p`: Priority (90-99 for real-time)
- `-N`: Use clock_nanosleep
- `-h`: Histogram size
- `-l`: Number of loops
- `-i`: Interval in microseconds
- `-D`: Duration in seconds

**Target**: ≤150μs interrupt latency, ≤50μs scheduling latency

### 2. pi_stress
**Purpose**: Tests priority inversion scenarios
**Usage**:
```bash
# Version 1.00 syntax
pi_stress --groups=10 --inversions=100 --duration=10
```
**Key Parameters**:
- `--groups`: Number of thread groups
- `--inversions`: Number of priority inversions to test
- `--duration`: Test duration in seconds

**Target**: ≤150μs maximum priority inversion latency

### 3. pmqtest
**Purpose**: Measures POSIX message queue latency
**Usage**:
```bash
# Version 1.00 syntax
pmqtest -t 5 -p 99
```
**Key Parameters**:
- `-t`: Number of threads
- `-p`: Priority level

**Target**: ≤200μs IPC message latency

### 4. ptsematest
**Purpose**: Tests POSIX semaphore performance
**Usage**:
```bash
ptsematest -t 5 -p 99
```
**Key Parameters**:
- `-t`: Number of threads
- `-p`: Priority level

### 5. hackbench
**Purpose**: Tests scheduler and IPC performance
**Usage**:
```bash
hackbench -pipe 1000 -process -loops 10000
```
**Key Parameters**:
- `-pipe`: Use pipe communication
- `-process`: Use processes instead of threads
- `-loops`: Number of test iterations

### 6. signaltest
**Purpose**: Measures signal latency
**Usage**:
```bash
signaltest -l 100000 -a -t -p 99
```
**Key Parameters**:
- `-l`: Number of loops
- `-a`: Use all CPUs
- `-t`: Use threads
- `-p`: Priority

### 7. svsematest
**Purpose**: Tests System V semaphore performance
**Usage**:
```bash
svsematest -t 5 -p 99
```
**Key Parameters**:
- `-t`: Number of threads
- `-p`: Priority level

### 8. pip_stress
**Purpose**: Tests pipe performance
**Usage**:
```bash
pip_stress -t 10 -s 128 -c 10 -m 200
```
**Key Parameters**:
- `-t`: Duration in seconds
- `-s`: Message size in bytes
- `-c`: Number of clients
- `-m`: Number of messages

### 9. rt-migrate-test
**Purpose**: Tests CPU migration performance
**Usage**:
```bash
rt-migrate-test -t 10 -i 1000
```
**Key Parameters**:
- `-t`: Test duration
- `-i`: Interval between migrations

### 10. sendme
**Purpose**: Signal testing utility
**Usage**:
```bash
sendme -p 99 -l 10000
```
**Key Parameters**:
- `-p`: Priority
- `-l`: Number of loops

### 11. sigwaittest
**Purpose**: Tests signal wait performance
**Usage**:
```bash
sigwaittest -t 10 -p 99
```
**Key Parameters**:
- `-t`: Test duration
- `-p`: Priority

## Version 1.00 Specific Notes

### Command Syntax Differences
- **pi_stress**: Uses `--groups=10 --inversions=100 --duration=10` (not `-t 10 -i 100 -l 1000`)
- **pmqtest**: Uses `-t 5 -p 99` (no `-D` parameter available)
- **All tools**: No `-D` parameter for duration in version 1.00

### Cross-Compilation for ARM64
The tools in this version have been cross-compiled from x86 to ARM64 architecture:
- Compiled binaries available in main source folder and: `rt-tests-1.0-aarch64.tar.gz`
- Build directory: `build_aarch64/`

### Installation Instructions
```bash
# Extract and install compiled binaries
tar -xzf rt-tests-1.0-aarch64.tar.gz (~25MB)
cd rt-tests-1.0-aarch64

# Copy all tools to system binary directory
sudo cp cyclictest pi_stress pmqtest ptsematest hackbench signaltest svsematest pip_stress rt-migrate-test sendme sigwaittest /usr/local/bin/

# Set executable permissions
sudo chmod +x /usr/local/bin/cyclictest /usr/local/bin/pi_stress /usr/local/bin/pmqtest /usr/local/bin/ptsematest /usr/local/bin/hackbench /usr/local/bin/signaltest /usr/local/bin/svsematest /usr/local/bin/pip_stress /usr/local/bin/rt-migrate-test /usr/local/bin/sendme /usr/local/bin/sigwaittest

# Verify installation
which cyclictest
cyclictest --help
```

### Alternative Installation
```bash
# Clone and CheckOut Version 1.0 from source

# For ARM64 cross-compilation
doc/third_tool/rt-tests/Makefile

# Install to local system
sudo make install
# Or manually copy:
# sudo cp build_aarch64/* /usr/local/bin/
# sudo chmod +x /usr/local/bin/*
```

```Dockerfile
# Install rt-tests 1.0 from source (docker matches embedded environment)
RUN wget https://git.kernel.org/pub/scm/utils/rt-tests/rt-tests.git/snapshot/rt-tests-1.0.tar.gz && \
    tar -xzf rt-tests-1.0.tar.gz && \
    cd rt-tests-1.0 && \
    make && \
    make install && \
    cd .. && \
    rm -rf rt-tests-1.0 rt-tests-1.0.tar.gz
```

### Embedded Environment Considerations
- **Root user**: Most tools require root privileges or run as root user
- **No sudo**: Embedded scripts use `--user root` in Docker instead of sudo
- **Minimal dependencies**: Only core tools included, no additional packages required

## Integration with Robot OS Test Framework

### 4 Target Time Values
These tools measure the 4 key real-time performance metrics:

1. **Interrupt Latency** (cyclictest) - Target: ≤150μs
2. **Scheduling Latency** (cyclictest) - Target: ≤50μs  
3. **Priority Inversion Latency** (pi_stress) - Target: ≤150μs
4. **IPC Message Latency** (pmqtest) - Target: ≤200μs

### Test Script Integration
The tools are integrated into the following test scripts:
- `scripts/test_1.5_linux_rt_perf_embedded_root.sh`
- `scripts/test_1.2_ipc_perf_embedded_root.sh`
- `specs/1_5_linux_rt_performance.spec`
- `specs/1_2_ipc_performance.spec`

### Docker Embedded Environment
```bash
# Run tests in Docker embedded environment
docker run --rm -it --privileged --user root \
  -v $(pwd):/workspace -w /workspace \
  robot-os-test-dev-embedded:latest \
  sh scripts/test_1.5_linux_rt_perf_embedded_root.sh
```

## Performance Interpretation

### cyclictest Output
```
T: 0 ( 3407) P:99 I:1000 C: 100000 Min:      7 Act:   10 Avg:   10 Max:      18
```
- **T**: Thread number
- **P**: Priority
- **I**: Interval in microseconds
- **C**: Loop count
- **Min/Act/Avg/Max**: Latency measurements in microseconds

### pi_stress Output
Look for lines containing "max latency" and "avg latency" values.

### pmqtest Output
Look for "Max" and "Avg" delay values in the output.

## Troubleshooting

### Common Issues
1. **Permission denied**: Run as root user or use `--user root` in Docker
2. **Command not found**: Ensure rt-tests binaries are in PATH
3. **Version mismatch**: Verify using version 1.00 syntax
4. **Missing tools**: Check if all 11 tools are compiled and available

### Version Detection
```bash
# Check rt-tests version
pmqtest --help 2>&1 | grep "V 1.00"
```

## References

- **Source Code**: `/home/shenli/Documents/Gitlab/rt-tests`
- **Compiled Binaries**: `rt-tests-1.0-aarch64.tar.gz`
- **Integration Scripts**: `scripts/test_*_embedded_root.sh`
- **Specifications**: `specs/1_5_linux_rt_performance.spec`

---

*Documentation Version: 0.1.0*  
*RT-Tests Version: 1.00*  
*Last Updated: 2025-01-24*
