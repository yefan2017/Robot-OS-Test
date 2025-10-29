#!/bin/sh

# Check required tools
check_tool() {
    if ! command -v "$1" > /dev/null 2>&1; then
        echo "ERROR: $1 not installed!" >&2
        exit 127
    fi
}

# Check optional tools (warn but continue)
check_optional_tool() {
    if ! command -v "$1" > /dev/null 2>&1; then
        echo "⚠ WARNING: $1 not installed (optional)" >&2
        return 1
    fi
    return 0
}

# Essential tools (exit if missing)
check_tool cyclictest
check_tool timeout

# Optional tools (warn but continue)
check_optional_tool pmqtest
check_optional_tool pi_stress
check_optional_tool ptsematest
check_optional_tool perf
check_optional_tool stress-ng
check_optional_tool strace
check_optional_tool ftrace

# Create timestamped output directory
timestamp=$(date +%Y%m%d_%H%M%S)
output_dir="linux_rt_perf_$timestamp"
mkdir -p "$output_dir"

# Step execution function (fully automated)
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
    echo "Executing command: $(echo "$command" | cut -c1-60)..."  # Show first 60 characters of command
    
    # Execute command and capture output
    start_time=$(date +%s)
    eval "$command" > /dev/null 2>&1
    status=$?
    end_time=$(date +%s)
    duration=$((end_time - start_time))
    
    if [ $status -eq 0 ]; then
        echo "✔ Completed! Duration: ${duration} seconds"
    else
        echo "✘ Failed! Exit code: $status | Duration: ${duration} seconds"
        # Optional: exit script on failure
        # exit $status
    fi
    echo "====================================="
    echo
}

# Define total number of steps
TOTAL_STEPS=7

# Step 1: Interrupt latency test
run_step 1 $TOTAL_STEPS "Interrupt latency test" \
    "sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60 -q > $output_dir/latency.log"

# Step 2: Scheduling latency test
run_step 2 $TOTAL_STEPS "Scheduling latency test" \
    "sudo cyclictest -t5 -m -p95 -N -i1000 -l100000 > $output_dir/sched_latency.log"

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

# Step 3: Priority inversion test
run_priority_inversion_test() {
    if command -v pi_stress > /dev/null 2>&1; then
        rt_version=$(detect_rt_tests_version)
        pi_stress_cmd=$(get_pi_stress_command "$rt_version")
        
        echo "Detected rt-tests version: $rt_version"
        echo "Using pi_stress command: $pi_stress_cmd"
        
        echo "Running pi_stress test..."
        sudo $pi_stress_cmd > "$output_dir/priority_inversion.log" 2>&1
        
        # Extract priority inversion metrics
        if [ -f "$output_dir/priority_inversion.log" ]; then
            MAX_INVERSION=$(grep -o "max latency: [0-9]\+" "$output_dir/priority_inversion.log" | awk '{print $3}' | head -1)
            AVG_INVERSION=$(grep -o "avg latency: [0-9]\+" "$output_dir/priority_inversion.log" | awk '{print $3}' | head -1)
            echo "Maximum priority inversion latency: ${MAX_INVERSION:-N/A}μs" | tee -a "$output_dir/results.log"
            echo "Average priority inversion latency: ${AVG_INVERSION:-N/A}μs" | tee -a "$output_dir/results.log"
        else
            echo "Priority inversion test: No data extracted" | tee -a "$output_dir/results.log"
        fi
    else
        echo "Priority inversion test: pi_stress not available" | tee -a "$output_dir/results.log"
    fi
}

run_step 3 $TOTAL_STEPS "Priority inversion test" \
    "run_priority_inversion_test"

# Step 4: IPC message latency test
run_ipc_test() {
    if command -v pmqtest > /dev/null 2>&1; then
        rt_version=$(detect_rt_tests_version)
        pmqtest_cmd=$(get_pmqtest_command "$rt_version")
        
        echo "Detected rt-tests version: $rt_version"
        echo "Using pmqtest command: $pmqtest_cmd"
        
        echo "Running pmqtest for IPC message latency..."
        sudo $pmqtest_cmd > "$output_dir/ipc_message_latency.log" 2>&1
        
        # Extract IPC message latency metrics
        if [ -f "$output_dir/ipc_message_latency.log" ]; then
            MAX_IPC=$(grep -o "Max[[:space:]]*[0-9]\+" "$output_dir/ipc_message_latency.log" | head -1 | grep -o '[0-9]\+')
            AVG_IPC=$(grep -o "Avg[[:space:]]*[0-9]\+" "$output_dir/ipc_message_latency.log" | head -1 | grep -o '[0-9]\+')
            echo "Maximum IPC message latency: ${MAX_IPC:-N/A}μs" | tee -a "$output_dir/results.log"
            echo "Average IPC message latency: ${AVG_IPC:-N/A}μs" | tee -a "$output_dir/results.log"
        else
            echo "IPC message latency test: No data extracted" | tee -a "$output_dir/results.log"
        fi
    else
        echo "IPC message latency test: pmqtest not available" | tee -a "$output_dir/results.log"
    fi
}

run_step 4 $TOTAL_STEPS "IPC message latency test" \
    "run_ipc_test"

