# FastDDS Performance Testing Guide

## Overview
This guide provides instructions for running FastDDS 2.6.1 performance tests on embedded Linux devices and development environments.

## Available Scripts

### 1. FastDDS Performance Test Script (Python-based)
**File:** `scripts/test_1.4_fastdds_perf.sh`

**Requirements:**
- ✅ FastDDS 2.6.1 installed
- ✅ Python 3 with fastdds bindings
- ✅ pkg-config for library detection
- ✅ Standard shell utilities

**Features:**
- **Comprehensive testing**: Library verification, Python bindings, performance testing
- **Automatic reporting**: Generates timestamped test reports
- **Performance metrics**: Latency, throughput, and message rate measurements
- **Error handling**: Graceful degradation with clear error reporting
- **POSIX shell compliant**: Works with `/bin/sh`

**Use when:** Testing FastDDS installation and performance on development systems

### 2. FastDDS Pure Shell/C++ Test Pipeline (Enhanced)
**Files:** 
- `tests/test_arm64_fastdds/test_fastdds_performance.sh` - Comprehensive performance testing
- `tests/test_arm64_fastdds/test_fastdds_simple.sh` - Simple functional testing
- `tests/test_arm64_fastdds/fastdds_test_publisher.cpp` - Enhanced C++ publisher
- `tests/test_arm64_fastdds/fastdds_test_subscriber.cpp` - Enhanced C++ subscriber

**Requirements:**
- ✅ FastDDS 2.6.1 installed
- ✅ C++ compiler (g++)
- ✅ Standard shell utilities
- ✅ No Python dependencies required

**Features:**
- **Pure shell/C++ solution**: No Python dependencies
- **Library verification**: ldconfig and manual library detection
- **Performance metrics**: Latency, throughput, message rate measurements
- **Concurrent testing**: Publisher-subscriber communication testing
- **Automatic reporting**: Generates results.log and comprehensive reports
- **Docker compatible**: Works in FastDDS Docker environment
- **Graceful degradation**: Handles missing pkg-config gracefully

**Use when:** Testing FastDDS on systems without Python bindings or requiring pure C++ testing

### 3. FastDDS C++ Test Script (ARM64 Embedded)
**File:** `tests/test_arm64_fastdds/test_fastdds_cpp.sh`

**Requirements:**
- ✅ FastDDS 2.6.1 installed
- ✅ C++ compiler (g++)
- ✅ CMake
- ✅ pkg-config for library detection

**Features:**
- **C++ native testing**: No Python dependencies
- **ARM64 optimized**: Designed for embedded Linux
- **Automatic building**: Builds test programs automatically
- **Binary deployment**: Copies built binaries for deployment
- **POSIX shell compliant**: Works with `/bin/sh`

**Use when:** Testing FastDDS on ARM64 embedded devices with Python 3.5.5

### 3. FastDDS Health Check Script
**File:** `scripts/fastdds_health_check.py`

**Requirements:**
- ✅ FastDDS Python bindings
- ✅ Python 3

**Features:**
- **Quick verification**: Fast installation health check
- **Docker compatible**: Used for container health monitoring
- **Comprehensive testing**: DomainParticipant, Publisher, Subscriber functionality
- **Error reporting**: Clear success/failure indicators

**Use when:** Quick verification of FastDDS installation or Docker health checks

## FastDDS Development Environment

### FastDDS Development Docker Image (Optimized)
**File:** `docker/Dockerfile.dev-fastdds`

**Technical Features & Optimizations:**

#### ✅ Multi-stage Build Architecture
- **Builder stage**: Full build environment with all dependencies
- **Runtime stage**: Minimal image with only runtime libraries
- **Size reduction**: Build tools removed from final image
- **Security**: Reduced attack surface

#### ✅ Optional Python Bindings (v1.1.0)
- **Primary target**: FastDDS 2.6.1 build and installation
- **Optional component**: Python bindings as secondary feature
- **Graceful degradation**: Build continues even if Python bindings fail
- **Version compatibility**: Fast-DDS-python v1.1.0 for CMake compatibility

