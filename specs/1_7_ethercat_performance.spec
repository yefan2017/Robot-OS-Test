# EtherCAT Performance Test

测试目标
验证EtherCAT主站满足以下指标：
- 主站协议栈最小循环周期 less than 1ms (1.7)
- 主站和单从站通信响应时间 less than 50μs (1.7)
- 通信抖动 less than 20μs (1.7)
- 主站网络带宽 greater than 100Mbps (1.7)

## Setup environment
* Start EtherCAT master with DC sync and cycle time 900μs
* Configure PDO size 128 bytes
* Connect to one slave device

## Test system response time
* Measure response time for 1000 cycles
* Calculate P99 response time
* Verify P99 response time less than 15μs

## Test cycle time stability
* Monitor actual cycle times for 1000 cycles
* Verify minimum cycle time less than 1ms
* Verify cycle time jitter less than 20μs

## Test communication response time with single slave
* Measure response time for 1000 cycles
* Calculate P99 response time
* Verify P99 response time less than 50μs

## Test network bandwidth
* Start iperf3 test for 60 seconds
* Verify average bandwidth greater than 100Mbps

## Generate report
* Collect all test data
* Generate performance report
