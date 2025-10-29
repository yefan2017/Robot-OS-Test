# Linux RT Performance Test Documentation (1.5)

## Overview

The Linux Real-Time (RT) Performance Test verifies that the Linux real-time operating system meets four critical performance targets for real-time applications. This test validates interrupt handling, scheduling behavior, priority management, and inter-process communication latency in real-time Linux environments.

## Test Requirements

- **Target Performance Metrics**:
  - Average interrupt latency ≤ 150μs
  - Maximum scheduling latency ≤ 50μs
  - Maximum priority inversion latency ≤ 150μs
  - Maximum IPC message latency ≤ 200μs
- **Test Environment**: Linux systems with real-time kernel capabilities
- **Tools Required**: cyclictest, pmqtest, pi_stress, ptsematest, stress/stress-ng

## Performance Targets

### 1. Interrupt Latency
- **Target**: Average interrupt latency ≤ 150μs
- **Tool**: `cyclictest` with priority 90 and 200μs interval
- **Test Parameters**:
  - Priority: 90
  - Interval: 200μs
  - Duration: 60 seconds
  - Histogram: 1000 bins
- **Measurement**: Average latency from cyclictest histogram

### 2. Scheduling Latency
- **Target**: Maximum scheduling latency ≤ 50μs
- **Tool**: `cyclictest` with 5 threads at priority 95
- **Test Parameters**:
  - Threads: 5 concurrent threads
  - Priority: 95
  - Interval: 1000μs
  - Duration: Variable based on iterations
- **Measurement**: Maximum latency from cyclictest histogram

### 3. Priority Inversion Latency
- **Target**: Maximum priority inversion latency ≤ 150μs
- **Tool**: `pi_stress` from rt-tests suite
- **Test Parameters**:
  - Threads: 10 concurrent threads
  - Iterations: 1000 iterations
  - Lock operations: 100 operations per iteration
- **Measurement**: Maximum latency from pi_stress output

### 4. IPC Message Latency
- **Target**: Maximum IPC message latency ≤ 200μs
- **Tool**: `pmqtest` from rt-tests suite
- **Test Parameters**:
  - Threads: 5 concurrent threads
  - Priority: 99 (highest real-time priority)
  - Duration: 5 seconds
  - Message operations: Continuous message passing
- **Measurement**: Maximum latency from pmqtest output

## Test Scripts

### Standard Version
- **File**: `scripts/test_1.5_linux_rt_perf.sh`
- **Requirements**: Standard Linux environment with sudo privileges
- **Features**:
  - Comprehensive RT performance testing
  - System information collection
  - Performance threshold validation
  - Automated result packaging
  - Optional flame graph generation

### Root-Optimized Embedded Version
- **File**: `scripts/test_1.5_linux_rt_perf_embedded_root.sh`
- **Requirements**: Root privileges (no sudo required)
- **Features**:
  - POSIX shell compliance for embedded systems
  - Graceful degradation for missing tools
  - Shell-based timeout implementation
  - Minimal tool dependencies

## Test Methodology

### Interrupt Latency Test
Measures the time from hardware interrupt to interrupt service routine execution:

```bash
# Standard version (with sudo)
sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60 -q

# Embedded version (no sudo)
cyclictest -m -p90 -N -h1000 -l100000 -i200 -D60 -q
```

### Scheduling Latency Test
Measures the time from task wakeup to actual execution:

```bash
# Standard version (with sudo)
sudo cyclictest -t5 -m -p95 -N -i1000 -l100000

# Embedded version (no sudo)
cyclictest -t5 -m -p95 -N -i1000 -l100000
```

### Priority Inversion Test
Tests priority inheritance mechanism under contention:

```bash
# Standard version (with sudo)
sudo pi_stress -t 10 -i 100 -l 1000

# Embedded version (no sudo)
pi_stress -t 10 -i 100 -l 1000
```

### IPC Message Latency Test
Measures POSIX message queue performance:

```bash
# Standard version (with sudo)
sudo pmqtest -t 5 -p 99 -D 5

# Embedded version (no sudo)
pmqtest -t 5 -p 99 -D 5
```

## Tool Dependencies

### Essential Tools
- `cyclictest` - Core real-time performance measurement
- `timeout` - Command timeout management

### Optional Tools
- `pmqtest` - POSIX message queue performance testing
- `pi_stress` - Priority inheritance stress testing
- `ptsematest` - POSIX mutex synchronization testing
- `perf` - Performance analysis and flame graph generation
- `stress` / `stress-ng` - System load generation
- `strace` / `ftrace` - System call and kernel tracing

## Test Output

### Generated Files
- `latency.log` - Interrupt latency test results
- `sched_latency.log` - Scheduling latency test results
- `priority_inversion.log` - Priority inversion test results
- `ipc_message_latency.log` - IPC message latency test results
- `system_info.log` - System configuration and tool availability
- `results.log` - Summary of test results and validation

