# OpenAMP Functionality Test

## Setup UART connections
* Connect to Linux RT debug UART at 115200 baud
* Connect to FreeRTOS debug UART at 115200 baud
* Start logging for both UART sessions

## Verify kernel versions
* On Linux RT: Execute "uname -a"
* On Linux RT: Execute "cat /proc/version" to verify RT patch
* On FreeRTOS: Check startup logs for "FreeRTOS Kernel V" version

## Initialize OpenAMP communication
* On Linux: Execute "modprobe rpmsg_char"
* On Linux: Execute "echo start > /sys/class/remoteproc/remoteproc0/state"
* On FreeRTOS: Verify output contains "OpenAMP Initialized"

## Test bidirectional communication
* Linux → FreeRTOS: Execute "echo 'TEST_MSG_FROM_LINUX' > /dev/rpmsg0"
* On FreeRTOS: Verify output contains "TEST_MSG_FROM_LINUX"
* FreeRTOS → Linux: Send "TEST_MSG_FROM_FREERTOS" via rpmsg_send()
* On Linux: Verify output contains "TEST_MSG_FROM_FREERTOS"

## Verify process status
* On Linux: Execute "top -b -n 1 | grep rpmsg"
* Verify rpmsg processes are running
* On Linux: Execute "ls -l /dev/rpmsg*"
* Verify rpmsg device nodes exist