#### ✅ Build Performance Optimizations
- **Parallel compilation**: `-j$(nproc)` for all build steps
- **Layer caching**: Grouped operations for better Docker cache utilization
- **Dependency optimization**: Single-layer dependency installation
- **Git clone strategy**: Faster than wget for source acquisition

#### ✅ Enhanced Verification System
- **Adaptive health checks**: Scripts handle missing Python bindings gracefully
- **Comprehensive testing**: Library verification, pkg-config, Python bindings
- **Fallback mechanisms**: Health checks work with or without Python components
- **Clear reporting**: Detailed success/failure indicators

#### ✅ Fixed Issues & Improvements
- **Environment variable fixes**: Resolved undefined variable warnings
- **CMake version compatibility**: Python bindings v1.1.0 compatible with CMake 3.16
- **Build context warnings**: Fixed COPY operations with proper context

**Use when:** Creating consistent, optimized FastDDS development and testing environments

### FastDDS Repository Versions (from fastrtps.repos)

The following versions are used for FastDDS 2.6.1 as specified in the `fastrtps.repos` file:

| Repository | Version | URL |
|------------|---------|-----|
| **foonathan_memory_vendor** | v1.2.1 | `https://github.com/eProsima/foonathan_memory_vendor.git` |
| **Fast-CDR** | v1.0.24 | `https://github.com/eProsima/Fast-CDR.git` |
| **Fast-DDS** | v2.6.1 | `https://github.com/eProsima/Fast-DDS.git` |
| **Fast-DDS-Gen** | v2.1.2 | `https://github.com/eProsima/Fast-DDS-Gen.git` |
| **IDL-Parser** | v1.2.0 | `https://github.com/eProsima/IDL-Parser.git` |

**Note:** These exact versions ensure compatibility and stability for FastDDS 2.6.1.

## Quick Start for Embedded Devices

### Step 1: Verify FastDDS Installation
```bash
# Check FastDDS libraries
ldconfig -p | grep fastrtps && echo "✓ FastRTPS library found"

# Test pkg-config
pkg-config --exists fastrtps && echo "✓ FastDDS pkg-config working"

# Test Python bindings
python3 -c "import fastdds; print('✓ Python bindings working')"
```

### Step 2: Run FastDDS Health Check
```bash
# Make script executable
chmod +x scripts/fastdds_health_check.py

# Run health check
python3 scripts/fastdds_health_check.py
```

### Step 3: Run Full Performance Test
```bash
# Make script executable
chmod +x scripts/test_1.4_fastdds_perf.sh

# Run the performance test
sh scripts/test_1.4_fastdds_perf.sh
```

### Step 4: View Results
```bash
# View the latest test report
ls -la fastdds_perf_*/test_report.md
cat fastdds_perf_*/test_report.md
```

## Docker Test Environment

### FastDDS Development Environment
For consistent FastDDS testing, use the dedicated Docker image:

```bash
# Build the FastDDS development environment
docker build -f docker/Dockerfile.dev-fastdds -t robot-os-test-dev-fastdds:latest .

# Run health check in Docker
docker run --rm robot-os-test-dev-fastdds:latest fastdds-health

# Run performance test in Docker
docker run --rm robot-os-test-dev-fastdds:latest fastdds-perf

# Interactive shell with FastDDS environment
docker run -it robot-os-test-dev-fastdds:latest
```

### Key Features of Dockerfile.dev-fastdds:
- **FastDDS 2.6.1 from source**: Exact version control
- **Required dependencies**: foonathan_memory_vendor, Fast-CDR, tinyxml2
- **Python bindings**: Ready for testing
- **Health monitoring**: Built-in health checks
- **Shell integration**: Convenient aliases for testing

## What Gets Tested

### With FastDDS Performance Script:
- ✅ **Library verification** (ldconfig, pkg-config)
- ✅ **Python bindings** (import and basic functionality)
- ✅ **Basic components** (DomainParticipant, Publisher, Subscriber)
- ✅ **Performance metrics** (latency, throughput, message rate)
- ✅ **Error handling** (graceful degradation)

