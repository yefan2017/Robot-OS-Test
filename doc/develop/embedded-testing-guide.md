# Embedded Linux RT Performance Testing Guide

## Overview
This guide provides instructions for running real-time performance tests on embedded Linux devices with minimal tool availability.

## Available Scripts

### 1. IPC Performance Test Scripts

#### Root-Optimized Embedded IPC Test
**File:** `scripts/test_1.2_ipc_perf_embedded_root.sh`

**Requirements:**
- ✅ `cyclictest` (essential, requires root privileges)
- ✅ `stress` or `stress-ng` (optional, for stress testing)
- ✅ `pmqtest` (optional, for message queue testing)
- ✅ `pip_stress` (optional, for pipe testing)

**Features:**
- **Version Compatibility**: Automatic detection of rt-tests version (1.0 vs 1.5+)
- **No sudo required** - Assumes root user privileges
- POSIX shell compliant (works with `/bin/sh`)
- No external timeout dependency (uses shell-based timeout)
- Graceful degradation for missing tools
- Clear reporting of skipped tests
- Automatic results packaging
- Enhanced shared memory testing

**Use when:** Testing IPC performance on embedded devices as root user

#### Standard IPC Performance Test
**File:** `scripts/test_1.2_ipc_perf.sh`

**Requirements:**
- ✅ `cyclictest` (essential)
- ✅ `stress` (essential for stress testing)
- ✅ `pmqtest` (optional, for message queue testing)
- ✅ `pip_stress` (optional, for pipe testing)

**Features:**
- **Version Compatibility**: Automatic detection of rt-tests version
- Enhanced error handling and logging
- Comprehensive IPC mechanism testing
- Structured output format

**Use when:** Development and testing with full tool availability

### 2. Real-Time Performance Test Scripts

#### Root-Optimized Embedded Script (Recommended)
**File:** `scripts/test_1.5_linux_rt_perf_embedded_root.sh`

**Requirements:**
- ✅ `cyclictest` (essential, requires root privileges)
- ✅ `stress` (optional, for basic stress testing)

**Features:**
- **No sudo required** - Assumes root user privileges
- POSIX shell compliant (works with `/bin/sh`)
- No external timeout dependency (uses shell-based timeout)
- Graceful degradation for missing tools
- Clear reporting of skipped tests
- Automatic results packaging

**Use when:** Running as root user on embedded devices without sudo

#### Standard Embedded Script
**File:** `scripts/test_1.5_linux_rt_perf_embedded.sh`

**Requirements:**
- ✅ `cyclictest` (essential, requires sudo for real-time scheduling)
- ✅ `stress` (optional, for basic stress testing)
- ✅ `sudo` (required for cyclictest)

**Features:**
- POSIX shell compliant (works with `/bin/sh`)
- No external timeout dependency (uses shell-based timeout)
- Graceful degradation for missing tools
- Clear reporting of skipped tests
- Automatic results packaging

**Use when:** Running as non-root user with sudo privileges

#### Full-Featured Script
**File:** `scripts/test_1.5_linux_rt_perf.sh`

**Requirements:**
- ✅ `cyclictest` (essential)
- ✅ `pip_stress` (essential for IPC tests)
- ✅ `timeout` (essential)
- ✅ `stress-ng` (optional, for advanced stress testing)
- ✅ `perf` (optional, for flame graphs)

## Root User Requirements

### Critical: cyclictest Requires Root Privileges
**cyclictest needs root privileges for real-time scheduling.** Without root access, you'll see errors like:
```
Unable to change scheduling policy!
Probably missing capabilities, either run as root or increase RLIMIT_RTPRIO limits.
```

### Script Selection Guide

| Scenario | Recommended Script | Notes |
|----------|-------------------|-------|
| **IPC Testing as root** (no sudo) | `test_1.2_ipc_perf_embedded_root.sh` | IPC performance testing, assumes root privileges |
| **Real-time testing as root** (no sudo) | `test_1.5_linux_rt_perf_embedded_root.sh` | Real-time performance testing, assumes root privileges |
| **Running as non-root with sudo** | `test_1.5_linux_rt_perf_embedded.sh` | Requires sudo for cyclictest |
| **Development/testing** | `test_1.2_ipc_perf.sh` | Full IPC feature set |
| **Development/testing** | `test_1.5_linux_rt_perf.sh` | Full real-time feature set |

## Quick Start for Embedded Devices

### Step 1: Verify Tool Availability and Privileges
```bash
# Check user privileges
whoami
# Should show 'root' for embedded devices without sudo

# Check essential tools
command -v cyclictest && echo "✓ cyclictest available"
command -v stress && echo "✓ stress available" || echo "⚠ stress not available"

# Check for IPC tools (optional)
command -v pmqtest && echo "✓ pmqtest available" || echo "⚠ pmqtest not available"
command -v pip_stress && echo "✓ pip_stress available" || echo "❌ pip_stress not available"
```

### Step 2: Run IPC Performance Test (Recommended for Embedded)
```bash
# Make script executable
chmod +x scripts/test_1.2_ipc_perf_embedded_root.sh

# Run the IPC test as root
sh scripts/test_1.2_ipc_perf_embedded_root.sh
```

