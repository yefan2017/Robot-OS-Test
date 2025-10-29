# Linux RT Performance Test

测试目标
验证Linux实时操作系统满足以下指标：
- 平均中断延迟 less than or equal to 150μs
- 最大调度延迟 less than or equal to 50μs
- 最大优先级反转延迟 less than or equal to 150μs
- 实时进程间消息延迟 less than or equal to 200μs

## Test interrupt latency
* Run cyclictest with priority 90 and interval 200μs
* Measure average interrupt latency
* Verify average latency less than or equal to 150μs

## Test scheduling latency
* Run cyclictest with 5 threads at priority 95 and interval 1000μs
* Measure maximum scheduling latency
* Verify maximum latency less than or equal to 50μs

## Test priority inversion
* Run pi_stress test with 10 threads and 1000 iterations
* Measure priority inheritance performance
* Verify maximum priority inversion less than or equal to 150μs
* (Optional) Monitor with strace/ftrace for detailed analysis

## Test IPC message latency
* Run pmqtest with 5 threads at priority 99
* Measure POSIX message queue latency
* Verify maximum message latency less than or equal to 200μs
* (Optional) Monitor with perf for performance analysis

## Generate report
* Collect all test results
* Gauge generate HTML performance report
* Save test data to JSON/JSONL file