### Test Components:
- **DomainParticipant**: Core DDS entity creation
- **Publisher**: Message publishing capability
- **Subscriber**: Message subscription capability
- **Performance**: Message processing latency and throughput
- **Cleanup**: Proper resource management

## FastDDS Installation for Embedded Devices

### From Source (Recommended)
```bash
# Install dependencies
apt-get update && apt-get install -y \
    cmake g++ git libssl-dev libasio-dev libtinyxml2-dev pkg-config

# Build foonathan_memory_vendor
git clone https://github.com/eProsima/foonathan_memory_vendor.git
cd foonathan_memory_vendor && mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=/usr/local -DCMAKE_BUILD_TYPE=Release
cmake --build . --target install

# Build FastDDS 2.6.1
git clone https://github.com/eProsima/Fast-DDS.git
cd Fast-DDS && git checkout v2.6.1
mkdir build && cd build
cmake .. \
    -DCMAKE_INSTALL_PREFIX=/usr/local \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON \
    -DCOMPILE_EXAMPLES=ON \
    -DCMAKE_PREFIX_PATH=/usr/local \
    -DSECURITY=ON \
    -DNO_TLS=OFF
cmake --build . --target install -j$(nproc)

# Install Python bindings
pip install fastdds
```

### Environment Setup
```bash
# Add to ~/.bashrc or environment
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
export PKG_CONFIG_PATH=/usr/local/lib/pkgconfig:$PKG_CONFIG_PATH
export CMAKE_PREFIX_PATH=/usr/local:$CMAKE_PREFIX_PATH
```

## Script Features

### Performance Test Features:
- **Comprehensive testing**: Multiple test phases
- **Automatic reporting**: Structured test reports
- **Performance metrics**: Real performance measurements
- **Error handling**: Clear failure reporting
- **POSIX compliance**: Works with minimal `/bin/sh`

### Health Check Features:
- **Quick verification**: Fast installation check
- **Docker compatible**: Health check endpoint
- **Comprehensive**: Tests all major components
- **Cleanup**: Proper resource management

## Expected Output

### Successful Health Check:
```
=== FastDDS Health Check ===
✓ FastDDS Python module imported successfully
✓ DomainParticipant created successfully
✓ Publisher created successfully
✓ Subscriber created successfully
✓ All components cleaned up successfully
=== Health Check Complete ===
```

### Performance Test Results:
```
Performance Results:
  Total messages: 1000
  Total time: 1.234s
  Messages per second: 810.4
  Average latency: 1.234ms
  Min latency: 1.001ms
  Max latency: 2.345ms
```

### Comprehensive Health Check Output:
```
=== FastDDS Comprehensive Health Check ===

1. Library availability...
	libfastrtps.so.2.6 (libc6,x86-64) => /usr/local/lib/libfastrtps.so.2.6
	libfastrtps.so (libc6,x86-64) => /usr/local/lib/libfastrtps.so
	libfastcdr.so.1 (libc6,x86-64) => /usr/local/lib/libfastcdr.so.1
	libfastcdr.so (libc6,x86-64) => /usr/local/lib/libfastcdr.so
✓ Core libraries found
2. pkg-config verification...
✗ FastDDS pkg-config failed
3. Python bindings...
⚠ Python bindings not available - skipping
4. Basic DDS functionality...
⚠ Python bindings not available - skipping DDS functionality test
=== Health Check Complete ===
```

### Docker Build Refinement Plan:
- [x] **Multi-stage build architecture** - Separate build and runtime stages
- [x] **Optional Python bindings** - Make Python bindings optional with graceful degradation
- [x] **Build performance optimization** - Parallel compilation and better caching
- [x] **Enhanced verification system** - Adaptive health checks for all scenarios
- [x] **Environment variable fixes** - Resolve undefined variable warnings
- [x] **CMake version compatibility** - Use Fast-DDS-python v1.1.0 for compatibility
- [ ] **Future: pkg-config integration** - Improve pkg-config support for library detection
- [ ] **Future: ARM64 optimization** - Add ARM64-specific build optimizations
- [ ] **Future: Security hardening** - Additional security measures for production use

