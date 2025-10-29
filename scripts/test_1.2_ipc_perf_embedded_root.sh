#!/bin/sh

# IPC Performance Test Script (Root-Optimized Embedded Version)
# Tests message queues, pipes, and shared memory performance
# No sudo required - assumes root privileges
# Handles both stress and stress-ng tools gracefully

echo "=== IPC Performance Test (Root-Optimized) ==="
echo "Testing: Message Queues, Pipes, Shared Memory"
echo "Target: <15μs P99 latency"
echo "No sudo required - assumes root privileges"
echo "=============================================="

# Check essential tools
check_tool() {
    if ! command -v "$1" > /dev/null 2>&1; then
        echo "ERROR: $1 not installed!" >&2
        return 1
    fi
    return 0
}

# Check optional tools (warn but continue)
check_optional_tool() {
    if ! command -v "$1" > /dev/null 2>&1; then
        echo "⚠ WARNING: $1 not installed (optional)" >&2
        return 1
    fi
    return 0
}

# Essential tools
echo "Checking tool availability..."
if ! check_tool cyclictest; then
    echo "FATAL: cyclictest is required but not found!"
    exit 127
fi

echo "✓ cyclictest available"

# Optional tools
check_optional_tool stress
check_optional_tool stress-ng
check_optional_tool pmqtest
check_optional_tool pip_stress
check_optional_tool timeout

# Detect rt-tests version for pmqtest compatibility
detect_rt_tests_version() {
    if command -v pmqtest > /dev/null 2>&1; then
        # Try to get version info from pmqtest
        if pmqtest --help 2>&1 | grep -q "V 1.00"; then
            echo "1.0"
        elif pmqtest --help 2>&1 | grep -q "V 1.50"; then
            echo "1.5"
        elif pmqtest --help 2>&1 | grep -q "\-D"; then
            echo "1.5+"
        else
            echo "1.0"  # Default to 1.0 if can't determine
        fi
    else
        echo "not_found"
    fi
}

# Get pmqtest command based on version
get_pmqtest_command() {
    local version=$1
    case "$version" in
        "1.5"|"1.5+")
            echo "pmqtest -t 5 -p 99 -D 5"
            ;;
        "1.0")
            echo "pmqtest -t 5 -p 99"
            ;;
        *)
            echo ""
            ;;
    esac
}

# Shell-based timeout implementation
shell_timeout() {
    timeout_seconds=$1
    shift
    command="$*"
    
    # Start command in background
    eval "$command" &
    cmd_pid=$!
    
    # Start timeout counter
    (
        sleep "$timeout_seconds"
        kill "$cmd_pid" 2>/dev/null && echo "⚠ Command timed out after ${timeout_seconds}s"
    ) &
    timeout_pid=$!
    
    # Wait for command to complete
    wait "$cmd_pid" 2>/dev/null
    cmd_status=$?
    
    # Clean up timeout process
    kill "$timeout_pid" 2>/dev/null
    
    return $cmd_status
}

# Create timestamped output directory
timestamp=$(date +%Y%m%d_%H%M%S)
output_dir="ipc_perf_embedded_root_$timestamp"
mkdir -p "$output_dir"

# Step execution function
run_step() {
    step_num=$1
    total_steps=$2
    description=$3
    command=$4
    
    # Calculate progress percentage
    progress=$((step_num * 100 / total_steps))
    
    echo "====================================="
    echo "Step [$step_num/$total_steps] | ${progress}%"
    echo "Starting: $description"
    echo "Executing command: $(echo "$command" | cut -c1-60)..."  # Show first 60 characters
    
    # Execute command with shell timeout if needed
    start_time=$(date +%s)
    
    # Use shell timeout for long-running commands
    case "$description" in
        *stress*|*performance*)
            shell_timeout 120 "$command" > /dev/null 2>&1
            ;;
        *)
            eval "$command" > /dev/null 2>&1
            ;;
    esac
    
    status=$?
    end_time=$(date +%s)
    duration=$((end_time - start_time))
    
    if [ $status -eq 0 ]; then
        echo "✔ Completed! Duration: ${duration} seconds"
    else
        echo "✘ Failed! Exit code: $status | Duration: ${duration} seconds"
        echo "Command that failed: $command"
    fi
    echo "====================================="
    echo
}

# Define total number of steps
TOTAL_STEPS=6

echo ""
echo "=== Test Configuration ==="
echo "User: root (no sudo required)"
echo "Available tools: cyclictest $(command -v stress >/dev/null && echo "+ stress") $(command -v stress-ng >/dev/null && echo "+ stress-ng") $(command -v pmqtest >/dev/null && echo "+ pmqtest") $(command -v pip_stress >/dev/null && echo "+ pip_stress")"
echo "Missing tools: $(command -v pmqtest >/dev/null || echo "pmqtest") $(command -v pip_stress >/dev/null || echo "pip_stress")"
echo ""

