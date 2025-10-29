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
check_optional_tool pmqtest
check_optional_tool pi_stress
check_optional_tool ptsematest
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
TOTAL_STEPS=6

echo ""
echo "=== Test Configuration ==="
echo "User: root (no sudo required)"
echo "Available tools: cyclictest $(command -v stress >/dev/null && echo "+ stress") $(command -v pmqtest >/dev/null && echo "+ pmqtest") $(command -v pi_stress >/dev/null && echo "+ pi_stress") $(command -v ptsematest >/dev/null && echo "+ ptsematest")"
echo "Missing tools: $(command -v pmqtest >/dev/null || echo "pmqtest") $(command -v pi_stress >/dev/null || echo "pi_stress") $(command -v ptsematest >/dev/null || echo "ptsematest")"
echo ""

# Step 1: Interrupt latency test (NO SUDO)
run_step 1 $TOTAL_STEPS "Interrupt latency test" \
    "cyclictest -m -p90 -N -h1000 -l100000 -i200 -D60 -q > $output_dir/latency.log"

# Step 2: Scheduling latency test (NO SUDO)  
run_step 2 $TOTAL_STEPS "Scheduling latency test" \
    "cyclictest -t5 -m -p95 -N -i1000 -l100000 > $output_dir/sched_latency.log"

# Detect rt-tests version for compatibility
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

# Get pi_stress command based on version
get_pi_stress_command() {
    local version=$1
    case "$version" in
        "1.5"|"1.5+")
            echo "pi_stress -t 10 -i 100 -l 1000"
            ;;
        "1.0")
            echo "pi_stress --groups=10 --inversions=100 --duration=10"
            ;;
        *)
            echo ""
            ;;
    esac
}

# Step 3: Priority inversion test (if pi_stress available, NO SUDO)
if command -v pi_stress > /dev/null 2>&1; then
    rt_version=$(detect_rt_tests_version)
    pi_stress_cmd=$(get_pi_stress_command "$rt_version")
    
    echo "Detected rt-tests version: $rt_version"
    echo "Using pi_stress command: $pi_stress_cmd"
    
    run_step 3 $TOTAL_STEPS "Priority inversion test" \
        "$pi_stress_cmd > $output_dir/priority_inversion.log 2>&1"
else
    echo "====================================="
    echo "Step 3/$TOTAL_STEPS | 50%"
    echo "Starting: Priority inversion test"
    echo "⚠ SKIPPED: pi_stress tool not available"
    echo "====================================="
    echo
fi

# Step 4: IPC message latency test (if pmqtest available, NO SUDO)
if command -v pmqtest > /dev/null 2>&1; then
    echo "====================================="
    echo "Step 4/$TOTAL_STEPS | 67%"
    echo "Starting: IPC message latency test"
    echo "Testing with shorter timeout for version compatibility"
    echo "====================================="
    echo
    
    rt_version=$(detect_rt_tests_version)
    pmqtest_cmd=$(get_pmqtest_command "$rt_version")
    
    echo "Detected rt-tests version: $rt_version"
    echo "Using pmqtest command: $pmqtest_cmd"
    
    # Use shell_timeout directly like in IPC test
    shell_timeout 10 "$pmqtest_cmd" > "$output_dir/ipc_message_latency.log" 2>&1
    if [ $? -eq 0 ]; then
        echo "✔ IPC message latency test completed"
        # Extract timing information
        MAX_IPC=$(grep -o 'Max[[:space:]]*[0-9]\+' "$output_dir/ipc_message_latency.log" | head -1 | grep -o '[0-9]\+' 2>/dev/null || echo "N/A")
        AVG_IPC=$(grep -o 'Avg[[:space:]]*[0-9]\+' "$output_dir/ipc_message_latency.log" | head -1 | grep -o '[0-9]\+' 2>/dev/null || echo "N/A")
        echo "  Max delay: ${MAX_IPC}μs, Avg delay: ${AVG_IPC}μs"
    else
        echo "✘ IPC message latency test failed or timed out"
    fi
    echo "====================================="
    echo
else
    echo "====================================="
    echo "Step 4/$TOTAL_STEPS | 67%"
    echo "Starting: IPC message latency test"
    echo "⚠ SKIPPED: pmqtest tool not available"
    echo "====================================="
    echo
fi

# Step 5: Basic stress test (if stress available, NO SUDO)
if command -v stress > /dev/null 2>&1; then
    run_step 5 $TOTAL_STEPS "Basic system stress test" \
        "stress --cpu 1 --vm 1 --vm-bytes 64M --io 1 --timeout 30 > $output_dir/stress.log 2>&1"
else
    echo "====================================="
    echo "Step 5/$TOTAL_STEPS | 83%"
    echo "Starting: Basic system stress test"
    echo "⚠ SKIPPED: stress tool not available"
    echo "====================================="
    echo
fi