## Troubleshooting

### Common Issues:

1. **Library not found**
   ```bash
   # Check library paths
   echo $LD_LIBRARY_PATH
   ldconfig -p | grep fastrtps
   ```

2. **Python import error**
   ```bash
   # Check Python installation
   python3 -c "import fastdds; print(fastdds.__file__)"
   ```

3. **Build failures**
   - Verify all dependencies are installed
   - Check CMake configuration
   - Ensure sufficient disk space

4. **Permission issues**
   ```bash
   # May need root for system installation
   sudo make install
   ```

## Performance Interpretation

### Latency Values:
- **< 1ms**: Excellent DDS performance
- **1-5ms**: Good DDS performance  
- **5-10ms**: Acceptable for many applications
- **> 10ms**: May need optimization

### Throughput Values:
- **> 1000 msg/s**: Excellent throughput
- **500-1000 msg/s**: Good throughput
- **< 500 msg/s**: May need optimization

## Test Scenarios

### Basic Communication Test:
```bash
# Test basic publisher/subscriber functionality
python3 -c "
import fastdds
participant = fastdds.DomainParticipant(0)
publisher = participant.create_publisher()
subscriber = participant.create_subscriber()
print('Basic communication test passed')
"
```

### Performance Benchmark:
```bash
# Run the full performance test
./scripts/test_1.4_fastdds_perf.sh
```

### Health Monitoring:
```bash
# Quick health check
python3 scripts/fastdds_health_check.py
```

## Integration with Existing Tests

### Combined Testing:
```bash
# Run all performance tests
./scripts/test_1.2_ipc_perf_embedded_root.sh  # IPC performance
./scripts/test_1.4_fastdds_perf.sh           # FastDDS performance
./scripts/test_1.5_linux_rt_perf_embedded_root.sh  # Real-time performance
```

### Docker Integration:

#### Python-based Testing:
```bash
# Test FastDDS in embedded simulation
docker run --rm -it --privileged --user root \
  -v $(pwd):/workspace -w /workspace \
  robot-os-test-dev-fastdds:latest \
  sh scripts/test_1.4_fastdds_perf.sh
```

#### Pure Shell/C++ Testing Pipeline:
```bash
# Run comprehensive performance test (pure shell/C++)
docker run --rm -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized ./test_fastdds_performance.sh

# Run simple functional test (pure shell/C++)
docker run --rm -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized ./test_fastdds_simple.sh

# Run individual C++ test programs
docker run --rm -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized g++ -std=c++11 -o fastdds_test_publisher fastdds_test_publisher.cpp -lfastrtps -lfastecdr

# Test compiled publisher
docker run --rm -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized ./fastdds_test_publisher 10

# Test compiled subscriber
docker run --rm -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized ./fastdds_test_subscriber 5
```

#### Interactive Testing Environment:
```bash
# Interactive shell with FastDDS environment and test files
docker run --rm -it -v $(pwd)/tests/test_arm64_fastdds:/workspace -w /workspace \
  test-fastdds-optimized /bin/bash

# Inside container, run tests manually:
# ./test_fastdds_simple.sh
# ./test_fastdds_performance.sh
# g++ -std=c++11 -o test_publisher fastdds_test_publisher.cpp -lfastrtps -lfastecdr
# ./test_publisher 15
```

## Next Steps

1. **Run baseline tests** without system load
2. **Test with real control algorithms** using control topics
3. **Scale testing** with multiple publishers/subscribers
4. **Network testing** across multiple devices
5. **Integration testing** with existing IPC and RT tests

## Support

For issues with FastDDS testing:
1. Check FastDDS installation with health check script
2. Verify environment variables are set correctly
3. Check system logs for library loading issues
4. Review generated test reports for detailed information
5. Ensure all dependencies are properly installed

## References

- [FastDDS Documentation](https://fast-dds.docs.eprosima.com/)
- [FastDDS GitHub Repository](https://github.com/eProsima/Fast-DDS)
- [foonathan_memory_vendor](https://github.com/eProsima/foonathan_memory_vendor)