### Step 3: Run Real-Time Performance Test
```bash
# Make script executable
chmod +x scripts/test_1.5_linux_rt_perf_embedded_root.sh

# Run the real-time test as root
sh scripts/test_1.5_linux_rt_perf_embedded_root.sh
```

### Step 4: View Results
```bash
# Extract and view IPC results
tar -xzf ipc_perf_embedded_root_*.tar.gz
cat ipc_perf_embedded_root_*/results.log

# Extract and view real-time results
tar -xzf linux_rt_perf_embedded_root_*.tar.gz
cat linux_rt_perf_embedded_root_*/results.log
```

## Docker Test Simulation

### Embedded Simulation Environment
For development and testing, you can simulate embedded device testing using Docker with the new embedded-optimized Dockerfile:

```bash
# Build the embedded simulation environment
docker build -f docker/Dockerfile.dev-embedded -t robot-os-test-dev-embedded:latest .

# Test IPC performance with embedded simulation
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.2_ipc_perf_embedded_root.sh

# Test real-time performance with embedded simulation
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.5_linux_rt_perf_embedded_root.sh
```

### Key Features of Dockerfile.dev-embedded:
- **rt-tests 1.0 from source**: Matches embedded Linux environment
- **Version compatibility**: Tests work with both rt-tests 1.0 and 1.5+
- **Minimal dependencies**: Optimized for embedded system simulation
- **Root privileges**: No sudo required for testing

### Standard Development Environment
For general development testing with the standard environment:

```bash
# Test cyclictest with root privileges in Docker
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest cyclictest -m -p90 -h1000 -l1000 -i200 -D5 -q

# Run full root-optimized script in Docker
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev:latest sh scripts/test_1.5_linux_rt_perf_embedded_root.sh
```

## What Gets Tested

### With Embedded Script:
- ✅ **Interrupt latency** (cyclictest)
- ✅ **Scheduling latency** (cyclictest)
- ✅ **Basic stress test** (if stress available)
- ✅ **System information collection**

### Skipped in Embedded Script:
- ⚠ **Priority inversion test** (requires pip_stress)
- ⚠ **IPC message latency test** (requires pip_stress)
- ⚠ **Flame graph generation** (requires perf/stress-ng)

## Tool Installation for Embedded Devices

### Essential Tools
```bash
# Install rt-tests (includes cyclictest)
# Debian/Ubuntu:
sudo apt-get install rt-tests

# Yocto/OpenEmbedded:
# Add to local.conf: IMAGE_INSTALL_append = " rt-tests"

# Buildroot:
# Select: Target packages -> Hardware handling -> rt-tests
```

### Optional Tools
```bash
# Install stress tool
# Debian/Ubuntu:
sudo apt-get install stress

# Yocto/OpenEmbedded:
# Add to local.conf: IMAGE_INSTALL_append = " stress"
```

## Script Features

### Embedded-Optimized Features:
- **Shell-based timeout**: No external timeout dependency
- **Graceful degradation**: Continues when optional tools missing
- **Clear reporting**: Shows exactly what was tested vs skipped
- **POSIX compliance**: Works with minimal `/bin/sh`
- **Automatic packaging**: Results automatically tar.gz packaged

### Error Handling:
- **Missing cyclictest**: Script exits immediately
- **Missing stress**: Test skipped with clear warning
- **Missing pip_stress**: IPC tests skipped with explanation
- **Missing timeout**: Uses shell-based alternative

## Expected Output

### Successful Run:
```
=== Test Completed ===
Results packaged: linux_rt_perf_embedded_20251027_154103.tar.gz
Available tools used: cyclictest + stress
Skipped tests: Priority inversion, IPC latency, Flame graphs
```

### Results Include:
- Interrupt latency measurements (μs)
- Scheduling latency measurements (μs)
- System information
- Tool availability report
- Skipped tests explanation

## Troubleshooting

### Common Issues:

1. **Permission denied**
   ```bash
   sudo sh scripts/test_1.5_linux_rt_perf_embedded.sh
   ```

2. **cyclictest not found**
   ```bash
   # Install rt-tests package
   sudo apt-get install rt-tests
   ```

3. **Script stops early**
   - Check for missing essential tools
   - Verify cyclictest is installed and in PATH

4. **Timeout issues**
   - Embedded script uses shell-based timeout
   - No external timeout dependency

## Performance Interpretation

### Latency Values:
- **< 10μs**: Excellent real-time performance
- **10-50μs**: Good real-time performance  
- **50-100μs**: Acceptable for many applications
- **> 100μs**: May need optimization

### Stress Test Results:
- Compare latency under load vs baseline
- Look for significant latency increases
- Check for missed deadlines

## Next Steps

1. **Run baseline tests** without system load
2. **Add stress testing** if stress tool available
3. **Compare results** across different system states
4. **Optimize system** based on latency measurements

## Support

For issues with the embedded-optimized script:
1. Check tool availability with `command -v toolname`
2. Verify script syntax with `sh -n scriptname`
3. Check system logs for permission issues
4. Review generated results.log for detailed information
