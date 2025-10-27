# Embedded Linux RT Performance Testing Guide

## Overview
This guide provides instructions for running real-time performance tests on embedded Linux devices with minimal tool availability.

## Available Scripts

### 1. Embedded-Optimized Script
**File:** `scripts/test_1.5_linux_rt_perf_embedded.sh`

**Requirements:**
- ✅ `cyclictest` (essential)
- ✅ `stress` (optional, for basic stress testing)

**Features:**
- POSIX shell compliant (works with `/bin/sh`)
- No external timeout dependency (uses shell-based timeout)
- Graceful degradation for missing tools
- Clear reporting of skipped tests
- Automatic results packaging

### 2. Full-Featured Script
**File:** `scripts/test_1.5_linux_rt_perf.sh`

**Requirements:**
- ✅ `cyclictest` (essential)
- ✅ `pip_stress` (essential for IPC tests)
- ✅ `timeout` (essential)
- ✅ `stress-ng` (optional, for advanced stress testing)
- ✅ `perf` (optional, for flame graphs)

## Quick Start for Embedded Devices

### Step 1: Verify Tool Availability
```bash
# Check essential tools
command -v cyclictest && echo "✓ cyclictest available"
command -v stress && echo "✓ stress available" || echo "⚠ stress not available"

# Check for other tools (optional)
command -v pip_stress && echo "✓ pip_stress available" || echo "❌ pip_stress not available"
```

### Step 2: Run Embedded-Optimized Test
```bash
# Make script executable
chmod +x scripts/test_1.5_linux_rt_perf_embedded.sh

# Run the test
sh scripts/test_1.5_linux_rt_perf_embedded.sh
```

### Step 3: View Results
```bash
# Extract and view results
tar -xzf linux_rt_perf_embedded_*.tar.gz
cat linux_rt_perf_embedded_*/results.log
```

## What Gets Tested

### With Embedded Script:
- ✅ **Interrupt latency** (cyclictest)
- ✅ **Scheduling latency** (cyclictest)
- ✅ **Basic stress test** (if stress available)
- ✅ **System information collection**

### Skipped in Embedded Script:
- ⚠ **Priority inversion test** (requires pip_stress)
- ⚠ **IPC message latency test** (requires pip_stress)
- ⚠ **Flame graph generation** (requires perf/stress-ng)

## Tool Installation for Embedded Devices

### Essential Tools
```bash
# Install rt-tests (includes cyclictest)
# Debian/Ubuntu:
sudo apt-get install rt-tests

# Yocto/OpenEmbedded:
# Add to local.conf: IMAGE_INSTALL_append = " rt-tests"

# Buildroot:
# Select: Target packages -> Hardware handling -> rt-tests
```

### Optional Tools
```bash
# Install stress tool
# Debian/Ubuntu:
sudo apt-get install stress

# Yocto/OpenEmbedded:
# Add to local.conf: IMAGE_INSTALL_append = " stress"
```

## Script Features

### Embedded-Optimized Features:
- **Shell-based timeout**: No external timeout dependency
- **Graceful degradation**: Continues when optional tools missing
- **Clear reporting**: Shows exactly what was tested vs skipped
- **POSIX compliance**: Works with minimal `/bin/sh`
- **Automatic packaging**: Results automatically tar.gz packaged

### Error Handling:
- **Missing cyclictest**: Script exits immediately
- **Missing stress**: Test skipped with clear warning
- **Missing pip_stress**: IPC tests skipped with explanation
- **Missing timeout**: Uses shell-based alternative

## Expected Output

### Successful Run:
```
=== Test Completed ===
Results packaged: linux_rt_perf_embedded_20251027_154103.tar.gz
Available tools used: cyclictest + stress
Skipped tests: Priority inversion, IPC latency, Flame graphs
```

### Results Include:
- Interrupt latency measurements (μs)
- Scheduling latency measurements (μs)
- System information
- Tool availability report
- Skipped tests explanation

## Troubleshooting

### Common Issues:

1. **Permission denied**
   ```bash
   sudo sh scripts/test_1.5_linux_rt_perf_embedded.sh
   ```

2. **cyclictest not found**
   ```bash
   # Install rt-tests package
   sudo apt-get install rt-tests
   ```

3. **Script stops early**
   - Check for missing essential tools
   - Verify cyclictest is installed and in PATH

4. **Timeout issues**
   - Embedded script uses shell-based timeout
   - No external timeout dependency

## Performance Interpretation

### Latency Values:
- **< 10μs**: Excellent real-time performance
- **10-50μs**: Good real-time performance  
- **50-100μs**: Acceptable for many applications
- **> 100μs**: May need optimization

### Stress Test Results:
- Compare latency under load vs baseline
- Look for significant latency increases
- Check for missed deadlines

## Next Steps

1. **Run baseline tests** without system load
2. **Add stress testing** if stress tool available
3. **Compare results** across different system states
4. **Optimize system** based on latency measurements

## Support

For issues with the embedded-optimized script:
1. Check tool availability with `command -v toolname`
2. Verify script syntax with `sh -n scriptname`
3. Check system logs for permission issues
4. Review generated results.log for detailed information
