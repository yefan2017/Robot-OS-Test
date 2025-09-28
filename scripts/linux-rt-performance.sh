#!/bin/bash
# Linux RT Performance Test Suite - Heavy Data Collection
RESULTS_DIR="linux_rt_results_$(date +%Y%m%d_%H%M%S)"
mkdir -p $RESULTS_DIR

echo "==== Starting Linux RT Performance Tests ===="
date

# 1. Interrupt Latency Test
echo "[1/4] Running Interrupt Latency Test..."
sudo cyclictest -m -p90 -h1000 -l10000 -i200 -D24h > $RESULTS_DIR/interrupt_latency.log

# 2. Scheduling Latency Test
echo "[2/4] Running Scheduling Latency Test..."
sudo cyclictest -t5 -m -p95 -n -i1000 -l100000 > $RESULTS_DIR/scheduling_latency.log

# 3. Priority Inversion Test
echo "[3/4] Running Priority Inversion Test..."
hackbench -s 512 -l 2000 -g 10 -f 25 &
PID=$!
sudo strace -T -ttt -o $RESULTS_DIR/priority_inversion_strace.log -p $PID
kill $PID

# 4. Process Communication Test
echo "[4/4] Running Process Communication Test..."
pip_stress -t 10 -s 128 -c 10 -m 200 > $RESULTS_DIR/ipc_latency.log

# System monitoring during tests
top -b -d 1 -n 60 > $RESULTS_DIR/top.log &
vmstat 1 60 > $RESULTS_DIR/vmstat.log &

# Compress results (max 100MB)
echo "Compressing results..."
tar czf $RESULTS_DIR.tar.gz --exclude="*.tar.gz" -C $RESULTS_DIR . --checkpoint=100000
rm -rf $RESULTS_DIR

echo "==== Linux RT Tests Complete ===="
date
echo "Results saved to: $RESULTS_DIR.tar.gz"
