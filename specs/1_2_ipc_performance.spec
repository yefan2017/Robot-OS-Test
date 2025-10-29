# IPC Performance Test

## Setup environment
* Start IPC with shared memory and RPMsg between Linux and FreeRTOS
* Configure 99 priority levels in the system
* Initialize stress-ng for background load

## Verify basic IPC functionality
* Send test message from Linux to FreeRTOS
* Verify message received correctly
* Send response from FreeRTOS to Linux
* Verify response received correctly

## Measure IPC latency under normal load
* Run pmqtest with 128-byte messages and priority 99
* Run ptsematest for POSIX mutex synchronization latency
* Repeat test 1000 times
* Record minimum, average, and maximum latency
* Verify P99 latency less than 15μs

## Measure IPC latency under stress load
* Start CPU stress with: \"stress-ng --cpu 4\"
* Start memory stress with: \"stress-ng --vm 2\"
* Repeat IPC latency test with pmqtest and ptsematest 1000 times
* Verify P99 latency less than 15μs under stress

## Verify process priority handling
* Start 99 cyclictest processes with priorities 1-99
* Verify all processes are running
* Run pi_stress test to monitor priority inversion events
* Verify no priority inversion exceeds 150μs
