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
check_tool pip_stress
check_tool timeout

# Optional tools (warn but continue)
check_optional_tool hackbench
check_optional_tool perf
check_optional_tool stress-ng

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

# Step 3: Priority inversion test
run_priority_inversion_test() {
    # Run priority inversion test with real-time latency monitoring
    sudo cyclictest -m -p95 -D 30s -i 1000 -H 10000 -q > "$output_dir/priority_inversion_latency.log" &
    stress_pid=$!
    sudo pip_stress --lock-test -i 1000 > "$output_dir/priority_inversion.log"
    kill "$stress_pid" 2>/dev/null || true
    
    # Extract key metrics
    MAX_INVERSION=$(grep "Max Latencies" "$output_dir/priority_inversion_latency.log" | awk '{print $3}')
    AVG_INVERSION=$(grep "Avg Latencies" "$output_dir/priority_inversion_latency.log" | awk '{print $3}')
    echo "Maximum priority inversion latency: ${MAX_INVERSION}μs" | tee -a "$output_dir/results.log"
    echo "Average priority inversion latency: ${AVG_INVERSION}μs" | tee -a "$output_dir/results.log"
}

run_step 3 $TOTAL_STEPS "Priority inversion test" \
    "run_priority_inversion_test"

# Step 4: IPC message latency test
run_ipc_test() {
    # Run IPC test with real-time latency monitoring
    sudo cyclictest -m -p95 -D 30s -i 1000 -H 10000 -q > "$output_dir/ipc_latency.log" &
    stress_pid=$!
    sudo pip_stress -i 1000 > "$output_dir/ipc.log"
    kill "$stress_pid" 2>/dev/null || true
    
    # Extract key metrics
    MAX_IPC=$(grep "Max Latencies" "$output_dir/ipc_latency.log" | awk '{print $3}')
    AVG_IPC=$(grep "Avg Latencies" "$output_dir/ipc_latency.log" | awk '{print $3}')
    echo "Maximum IPC latency: ${MAX_IPC}μs" | tee -a "$output_dir/results.log"
    echo "Average IPC latency: ${AVG_IPC}μs" | tee -a "$output_dir/results.log"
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
