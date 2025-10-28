# IPC Performance Test Documentation (1.2)

## Overview

The IPC (Inter-Process Communication) Performance Test verifies that the microsystem-level feedback response time is less than 15μs. This test validates three key IPC mechanisms available in Linux systems: Message Queues, Pipes, and Shared Memory.

## Test Requirements

- **Target Performance**: P99 latency < 15μs
- **IPC Mechanisms**: Message Queues, Pipes, Shared Memory
- **Test Environment**: Linux systems with real-time capabilities
- **Tools Required**: cyclictest, stress/stress-ng, pmqtest, pip_stress

## IPC Mechanisms Tested

### 1. Message Queues (POSIX)
- **Tool**: `pmqtest` from rt-tests suite
- **Test Parameters**:
  - Message sizes: 64B, 128B, 256B, 512B, 1024B
  - Priority: 99 (highest real-time priority)
  - Threads: 5 concurrent threads
  - Duration: 5 seconds per message size
- **Metrics Collected**:
  - Average latency (μs)
  - Maximum latency (μs)
  - Latency distribution

### 2. Pipes
- **Tool**: `pip_stress`
- **Test Parameters**:
  - Message size: 128 bytes
  - Threads: 10 concurrent threads
  - Messages: 200 messages per thread
  - Duration: Variable based on system performance
- **Metrics Collected**:
  - Throughput (messages/second)
  - Latency distribution
  - Error rates

### 3. Shared Memory
- **Verification Method**: System capability check and performance testing
- **Test Parameters**:
  - Directory: `/dev/shm/` accessibility
  - File operations: Create, read, write verification
  - Memory mapping performance: 64KB to 1MB sizes
  - Synchronization mechanisms: Named semaphores
- **Metrics Collected**:
  - Shared memory segment availability
  - Access permissions
  - Directory listing
  - Memory mapping performance (throughput)
  - Synchronization mechanism availability

## Test Scripts

### Standard Version
- **File**: `scripts/test_1.2_ipc_perf.sh`
- **Requirements**: Standard Linux environment with sudo privileges
- **Features**:
  - Comprehensive IPC mechanism testing
  - System information collection
  - Performance threshold validation
  - Automated result packaging

### Root-Optimized Embedded Version
- **File**: `scripts/test_1.2_ipc_perf_embedded_root.sh`
- **Requirements**: Root privileges (no sudo required)
- **Features**:
  - POSIX shell compliance for embedded systems
  - Graceful degradation for missing tools
  - Handles both stress and stress-ng tools
  - Shell-based timeout implementation

## Test Methodology

### Baseline IPC Performance
The core IPC performance is measured using `cyclictest` under system stress:

```bash
# Stress the system
stress --cpu 1 --vm 1 --vm-bytes 64M --io 1 --timeout 60s

# Measure IPC performance
taskset -c 1 chrt -f 99 cyclictest -a -t1 -p99 -N -i 120 -l 10000 --policy=fifo --histogram=10000
```

### Performance Validation
- **Target**: P99 latency < 15μs
- **Validation Method**: Extract latency metrics from cyclictest histogram
- **Pass Criteria**: Maximum latencies consistently below 15μs threshold

## Tool Dependencies

### Essential Tools
- `cyclictest` - Core IPC performance measurement
- `stress` or `stress-ng` - System load generation

### Optional Tools
- `pmqtest` - POSIX message queue performance testing
- `pip_stress` - Pipe-based IPC stress testing
- `timeout` - Command timeout management

## Test Output

### Generated Files
- `system_info.log` - System configuration and IPC capabilities
- `ipc_baseline.log` - Baseline cyclictest performance data
- `message_queue_*.log` - Message queue performance for different sizes
- `pipe_performance.log` - Pipe IPC performance data
- `shared_memory.log` - Shared memory verification
- `results.log` - Summary of test results and validation