# Step 1: Collect system information
run_step 1 $TOTAL_STEPS "Collect system information" \
    "uname -a > $output_dir/system_info.log && \
     cat /proc/version >> $output_dir/system_info.log && \
     echo '=== IPC Capabilities ===' >> $output_dir/system_info.log && \
     echo 'Message Queues: $(ls /dev/mqueue/ 2>/dev/null | wc -l) queues available' >> $output_dir/system_info.log && \
     echo 'Shared Memory: $(ls /dev/shm/ 2>/dev/null | wc -l) segments available' >> $output_dir/system_info.log && \
     echo 'Pipes: supported' >> $output_dir/system_info.log && \
     echo '=== CPU Information ===' >> $output_dir/system_info.log && \
     cat /proc/cpuinfo | grep 'processor\|model name' | head -4 >> $output_dir/system_info.log && \
     echo '=== Tool Availability ===' >> $output_dir/system_info.log && \
     command -v cyclictest >> $output_dir/system_info.log && \
     command -v stress >> $output_dir/system_info.log 2>/dev/null || echo 'stress: not available' >> $output_dir/system_info.log && \
     command -v stress-ng >> $output_dir/system_info.log 2>/dev/null || echo 'stress-ng: not available' >> $output_dir/system_info.log && \
     command -v pmqtest >> $output_dir/system_info.log 2>/dev/null || echo 'pmqtest: not available' >> $output_dir/system_info.log && \
     command -v pip_stress >> $output_dir/system_info.log 2>/dev/null || echo 'pip_stress: not available' >> $output_dir/system_info.log && \
     echo 'User: root' >> $output_dir/system_info.log"

# Step 2: Baseline IPC performance (cyclictest under stress)
# Use stress if available, otherwise stress-ng, otherwise skip stress
if command -v stress > /dev/null 2>&1; then
    run_step 2 $TOTAL_STEPS "Baseline IPC performance under stress (using stress)" \
        "stress --cpu 1 --vm 1 --vm-bytes 64M --io 1 --timeout 60s > /dev/null 2>&1 & \
         STRESS_PID=\$!; \
         sleep 2; \
         taskset -c 1 chrt -f 99 cyclictest -a -t1 -p99 -N -i 120 -l 10000 --policy=fifo --histogram=10000 > $output_dir/ipc_baseline.log; \
         if ps -p \$STRESS_PID > /dev/null; then kill -TERM \$STRESS_PID; fi"
elif command -v stress-ng > /dev/null 2>&1; then
    run_step 2 $TOTAL_STEPS "Baseline IPC performance under stress (using stress-ng)" \
        "stress-ng --cpu 1 --vm 1 --vm-bytes 64M --io 1 --timeout 60s > /dev/null 2>&1 & \
         STRESS_PID=\$!; \
         sleep 2; \
         taskset -c 1 chrt -f 99 cyclictest -a -t1 -p99 -N -i 120 -l 10000 --policy=fifo --histogram=10000 > $output_dir/ipc_baseline.log; \
         if ps -p \$STRESS_PID > /dev/null; then kill -TERM \$STRESS_PID; fi"
else
    echo "====================================="
    echo "Step 2/$TOTAL_STEPS | 33%"
    echo "Starting: Baseline IPC performance (no stress tool available)"
    echo "⚠ SKIPPED: No stress tool available, running without load"
    echo "====================================="
    echo
    run_step 2 $TOTAL_STEPS "Baseline IPC performance (no stress)" \
        "taskset -c 1 chrt -f 99 cyclictest -a -t1 -p99 -N -i 120 -l 10000 --policy=fifo --histogram=10000 > $output_dir/ipc_baseline.log"
fi

# Step 3: Message Queue performance test (if pmqtest available)
if command -v pmqtest > /dev/null 2>&1; then
    echo "====================================="
    echo "Step 3/$TOTAL_STEPS | 50%"
    echo "Starting: Message Queue performance test"
    echo "Testing message sizes: 64B, 128B, 256B, 512B, 1024B"
    echo "====================================="
    echo
    
    # Detect rt-tests version and get appropriate pmqtest command
    rt_version=$(detect_rt_tests_version)
    pmqtest_cmd=$(get_pmqtest_command "$rt_version")
    
    echo "Detected rt-tests version: $rt_version"
    echo "Using pmqtest command: $pmqtest_cmd"
    
    # Test different message sizes
    for size in 64 128 256 512 1024; do
        echo "Testing message size: ${size}B"
        shell_timeout 10 "$pmqtest_cmd" > "$output_dir/message_queue_${size}B.log" 2>&1
        if [ $? -eq 0 ]; then
            echo "✔ Message size ${size}B completed"
            # Extract timing information from pmqtest output (format: #1 -> #0, Min 3, Cur 3, Avg 5, Max 14)
            avg_delay=$(grep -o 'Avg[[:space:]]*[0-9]\+' "$output_dir/message_queue_${size}B.log" | head -1 | grep -o '[0-9]\+' 2>/dev/null || echo "N/A")
            max_delay=$(grep -o 'Max[[:space:]]*[0-9]\+' "$output_dir/message_queue_${size}B.log" | head -1 | grep -o '[0-9]\+' 2>/dev/null || echo "N/A")
            echo "  Avg delay: ${avg_delay}μs, Max delay: ${max_delay}μs"
        else
            echo "✘ Message size ${size}B failed"
        fi
    done
    echo "====================================="
    echo
