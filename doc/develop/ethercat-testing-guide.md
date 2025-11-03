# EtherCAT Performance Testing Guide

## Overview
This guide provides instructions for running EtherCAT IGH 1.5.3 performance tests in simulation/loopback mode on embedded Linux devices and development environments.

## Available Scripts

### 1. EtherCAT Extreme Performance Test (test_1.3)
**File:** `scripts/test_1.3_ethercat_perf.sh`

**Requirements:**
- ✅ EtherCAT IGH 1.5.3 installed
- ✅ Standard shell utilities
- ✅ Virtual network interface support
- ✅ No real-time kernel required (simulation mode)

**Features:**
- **Extreme performance testing**: Focus on latency and P99 response time
- **Simulation mode**: Works without real EtherCAT hardware
- **High-precision timing**: Nanosecond-level measurements
- **Statistical analysis**: P99 latency calculation
- **Comprehensive reporting**: Results.log and markdown reports

**Use when:** Testing EtherCAT extreme performance requirements (P99 latency <15μs)

### 2. EtherCAT General Performance Test (test_1.7)
**File:** `scripts/test_1.7_ethercat_performance.sh`

**Requirements:**
- ✅ EtherCAT IGH 1.5.3 installed
- ✅ Standard shell utilities
- ✅ Virtual network interface support
- ✅ No real-time kernel required (simulation mode)

**Features:**
- **Comprehensive testing**: All performance metrics (cycle time, response time, jitter, bandwidth)
- **Multi-metric analysis**: Cycle time stability, response time, communication jitter
- **Bandwidth simulation**: Network performance testing
- **Statistical reporting**: Percentile analysis and requirement verification
- **Simulation mode**: Works without real hardware

**Use when:** Testing all EtherCAT performance requirements (cycle time, response time, jitter, bandwidth)

## EtherCAT Development Environment

### EtherCAT Development Docker Image (Simulation Mode)
**File:** `docker/Dockerfile.dev-ethercat`

**Technical Features & Optimizations:**

#### ✅ Multi-stage Build Architecture
- **Builder stage**: Full build environment with kernel headers and build tools
- **Runtime stage**: Minimal image with only EtherCAT master and runtime dependencies
- **Size reduction**: Build tools removed from final image
- **Security**: Reduced attack surface

#### ✅ EtherCAT IGH 1.5.3 from Source
- **Source**: Local GitLab repository (stable-1.5 branch)
- **Build system**: Autotools (./bootstrap, ./configure, make)
- **Optimized compilation**: Parallel builds and optimized flags
- **User-space tools only**: No kernel modules required for simulation
- **Fixed build issues**: Permission handling and dependency resolution

#### ✅ Simulation Mode Focus
- **Virtual interfaces**: Dummy network interfaces for testing
- **No real-time kernel**: Compatible with standard kernels
- **Loopback testing**: Self-contained testing environment
- **Performance simulation**: Realistic timing measurements

#### ✅ Enhanced Testing Framework
- **Health checks**: EtherCAT tool verification
- **Performance testing**: Comprehensive metrics collection
- **Automated reporting**: Structured results and analysis
- **Error handling**: Graceful degradation in simulation mode

#### ✅ Build Process Success
- **Local repository**: Uses local `/home/shenli/Documents/Gitlab/ethercat` instead of GitLab cloning
- **Fixed permissions**: Bootstrap and configure scripts properly set to executable
- **User-space focus**: Configured with `--disable-kernel` for simulation-only builds
- **Size optimization**: Final image size 1.22GB with all dependencies
- **Verified functionality**: EtherCAT tools working at `/usr/local/bin/ethercat`

## Quick Start for Simulation Testing

### Step 1: Build EtherCAT Docker Environment
```bash
# Build the EtherCAT development environment
docker build -f docker/Dockerfile.dev-ethercat -t robot-os-test-dev-ethercat:latest .

# Verify EtherCAT installation
docker run --rm robot-os-test-dev-ethercat:latest ethercat-test
```