# Step 6: Collect system information
run_step 6 $TOTAL_STEPS "Collect system information" \
    "uname -a > $output_dir/system_info.log; \
     cat /proc/version >> $output_dir/system_info.log 2>/dev/null || echo '/proc/version: not available' >> $output_dir/system_info.log; \
     echo '=== Hostname Information ===' >> $output_dir/system_info.log; \
     /usr/bin/hostnamectl >> $output_dir/system_info.log 2>/dev/null || echo 'hostnamectl: not available' >> $output_dir/system_info.log; \
     echo '=== Tool Availability ===' >> $output_dir/system_info.log; \
     command -v cyclictest >> $output_dir/system_info.log; \
     command -v stress >> $output_dir/system_info.log 2>/dev/null || echo 'stress: not available' >> $output_dir/system_info.log; \
     command -v pmqtest >> $output_dir/system_info.log 2>/dev/null || echo 'pmqtest: not available' >> $output_dir/system_info.log; \
     command -v pi_stress >> $output_dir/system_info.log 2>/dev/null || echo 'pi_stress: not available' >> $output_dir/system_info.log; \
     command -v ptsematest >> $output_dir/system_info.log 2>/dev/null || echo 'ptsematest: not available' >> $output_dir/system_info.log; \
     echo 'User: root' >> $output_dir/system_info.log"

# Generate results summary
echo "=== Generating Results Summary ===" > "$output_dir/results.log"
echo "Embedded Linux RT Performance Test (Root User)" >> "$output_dir/results.log"
echo "Timestamp: $(date)" >> "$output_dir/results.log"
echo "User: root (no sudo)" >> "$output_dir/results.log"
echo "==================================" >> "$output_dir/results.log"

# Extract latency metrics and report 4 target time values
echo "" >> "$output_dir/results.log"
echo "=== 4 Target Time Values ===" >> "$output_dir/results.log"

# 1. Interrupt latency (target: ≤150μs)
if [ -f "$output_dir/latency.log" ]; then
    AVG_INTERRUPT=$(grep "Avg Latencies" "$output_dir/latency.log" | awk '{print $3}')
    echo "1. Average interrupt latency: ${AVG_INTERRUPT:-N/A}μs (target: ≤150μs)" >> "$output_dir/results.log"
else
    echo "1. Average interrupt latency: N/A (target: ≤150μs)" >> "$output_dir/results.log"
fi

# 2. Scheduling latency (target: ≤50μs)
if [ -f "$output_dir/sched_latency.log" ]; then
    MAX_SCHED=$(grep "Max Latencies" "$output_dir/sched_latency.log" | awk '{print $3}')
    echo "2. Maximum scheduling latency: ${MAX_SCHED:-N/A}μs (target: ≤50μs)" >> "$output_dir/results.log"
else
    echo "2. Maximum scheduling latency: N/A (target: ≤50μs)" >> "$output_dir/results.log"
fi

# 3. Priority inversion latency (target: ≤150μs)
if [ -f "$output_dir/priority_inversion.log" ]; then
    MAX_INVERSION=$(grep -o "max latency: [0-9]\+" "$output_dir/priority_inversion.log" | awk '{print $3}' | head -1)
    echo "3. Maximum priority inversion latency: ${MAX_INVERSION:-N/A}μs (target: ≤150μs)" >> "$output_dir/results.log"
else
    echo "3. Maximum priority inversion latency: N/A (target: ≤150μs)" >> "$output_dir/results.log"
fi

# 4. IPC message latency (target: ≤200μs)
if [ -f "$output_dir/ipc_message_latency.log" ]; then
    MAX_IPC=$(grep -o "Max[[:space:]]*[0-9]\+" "$output_dir/ipc_message_latency.log" | head -1 | grep -o '[0-9]\+')
    echo "4. Maximum IPC message latency: ${MAX_IPC:-N/A}μs (target: ≤200μs)" >> "$output_dir/results.log"
else
    echo "4. Maximum IPC message latency: N/A (target: ≤200μs)" >> "$output_dir/results.log"
fi

# Add skipped tests information
echo "" >> "$output_dir/results.log"
echo "=== Skipped Tests ===" >> "$output_dir/results.log"
echo "Priority inversion test: $(command -v pi_stress >/dev/null && echo "Available" || echo "pi_stress not available")" >> "$output_dir/results.log"
echo "IPC message latency test: $(command -v pmqtest >/dev/null && echo "Available" || echo "pmqtest not available")" >> "$output_dir/results.log"
echo "POSIX mutex test: $(command -v ptsematest >/dev/null && echo "Available" || echo "ptsematest not available")" >> "$output_dir/results.log"
echo "Flame graph generation: $(command -v perf >/dev/null && echo "Available" || echo "perf not available")" >> "$output_dir/results.log"

# Package results
echo "====================================="
echo "Packaging test results..."
tar -czf "$output_dir.tar.gz" "$output_dir"

# Final output
echo ""
echo "=== Test Completed ==="
echo "Results packaged: $output_dir.tar.gz"
echo "User: root (no sudo required)"
echo "Available tools used: cyclictest $(command -v stress >/dev/null && echo "+ stress") $(command -v pmqtest >/dev/null && echo "+ pmqtest") $(command -v pi_stress >/dev/null && echo "+ pi_stress") $(command -v ptsematest >/dev/null && echo "+ ptsematest")"
echo "Skipped tests: Flame graphs"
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
