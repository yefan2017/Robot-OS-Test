#!/bin/sh

# Embedded Linux Optimized RT Performance Test (Root User)
# Works with minimal tools: cyclictest and stress only
# No sudo required - assumes root privileges

echo "=== Embedded Linux RT Performance Test (Root) ==="
echo "Optimized for root user without sudo"
echo "================================================="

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
check_optional_tool hackbench
check_optional_tool pip_stress
check_optional_tool perf
check_optional_tool stress-ng
check_optional_tool timeout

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
output_dir="linux_rt_perf_embedded_root_$timestamp"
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
        *latency*|*stress*)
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
TOTAL_STEPS=4

echo ""
echo "=== Test Configuration ==="
echo "User: root (no sudo required)"
echo "Available tools: cyclictest $(command -v stress >/dev/null && echo "+ stress")"
echo "Missing tools: pip_stress, stress-ng, timeout, perf"
echo "Skipped tests: Priority inversion, IPC latency, Flame graphs"
echo ""

# Step 1: Interrupt latency test (NO SUDO)
run_step 1 $TOTAL_STEPS "Interrupt latency test" \
    "cyclictest -m -p90 -N -h1000 -l100000 -i200 -D60 -q > $output_dir/latency.log"

# Step 2: Scheduling latency test (NO SUDO)  
run_step 2 $TOTAL_STEPS "Scheduling latency test" \
    "cyclictest -t5 -m -p95 -N -i1000 -l100000 > $output_dir/sched_latency.log"

# Step 3: Basic stress test (if stress available, NO SUDO)
if command -v stress > /dev/null 2>&1; then
    run_step 3 $TOTAL_STEPS "Basic system stress test" \
        "stress --cpu 1 --vm 1 --vm-bytes 64M --io 1 --timeout 30 > $output_dir/stress.log 2>&1"
else
    echo "====================================="
    echo "Step 3/$TOTAL_STEPS | 75%"
    echo "Starting: Basic system stress test"
    echo "⚠ SKIPPED: stress tool not available"
    echo "====================================="
    echo
fi

# Step 4: Collect system information
run_step 4 $TOTAL_STEPS "Collect system information" \
    "uname -a > $output_dir/system_info.log; \
     cat /proc/version >> $output_dir/system_info.log 2>/dev/null || echo '/proc/version: not available' >> $output_dir/system_info.log; \
     echo '=== Hostname Information ===' >> $output_dir/system_info.log; \
     /usr/bin/hostnamectl >> $output_dir/system_info.log 2>/dev/null || echo 'hostnamectl: not available' >> $output_dir/system_info.log; \
     echo '=== Tool Availability ===' >> $output_dir/system_info.log; \
     command -v cyclictest >> $output_dir/system_info.log; \
     command -v stress >> $output_dir/system_info.log 2>/dev/null || echo 'stress: not available' >> $output_dir/system_info.log; \
     echo 'User: root' >> $output_dir/system_info.log"

# Generate results summary
echo "=== Generating Results Summary ===" > "$output_dir/results.log"
echo "Embedded Linux RT Performance Test (Root User)" >> "$output_dir/results.log"
echo "Timestamp: $(date)" >> "$output_dir/results.log"
echo "User: root (no sudo)" >> "$output_dir/results.log"
echo "==================================" >> "$output_dir/results.log"

# Extract latency metrics
if [ -f "$output_dir/latency.log" ]; then
    echo "" >> "$output_dir/results.log"
    echo "=== Interrupt Latency Results ===" >> "$output_dir/results.log"
    grep -E "(Max|Avg|Min) Latencies" "$output_dir/latency.log" >> "$output_dir/results.log" 2>/dev/null || \
    echo "No latency data extracted" >> "$output_dir/results.log"
fi

if [ -f "$output_dir/sched_latency.log" ]; then
    echo "" >> "$output_dir/results.log"
    echo "=== Scheduling Latency Results ===" >> "$output_dir/results.log"
    grep -E "(Max|Avg|Min) Latencies" "$output_dir/sched_latency.log" >> "$output_dir/results.log" 2>/dev/null || \
    echo "No scheduling latency data extracted" >> "$output_dir/results.log"
fi

# Add skipped tests information
echo "" >> "$output_dir/results.log"
echo "=== Skipped Tests ===" >> "$output_dir/results.log"
echo "Priority inversion test: Requires pip_stress" >> "$output_dir/results.log"
echo "IPC message latency test: Requires pip_stress" >> "$output_dir/results.log"
echo "Flame graph generation: Requires perf and stress-ng" >> "$output_dir/results.log"

# Package results
echo "====================================="
echo "Packaging test results..."
tar -czf "$output_dir.tar.gz" "$output_dir"

# Final output
echo ""
echo "=== Test Completed ==="
echo "Results packaged: $output_dir.tar.gz"
echo "User: root (no sudo required)"
echo "Available tools used: cyclictest $(command -v stress >/dev/null && echo "+ stress")"
echo "Skipped tests: Priority inversion, IPC latency, Flame graphs"
echo ""
echo "Test metadata:"
echo "  - Test: linux_rt_perf_embedded_root"
echo "  - User: root"
echo "  - Iterations: 100000"
echo "  - Duration: 180+ seconds"
echo "  - Tools: Minimal embedded set"
echo ""
echo "To view results:"
echo "  tar -xzf $output_dir.tar.gz"
echo "  cat $output_dir/results.log"