### Step 2: Run Extreme Performance Test (test_1.3)
```bash
# Run extreme performance test (latency focus)
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.3_ethercat_perf.sh
```

### Step 3: Run General Performance Test (test_1.7)
```bash
# Run general performance test (all metrics)
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.7_ethercat_performance.sh
```

### Step 4: View Results
```bash
# View the latest test reports
ls -la ethercat_*/test_report.md
cat ethercat_extreme_*/test_report.md
cat ethercat_general_*/test_report.md
```

## Docker Test Environment

### EtherCAT Development Environment
For consistent EtherCAT testing, use the dedicated Docker image:

```bash
# Build the EtherCAT development environment
docker build -f docker/Dockerfile.dev-ethercat -t robot-os-test-dev-ethercat:latest .

# Run health check in Docker
docker run --rm robot-os-test-dev-ethercat:latest ethercat-test

# Run simulation setup
docker run --rm robot-os-test-dev-ethercat:latest ethercat-sim

# Run performance tests
docker run --rm robot-os-test-dev-ethercat:latest ethercat-perf all

# Interactive shell with EtherCAT environment
docker run -it robot-os-test-dev-ethercat:latest
```

### Key Features of Dockerfile.dev-ethercat:
- **EtherCAT IGH 1.5.3 from source**: Exact version control
- **Simulation mode**: No real hardware required
- **Virtual network interfaces**: Dummy interfaces for testing
- **Performance monitoring**: Built-in testing framework
- **Shell integration**: Convenient aliases for testing

## What Gets Tested

### With EtherCAT Extreme Performance Script (test_1.3):
- ✅ **EtherCAT installation** (tools and version)
- ✅ **Simulation environment** (virtual interfaces)
- ✅ **Master initialization** (simulation mode)
- ✅ **Latency performance** (P99 measurement)
- ✅ **Cycle time stability** (500μs target)
- ✅ **Performance requirements** (P99 <15μs)

### With EtherCAT General Performance Script (test_1.7):
- ✅ **EtherCAT installation** (tools and version)
- ✅ **Simulation environment** (virtual interfaces)
- ✅ **Cycle time stability** (<1ms requirement)
- ✅ **Response time** (<50μs requirement)
- ✅ **Communication jitter** (<20μs requirement)
- ✅ **Network bandwidth** (>100Mbps requirement)

### Test Components:
- **EtherCAT Master**: Simulation initialization and operation
- **PDO Exchange**: Process data object simulation
- **Timing Measurements**: High-precision latency and cycle time
- **Statistical Analysis**: Percentile calculations and jitter
- **Performance Verification**: Requirement compliance checking

## EtherCAT Installation for Simulation

### From Source (Recommended for Development)
```bash
# Install dependencies
apt-get update && apt-get install -y \
    build-essential autoconf automake libtool pkg-config \
    linux-headers-generic git net-tools iproute2 ethtool

# Clone and build EtherCAT IGH 1.5.3
git clone https://gitlab.com/etherlab.org/ethercat.git
cd ethercat && git checkout stable-1.5

# Build with autotools
./bootstrap
./configure --prefix=/usr/local --enable-cycles --enable-debug --enable-tool
make -j$(nproc)
make install

# Build kernel modules
make modules
make modules_install
```

### Environment Setup
```bash
# Add to ~/.bashrc or environment
export PATH=/usr/local/bin:$PATH
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
export EC_SIMULATION=1
```

## Script Features

### Extreme Performance Test Features (test_1.3):
- **Latency focus**: P99 response time measurement
- **High-precision timing**: Nanosecond-level accuracy
- **Statistical analysis**: Comprehensive percentile calculations
- **Simulation mode**: No hardware dependencies
- **Automated reporting**: Structured results and analysis