### Result Structure
```
=== 4 Target Time Values ===
1. Average interrupt latency: [value]μs (target: ≤150μs)
2. Maximum scheduling latency: [value]μs (target: ≤50μs)
3. Maximum priority inversion latency: [value]μs (target: ≤150μs)
4. Maximum IPC message latency: [value]μs (target: ≤200μs)

=== Skipped Tests ===
Priority inversion test: [Available/pi_stress not available]
IPC message latency test: [Available/pmqtest not available]
POSIX mutex test: [Available/ptsematest not available]
Flame graph generation: [Available/perf not available]
```

## Technical Details

### Real-Time Performance Factors

#### Interrupt Latency
- **Definition**: Time from hardware interrupt to ISR execution
- **Key Factors**:
  - Interrupt controller configuration
  - Kernel preemption settings
  - Interrupt masking behavior
  - CPU frequency scaling
- **Optimization**:
  - Use `PREEMPT_RT` kernel patch
  - Configure interrupt affinity
  - Disable CPU frequency scaling
  - Use real-time scheduling policies

#### Scheduling Latency
- **Definition**: Time from task wakeup to actual execution
- **Key Factors**:
  - Kernel scheduler implementation
  - Task priority and scheduling policy
  - System load and contention
  - Cache effects and memory access
- **Optimization**:
  - Use FIFO scheduling policy (`SCHED_FIFO`)
  - Set appropriate real-time priorities
  - Configure CPU affinity
  - Minimize system load

#### Priority Inversion
- **Definition**: Higher priority task blocked by lower priority task
- **Key Factors**:
  - Resource contention and locking
  - Priority inheritance implementation
  - Lock acquisition patterns
  - Task synchronization mechanisms
- **Optimization**:
  - Use priority inheritance mutexes
  - Minimize critical section duration
  - Avoid nested locking
  - Use lock-free algorithms when possible

#### IPC Message Latency
- **Definition**: Time for message passing between processes
- **Key Factors**:
  - IPC mechanism implementation
  - Message size and frequency
  - Kernel buffer management
  - Context switching overhead
- **Optimization**:
  - Use appropriate IPC mechanism for use case
  - Optimize message sizes
  - Minimize context switching
  - Use shared memory for high-frequency communication

### System Configuration

#### Kernel Configuration
- **Real-time patches**: `PREEMPT_RT` patch set
- **Scheduler**: Completely Fair Scheduler (CFS) with real-time extensions
- **Timer frequency**: High-resolution timers (1000Hz+)
- **Memory management**: Disable memory overcommit, enable memory locking

#### Process Configuration
- **Scheduling policy**: `SCHED_FIFO` for real-time tasks
- **Priority levels**: Use appropriate real-time priorities (1-99)
- **CPU affinity**: Pin real-time tasks to specific cores
- **Memory locking**: Use `mlockall()` to prevent page faults

## Integration with Project Framework

### Gauge Test Integration
The Linux RT performance test can be integrated with the Gauge framework through:
- `specs/1_5_linux_rt_performance.spec` - Test specification
- `step_impl/linux_rt_performance.py` - Step implementations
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
   - Install performance tools: `apt-get install linux-tools-common linux-tools-generic`

2. **Permission Errors**
   - Use root-optimized version for embedded systems
   - Ensure proper privileges for real-time scheduling
   - Configure `CAP_SYS_NICE` capability for non-root users

3. **Performance Degradation**
   - Check system load and background processes
   - Verify CPU affinity settings
   - Monitor interrupt handling
   - Check for memory pressure and swap usage

4. **Real-time Capabilities Unavailable**
   - Check kernel configuration: `uname -a` for RT patches
   - Verify real-time scheduling support
   - Check `/proc/sys/kernel/sched_rt_runtime_us` configuration

### Performance Analysis

When performance exceeds target thresholds:

1. **High Interrupt Latency**
   - Analyze `/proc/interrupts` for interrupt distribution
   - Check IRQ affinity settings
   - Monitor system load with `top` or `htop`
   - Verify real-time kernel configuration

2. **High Scheduling Latency**
   - Check system load and process priorities
   - Analyze scheduler behavior with `perf sched`
   - Monitor context switching with `vmstat`
   - Verify CPU isolation and affinity

3. **Priority Inversion Issues**
   - Analyze locking patterns with `strace` or `ftrace`
   - Check mutex types and priority inheritance settings
   - Monitor resource contention
   - Review task synchronization mechanisms

4. **High IPC Latency**
   - Analyze message passing patterns
   - Check for buffer contention
   - Monitor context switching overhead
   - Verify IPC mechanism configuration

## References

- [rt-tests Documentation](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/rt-tests)
- [Linux Real-time Kernel Documentation](https://www.kernel.org/doc/Documentation/scheduler/sched-rt-group.txt)
- [PREEMPT_RT Patch Documentation](https://wiki.linuxfoundation.org/realtime/documentation/start)
- [Real-time Linux Performance Tuning](https://www.kernel.org/doc/html/latest/scheduler/sched-deadline.html)

## Version History

- **v0.1.0** - Initial Linux RT performance test implementation
- **v0.1.1** - Added root-optimized embedded version
- **v0.1.2** - Enhanced with correct rt-tests tools (pmqtest, pi_stress, ptsematest)
- **v0.1.3** - Improved 4 target time values reporting and documentation