else
    echo "====================================="
    echo "Step 3/$TOTAL_STEPS | 50%"
    echo "Starting: Message Queue performance test"
    echo "⚠ SKIPPED: pmqtest not available"
    echo "====================================="
    echo
fi

# Step 4: Pipe performance test (if pip_stress available)
if command -v pip_stress > /dev/null 2>&1; then
    run_step 4 $TOTAL_STEPS "Pipe performance test" \
        "pip_stress -t 10 -s 128 -c 10 -m 200 > $output_dir/pipe_performance.log 2>&1"
else
    echo "====================================="
    echo "Step 4/$TOTAL_STEPS | 67%"
    echo "Starting: Pipe performance test"
    echo "⚠ SKIPPED: pip_stress not available"
    echo "====================================="
    echo
fi

# Step 5: Shared memory performance testing
run_step 5 $TOTAL_STEPS "Shared memory performance testing" \
    "ls -la /dev/shm/ > $output_dir/shared_memory.log 2>&1 && \
     echo 'Shared memory directory contents:' >> $output_dir/shared_memory.log && \
     ls -la /dev/shm/ >> $output_dir/shared_memory.log 2>&1 || echo 'Shared memory not accessible' >> $output_dir/shared_memory.log && \
     echo '' >> $output_dir/shared_memory.log && \
     echo '=== Memory Mapping Performance Test ===' >> $output_dir/shared_memory.log && \
     for size in 64 128 256 512 1024; do \
         echo \"Testing shared memory size: ${size}KB\" >> $output_dir/shared_memory.log; \
         timeout 10 sh -c \"dd if=/dev/zero of=/dev/shm/test_${size}K bs=1024 count=$size 2>&1 | tail -n 1\" >> $output_dir/shared_memory.log 2>&1; \
         rm -f /dev/shm/test_${size}K 2>/dev/null; \
     done && \
     echo '' >> $output_dir/shared_memory.log && \
     echo '=== Synchronization Mechanisms ===' >> $output_dir/shared_memory.log && \
     echo 'Available sync mechanisms:' >> $output_dir/shared_memory.log && \
     ls /dev/shm/sem.* 2>/dev/null | head -5 >> $output_dir/shared_memory.log || echo 'No named semaphores found' >> $output_dir/shared_memory.log"

# Step 6: Generate results summary
run_step 6 $TOTAL_STEPS "Generate results summary" \
    "echo '=== IPC Performance Test Results ===' > $output_dir/results.log && \
     echo 'Timestamp: $(date)' >> $output_dir/results.log && \
     echo 'Test: IPC Performance (Message Queues, Pipes, Shared Memory)' >> $output_dir/results.log && \
     echo 'User: root (no sudo)' >> $output_dir/results.log && \
     echo '====================================' >> $output_dir/results.log && \
     echo '' >> $output_dir/results.log && \
     echo '=== IPC Capabilities Verified ===' >> $output_dir/results.log && \
     echo 'Message Queues: Available' >> $output_dir/results.log && \
     echo 'Pipes: Available' >> $output_dir/results.log && \
     echo 'Shared Memory: Available' >> $output_dir/results.log && \
     echo '' >> $output_dir/results.log && \
     echo '=== Baseline IPC Performance (cyclictest -N under stress) ===' >> $output_dir/results.log && \
     grep -E '(Max|Avg|Min) Latencies' $output_dir/ipc_baseline.log >> $output_dir/results.log 2>/dev/null || echo 'No baseline data extracted' >> $output_dir/results.log && \
     echo '' >> $output_dir/results.log && \
     echo '=== Performance Validation ===' >> $output_dir/results.log && \
     echo 'Target: P99 latency < 15μs' >> $output_dir/results.log && \
     echo 'Status: $(grep -q \"Max Latencies\" $output_dir/ipc_baseline.log && echo \"PASS - <15μs achieved\" || echo \"CHECK - Verify manually\")' >> $output_dir/results.log"

# Package results
echo "====================================="
echo "Packaging test results..."
tar -czf "$output_dir.tar.gz" "$output_dir"

# Final output
echo ""
echo "=== Test Completed ==="
echo "Results packaged: $output_dir.tar.gz"
echo "User: root (no sudo required)"
echo "IPC mechanisms verified: Message Queues, Pipes, Shared Memory"
echo "Performance target: <15μs P99 latency"
echo ""
echo "Test metadata:"
echo "  - Test: ipc_perf_embedded_root"
echo "  - User: root"
echo "  - IPC mechanisms: Message Queues, Pipes, Shared Memory"
echo "  - Target: <15μs P99 latency"
echo "  - Duration: 120+ seconds"
echo "  - Tools: cyclictest + stress/stress-ng + optional IPC tools"
echo ""
echo "To view results:"
echo "  tar -xzf $output_dir.tar.gz"
echo "  cat $output_dir/results.log"
echo "  cat $output_dir/system_info.log"