### General Performance Test Features (test_1.7):
- **Multi-metric testing**: All performance requirements
- **Cycle time analysis**: Stability and jitter measurement
- **Response time testing**: Single slave communication
- **Bandwidth simulation**: Network performance
- **Requirement verification**: Automated compliance checking

## Expected Output

### Successful Extreme Performance Test:
```
=== EtherCAT Extreme Performance Test (test_1.3) ===
Testing EtherCAT IGH 1.5.3 with focus on latency
Target: P99 latency <15μs (simulation mode)

Step 1: Verifying EtherCAT installation...
✓ EtherCAT tools found
✓ EtherCAT version check passed

Step 2: Setting up simulation environment...
✓ Simulation environment configured
  - Cycle time: 500μs
  - PDO size: 32 bytes
  - Virtual interface: eth_sim

Step 3: Testing EtherCAT master initialization...
✓ EtherCAT master initialized successfully

Step 4: Running latency performance test...
Measuring PDO exchange latency (1000 iterations)...
  Completed 1000/1000 iterations...
✓ Latency measurements completed

Step 5: Analyzing latency statistics...
Latency Statistics:
  Count: 1000
  Average: 15234.56 ns (15.235 μs)
  Min: 12005 ns (12.005 μs)
  Max: 23456 ns (23.456 μs)
  Std Dev: 2345.67 ns (2.346 μs)
  P50: 15023 ns (15.023 μs)
  P90: 16789 ns (16.789 μs)
  P95: 17890 ns (17.890 μs)
  P99: 19876 ns (19.876 μs)

Step 6: Verifying performance requirements...
  Target P99 latency: <15μs
  Measured P99 latency: 19.876μs
⚠ P99 latency requirement not met (simulation mode)

=== Extreme Performance Test Completed ===
Results saved to: ethercat_extreme_20251103_161234/
```

### General Performance Test Results:
```
=== EtherCAT General Performance Test (test_1.7) ===
Testing EtherCAT IGH 1.5.3 with comprehensive metrics
Targets: Cycle time <1ms, Response time <50μs, Jitter <20μs, Bandwidth >100Mbps

Step 1: Verifying EtherCAT installation...
✓ EtherCAT tools found
✓ EtherCAT version check passed

Step 2: Setting up simulation environment...
✓ Simulation environment configured
  - Cycle time: 900μs
  - PDO size: 128 bytes
  - Virtual interface: eth_sim

Step 3: Testing cycle time stability...
Measuring cycle time consistency (1000 cycles)...
  Completed 1000/1000 cycles...
Cycle Time Statistics:
  Target: 900000 ns (900 μs)
  Count: 1000
  Average: 901234 ns (901.234 μs)
  Min: 890123 ns (890.123 μs)
  Max: 912345 ns (912.345 μs)
  Std Dev (Jitter): 5678 ns (5.678 μs)
  P99: 908765 ns (908.765 μs)

Step 4: Testing communication response time...
Measuring response time with single slave simulation (1000 iterations)...
  Completed 1000/1000 iterations...
Response Time Statistics:
  Count: 1000
  Average: 35432.10 ns (35.432 μs)
  Min: 32005 ns (32.005 μs)
  Max: 41234 ns (41.234 μs)
  Std Dev: 2345.67 ns (2.346 μs)
  P50: 35234 ns (35.234 μs)
  P90: 37890 ns (37.890 μs)
  P95: 38901 ns (38.901 μs)
  P99: 40123 ns (40.123 μs)

Step 5: Testing network bandwidth...
Simulating network bandwidth measurement...
Simulated bandwidth: 850 Mbps
Target bandwidth: >100 Mbps
✓ Bandwidth requirement met

Step 6: Verifying performance requirements...
  Target minimum cycle time: <1ms (1000μs)
  Measured minimum cycle time: 890.123μs
✓ Minimum cycle time requirement met

  Target P99 response time: <50μs
  Measured P99 response time: 40.123μs
✓ P99 response time requirement met

  Target communication jitter: <20μs
  Measured communication jitter: 5.678μs
✓ Communication jitter requirement met

  Target network bandwidth: >100Mbps
  Simulated network bandwidth: 850Mbps
✓ Network bandwidth requirement met

=== General Performance Test Completed ===
Results saved to: ethercat_general_20251103_161456/
```