### Result Structure
```
=== IPC Performance Test Results ===
Timestamp: [timestamp]
Test: IPC Performance (Message Queues, Pipes, Shared Memory)

=== IPC Capabilities Verified ===
Message Queues: Available
Pipes: Available
Shared Memory: Available

=== Baseline IPC Performance (cyclictest under stress) ===
# Min Latencies: [value]
# Avg Latencies: [value]
# Max Latencies: [value]

=== Performance Validation ===
Target: P99 latency < 15μs
Status: PASS - <15μs achieved
```

## Technical Details

### IPC Mechanism Characteristics

#### Message Queues
- **Type**: POSIX message queues
- **Location**: `/dev/mqueue/`
- **Characteristics**: 
  - Persistent across process boundaries
  - Priority-based message ordering
  - Kernel-managed buffers
- **Performance Factors**:
  - Message size impact on latency
  - Queue depth and contention
  - Kernel scheduling overhead

#### Pipes
- **Type**: Unnamed pipes
- **Characteristics**:
  - Unidirectional communication
  - Process-local (parent-child relationships)
  - Kernel buffer management
- **Performance Factors**:
  - Buffer size and blocking behavior
  - Context switching overhead
  - Memory copy operations

#### Shared Memory
- **Type**: POSIX shared memory
- **Location**: `/dev/shm/`
- **Characteristics**:
  - Zero-copy data sharing
  - Requires synchronization mechanisms
  - Direct memory access
- **Performance Factors**:
  - Synchronization overhead (mutexes, semaphores)
  - Cache coherency
  - Memory mapping operations

### Performance Optimization

#### System Configuration
- **Real-time scheduling**: Use `chrt` for priority assignment
- **CPU affinity**: Pin processes to specific cores with `taskset`
- **Memory locking**: Prevent page faults with `mlockall`
- **Interrupt handling**: Configure IRQ affinity for real-time cores

#### Tool Parameters
- **cyclictest**: Use histogram mode for detailed latency analysis
- **pmqtest**: Test multiple message sizes to identify bottlenecks
- **stress tools**: Generate realistic system load patterns

## Integration with Project Framework

### Gauge Test Integration
The IPC performance test can be integrated with the Gauge framework through:
- `specs/1_2_ipc_performance.spec` - Test specification
- `step_impl/ipc_steps.py` - Step implementations
- Connection management for remote execution

### Docker Support
Both test scripts are compatible with Docker development environment:
- Pre-installed tools in `docker/Dockerfile.dev`
- Root-optimized execution in containers
- Consistent testing across environments

## Troubleshooting

### Common Issues

1. **Missing Tools**
   - Install rt-tests package: `apt-get install rt-tests`
   - Install stress tools: `apt-get install stress stress-ng`

2. **Permission Errors**
   - Use root-optimized version for embedded systems
   - Ensure proper privileges for real-time scheduling

3. **Performance Degradation**
   - Check system load and background processes
   - Verify CPU affinity settings
   - Monitor interrupt handling

4. **IPC Mechanism Unavailable**
   - Check kernel configuration for IPC support
   - Verify `/dev/mqueue/` and `/dev/shm/` directories
   - Ensure proper kernel modules are loaded

### Performance Analysis

When performance exceeds 15μs threshold:
1. Analyze cyclictest histogram for latency distribution
2. Check system load with `top` or `htop`
3. Monitor interrupt activity with `/proc/interrupts`
4. Verify real-time kernel configuration
5. Check for memory pressure and swap usage

## References

- [rt-tests Documentation](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/rt-tests)
- [POSIX IPC Mechanisms](https://man7.org/linux/man-pages/man7/mq_overview.7.html)
- [Linux Real-time Performance Tuning](https://www.kernel.org/doc/Documentation/scheduler/sched-rt-group.txt)

## Version History

- **v0.1.0** - Initial IPC performance test implementation
- **v0.1.1** - Added root-optimized embedded version
- **v0.1.2** - Enhanced pmqtest with multiple message sizes
- **v0.1.3** - Improved error handling and documentation
