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
* Run hackbench with strace monitoring
* Measure lock wait times
* Verify maximum priority inversion less than or equal to 150μs

## Test IPC message latency
* Run pip_stress test with 1000 iterations
* Measure message latency
* Verify maximum message latency less than or equal to 200μs

## Generate report
* Collect all test results
* Generate HTML performance report
* Save test data to JSON file
