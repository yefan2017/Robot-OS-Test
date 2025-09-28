#!/bin/bash
echo "==== Starting WSL Cyclictest ===="
date

# Basic system monitoring
top -b -d 1 -n 60 > cpu.log &
vmstat 1 60 > mem.log &

# Run cyclictest with sudo
sudo cyclictest -m -p90 -h1000 -l100000 -i200 -D60 > latency.log 2>&1

echo "==== Test Complete ===="
date
echo "Results saved to: latency.log, cpu.log, mem.log"