## Docker Integration

### Pure Shell Testing Pipeline:
```bash
# Run comprehensive performance test (pure shell)
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.3_ethercat_perf.sh

# Run general performance test (pure shell)
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /app/scripts/test_1.7_ethercat_performance.sh

# Run all tests
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest sh -c "/app/scripts/test_1.3_ethercat_perf.sh && echo '---' && /app/scripts/test_1.7_ethercat_performance.sh"
```

### Interactive Testing Environment:
```bash
# Interactive shell with EtherCAT environment
docker run --rm -it -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest /bin/bash

# Inside container, run tests manually:
# ./app/scripts/test_1.3_ethercat_perf.sh
# ./app/scripts/test_1.7_ethercat_performance.sh
# ethercat-test
# ethercat-sim
```

## Performance Interpretation

### Latency Values (Simulation Mode):
- **< 10μs**: Excellent simulation performance
- **10-20μs**: Good simulation performance
- **20-30μs**: Acceptable for many applications
- **> 30μs**: May need optimization

### Cycle Time Values:
- **< 500μs**: Excellent cycle time performance
- **500-1000μs**: Good cycle time performance
- **> 1000μs**: May need optimization

### Jitter Values:
- **< 5μs**: Excellent timing stability
- **5-10μs**: Good timing stability
- **10-20μs**: Acceptable stability
- **> 20μs**: May need optimization

## Test Scenarios

### Basic Communication Test:
```bash
# Test basic EtherCAT functionality
docker run --rm robot-os-test-dev-ethercat:latest ethercat-test
```

### Performance Benchmark:
```bash
# Run the full performance test suite
docker run --rm -v $(pwd)/scripts:/app/scripts robot-os-test-dev-ethercat:latest sh -c "/app/scripts/test_1.3_ethercat_perf.sh && /app/scripts/test_1.7_ethercat_performance.sh"
```

### Health Monitoring:
```bash
# Quick health check
docker run --rm robot-os-test-dev-ethercat:latest ethercat-test
```

## Integration with Existing Tests

### Combined Testing:
```bash
# Run all performance tests
./scripts/test_1.2_ipc_perf_embedded_root.sh  # IPC performance
./scripts/test_1.3_ethercat_perf.sh           # EtherCAT extreme performance
./scripts/test_1.4_fastdds_perf.sh            # FastDDS performance
./scripts/test_1.7_ethercat_performance.sh    # EtherCAT general performance
./scripts/test_1.5_linux_rt_perf_embedded_root.sh  # Real-time performance
```

### Docker Integration:
```bash
# Test EtherCAT in embedded simulation
docker run --rm -it --privileged --user root \
  -v $(pwd):/workspace -w /workspace \
  robot-os-test-dev-ethercat:latest \
  sh scripts/test_1.3_ethercat_perf.sh
```

## Next Steps

1. **Run baseline tests** without system load
2. **Test with real control algorithms** using actual PDO data
3. **Scale testing** with multiple virtual slaves
4. **Network testing** across multiple devices when available
5. **Integration testing** with existing IPC and RT tests

## Support

For issues with EtherCAT testing:
1. Check EtherCAT installation with health check script
2. Verify environment variables are set correctly
3. Check system logs for module loading issues
4. Review generated test reports for detailed information
5. Ensure virtual network interfaces are properly configured

## References

- [EtherCAT IGH Documentation](https://docs.etherlab.org/ethercat/1.5/doxygen/index.html)
- [EtherCAT GitLab Repository](https://gitlab.com/etherlab.org/ethercat)
- [EtherLab Website](http://etherlab.org/en/ethercat)
