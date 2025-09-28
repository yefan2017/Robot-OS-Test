# EtherCAT Extreme Performance Test

测试目标
验证EtherCAT主站满足以下指标：
- 自研EtherCAT主站集成到实时内核 (1.3)
- 系统响应时间 less than 15μs (1.3)

## Setup environment
* Start EtherCAT master with DC sync and cycle time 500μs PDO size 32 bytes
```
sudo ethercatctl start --dc-sync --cycle-time 500 --pdo-size 32
```
* Bind to CPU core
```
taskset -pc 1 $(pgrep ethercat)
```
* Verify slave connection
```
ethercat slaves -v
```

## Verify installation in real-time kernel
* Monitor EtherCAT process
```
top -p $(pgrep ethercat) -H
```
* Check CPU usage of EtherCAT threads
* Verify journal logs
```
journalctl -u ethercat -f | grep -E 'Distributed Clock synchronized|Process Data Object mapping enabled'
```

## Test system response time
* Measure response time for 1000 cycles
```
for i in {1..1000}; do ecrt_slave_reg_write 0x0900 $(date +%s%N); sleep 0.0005; done > latency_data.csv
```
* Calculate P99 response time
* Verify P99 response time less than 15μs

## Generate report
* Collect all test data
* Analyze results
```
python3 latency_analysis.py
```

* Generate performance report