# Step 5: Collect system information
run_step 5 $TOTAL_STEPS "Collect system information" \
    "uname -a > $output_dir/system_info.log; \
     cat /proc/version >> $output_dir/system_info.log 2>/dev/null || echo '/proc/version: not available' >> $output_dir/system_info.log; \
     echo '=== Hostname Information ===' >> $output_dir/system_info.log; \
     /usr/bin/hostnamectl >> $output_dir/system_info.log 2>/dev/null || echo 'hostnamectl: not available' >> $output_dir/system_info.log; \
     echo '=== Tool Availability ===' >> $output_dir/system_info.log; \
     command -v cyclictest >> $output_dir/system_info.log; \
     command -v stress >> $output_dir/system_info.log 2>/dev/null || echo 'stress: not available' >> $output_dir/system_info.log; \
     echo 'User: root' >> $output_dir/system_info.log"

# Step 6: Flame graph generation (security enhanced)
echo "====================================="
echo "Step 6/$TOTAL_STEPS | 85%"
echo "Starting: Flame graph generation"

# Record start time
start_time_step6=$(date +%s)

# Validate critical parameters
validate_params() {
    param=$1
    min=$2
    max=$3
    if [ "$param" -lt "$min" ] || [ "$param" -gt "$max" ]; then
        echo "Error: Parameter out of range ($min-$max)"
        return 1
    fi
    return 0
}

# Set reasonable default values
FLAMEGRAPH_DIR="${FLAMEGRAPH_DIR:-$HOME/Documents/GitLab/FlameGraph}"
if [ ! -d "$FLAMEGRAPH_DIR" ]; then
    FLAMEGRAPH_DIR="$HOME/Document/GitLab/FlameGraph"
fi

if [ -d "$FLAMEGRAPH_DIR" ]; then
    STACKCOLLAPSE="$FLAMEGRAPH_DIR/stackcollapse-perf.pl"
    FLAMEGRAPH="$FLAMEGRAPH_DIR/flamegraph.pl"
    
    if [ -f "$STACKCOLLAPSE" ] && [ -f "$FLAMEGRAPH" ]; then
        # Dynamically select process with highest CPU usage
        CPU_PID=$(ps -eo pid,%cpu --sort=-%cpu | awk 'NR==2 && $2>5 {print $1}')
        
        if [ -n "$CPU_PID" ]; then
            echo "Analyzing process PID: $CPU_PID (highest CPU usage)"
            
            # Use temporary files to avoid pipe blocking
            PERF_DATA="$output_dir/perf.data"
            PERF_SCRIPT="$output_dir/perf.script"
            
            # Validate timeout parameters
            validate_params 40 1 300 || timeout=30
            validate_params 120 1 300 || timeout=60
            validate_params 60 1 180 || timeout=30
            
            # Step 1: Restricted perf record
            timeout ${timeout:-40} sudo perf record -F 99 -g -p "$CPU_PID" -o "$PERF_DATA" -- sleep 30
            
            # Step 2: Restricted perf script dump
            if [ -s "$PERF_DATA" ]; then
                timeout ${timeout:-120} sudo perf script -i "$PERF_DATA" > "$PERF_SCRIPT"
                
                # Step 3: Step-by-step processing to avoid pipe blocking
                if [ -s "$PERF_SCRIPT" ]; then
                    timeout ${timeout:-60} perl "$STACKCOLLAPSE" "$PERF_SCRIPT" \
                        | timeout ${timeout:-60} perl "$FLAMEGRAPH" \
                        > "$output_dir/cpu_flamegraph.svg" 2> "$output_dir/flamegraph.log"
                    
                    if [ -s "$output_dir/cpu_flamegraph.svg" ]; then
                        echo "✔ Flame graph generation successful"
                        # Clean up temporary files
                        rm -f "$PERF_DATA" "$PERF_SCRIPT"
                    else
                        echo "⚠ Flame graph file is empty (check $output_dir/flamegraph.log)"
                    fi
                else
                    echo "⚠ perf script output is empty"
                fi
            else
                echo "⚠ perf record did not generate valid data"
            fi
        else
            echo "⚠ Warning: No active process found with CPU usage >5%"
            if command -v stress-ng > /dev/null 2>&1; then
                echo "Executing baseline process with stress-ng"
                timeout ${timeout:-60} sudo perf record -F 99 -g -- stress-ng --cpu 1 --timeout 30
                timeout ${timeout:-180} sudo perf script | perl "$STACKCOLLAPSE" | perl "$FLAMEGRAPH" > "$output_dir/baseline_flamegraph.svg"
            else
                echo "⚠ stress-ng not available, skipping baseline flame graph"
            fi
        fi
    else
        echo "⚠ FlameGraph scripts missing: Required Perl scripts not found in $FLAMEGRAPH_DIR"
    fi
else
    echo "⚠ FlameGraph directory does not exist: $FLAMEGRAPH_DIR"
fi

# Calculate and display duration
end_time_step6=$(date +%s)
duration_step6=$((end_time_step6 - start_time_step6))
echo "Flame graph generation duration: ${duration_step6} seconds"
echo "====================================="

# Step 7: Package results
run_step 7 $TOTAL_STEPS "Packaging test results" \
    "tar -czf $output_dir.tar.gz $output_dir"

# Final output
echo "=== Test completed ==="
echo "Results packaged: $output_dir.tar.gz"
echo "Metadata: {\"test\":\"linux_rt_perf\", \"iterations\":1000, \"duration\":600}"
