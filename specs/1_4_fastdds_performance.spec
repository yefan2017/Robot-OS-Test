# FastDDS Performance Test

测试目标
验证FastDDS中间件满足以下指标：
- 自研开源可控的FastDDS分布式实时数据分发服务集成
- 具备良好的可扩展性
- 能承担部分控制算法的通信功能

## Setup environment
* Start FastDDS daemon
* Create publisher and subscriber nodes
* Configure QoS for real-time communication

## Verify basic functionality
* Create test topic with control message type
* Publish test messages from publisher
* Verify messages received by subscriber
* Measure end-to-end latency

## Test scalability
* Add 10 subscriber nodes
* Publish messages to all subscribers
* Verify all nodes receive messages
* Monitor resource usage during scaling

## Test control algorithm communication
* Create control algorithm topic
* Publish trajectory commands
* Subscribe to state feedback
* Verify message delivery for control loop
* Measure latency for control messages

## Generate report
* Collect communication metrics
* Generate performance report
* Save test data
