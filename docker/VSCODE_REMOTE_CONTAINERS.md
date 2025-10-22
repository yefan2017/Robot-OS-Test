# VS Code Remote Containers Setup for RT Performance Testing

## Quick Start

1. **Install VS Code Remote Containers Extension**
   - Install the "Remote - Containers" extension from the VS Code marketplace

2. **Open Project in Container**
   - Open the project in VS Code
   - Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
   - Type "Remote-Containers: Reopen in Container"
   - Select the option and wait for the container to build

3. **Test RT Performance**
   - Open a terminal in VS Code
   - Run RT performance tests:
   ```bash
   # Test cyclictest (run as root for RT scheduling)
   sudo cyclictest --duration=5 --priority=80 --interval=1000 --histogram=100
   
   # Test stress-ng
   stress-ng --cpu 4 --timeout 10s
   
   # Run Gauge tests
   gauge run specs/1_5_linux_rt_performance.spec
   ```

## Available Tools

The container includes all necessary RT testing tools:

- **RT Testing**: `cyclictest`, `stress-ng`, `rt-tests`
- **Performance Analysis**: `perf`, `strace`, `ltrace`, `hwloc`
- **Network Testing**: `iperf3`
- **Development**: Python 3.8, Gauge framework, FlameGraph

## Running Tests

### Basic RT Performance Test
```bash
# Run cyclictest with real-time scheduling
sudo cyclictest --duration=10 --priority=99 --interval=1000 --histogram=100
```

### Stress Test with Monitoring
```bash
# Start stress test
stress-ng --cpu 4 --io 2 --vm 1 --timeout 30s &

# Monitor during stress
sudo cyclictest --duration=30 --priority=80 --interval=1000
```

### Gauge Specification Tests
```bash
# Run all Gauge tests
gauge run specs/

# Run specific RT performance test
gauge run specs/1_5_linux_rt_performance.spec
```

## Development Workflow

1. **Code in Container**: All development happens inside the container
2. **Real-time Testing**: Run RT tests directly in the container
3. **Debugging**: Use VS Code debugging tools with container environment
4. **File Access**: All project files are mounted in the container

## Troubleshooting

### Permission Issues
```bash
# If RT scheduling fails, run as root
sudo cyclictest --duration=5 --priority=80 --interval=1000
```

### Container Build Issues
- Ensure Docker is running
- Check available disk space
- Verify network connectivity for package downloads

### Performance Counters
```bash
# Enable perf in container
echo 1 | sudo tee /proc/sys/kernel/perf_event_paranoid
```

## Benefits

- **Consistent Environment**: Same tools and versions across all systems
- **Isolated Testing**: No interference with host system
- **Easy Setup**: One-click container rebuild
- **Full Toolchain**: All RT testing tools pre-installed
- **VS Code Integration**: Full IDE support with debugging

## Next Steps

1. Explore the available test scripts in `scripts/` directory
2. Run the demo test suite: `python run_demo.py --remote-shell --wsl`
3. Generate performance reports using the built-in reporting tools
4. Customize test parameters in the configuration files
