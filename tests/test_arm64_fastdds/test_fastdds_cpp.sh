#!/bin/bash

echo "=== FastDDS C++ Test for ARM64 ==="
echo "Testing FastDDS 2.6.1 C++ programs on embedded Linux"

# Create timestamped output directory
timestamp=$(date +%Y%m%d_%H%M%S)
output_dir="fastdds_cpp_test_$timestamp"
mkdir -p "$output_dir"

# Step 1: Verify FastDDS installation
echo "Step 1: Verifying FastDDS installation..."
echo "Checking FastDDS libraries..."
ldconfig -p | grep fastrtps > "$output_dir/library_check.log" 2>&1
if [ $? -eq 0 ]; then
    echo "✓ FastRTPS library found"
else
    echo "✗ FastRTPS library not found"
    exit 1
fi

# Step 2: Test pkg-config
echo "Step 2: Testing pkg-config..."
pkg-config --exists fastrtps
if [ $? -eq 0 ]; then
    echo "✓ FastDDS pkg-config working"
else
    echo "✗ FastDDS pkg-config not working"
    exit 1
fi

# Step 3: Build C++ test programs
echo "Step 3: Building C++ test programs..."
mkdir -p build
cd build

# Check if CMakeLists.txt exists
if [ ! -f ../CMakeLists.txt ]; then
    echo "✗ CMakeLists.txt not found"
    exit 1
fi

# Build the programs
cmake .. > ../"$output_dir"/cmake_build.log 2>&1
if [ $? -ne 0 ]; then
    echo "✗ CMake configuration failed"
    cat ../"$output_dir"/cmake_build.log
    exit 1
fi

make -j$(nproc) >> ../"$output_dir"/cmake_build.log 2>&1
if [ $? -ne 0 ]; then
    echo "✗ Build failed"
    cat ../"$output_dir"/cmake_build.log
    exit 1
fi

echo "✓ C++ test programs built successfully"

# Step 4: Test publisher
echo "Step 4: Testing publisher..."
./bin/fastdds_test_publisher 5 > ../"$output_dir"/publisher_test.log 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Publisher test passed"
else
    echo "✗ Publisher test failed"
    cat ../"$output_dir"/publisher_test.log
    exit 1
fi

# Step 5: Test subscriber
echo "Step 5: Testing subscriber..."
./bin/fastdds_test_subscriber 3 > ../"$output_dir"/subscriber_test.log 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Subscriber test passed"
else
    echo "✗ Subscriber test failed"
    cat ../"$output_dir"/subscriber_test.log
    exit 1
fi

# Step 6: Generate test report
echo "Step 6: Generating test report..."

cat > ../"$output_dir"/cpp_test_report.md << EOF
# FastDDS C++ Test Report (ARM64)

## Test Summary
- **Test Date**: $(date)
- **FastDDS Version**: 2.6.1
- **Architecture**: ARM64
- **Test Environment**: Embedded Linux
- **Overall Result**: PASS

## Test Results
1. **Library Verification**: ✓ PASS
2. **pkg-config Test**: ✓ PASS  
3. **C++ Build**: ✓ PASS
4. **Publisher Test**: ✓ PASS
5. **Subscriber Test**: ✓ PASS

## Test Programs
- **Publisher**: fastdds_test_publisher
- **Subscriber**: fastdds_test_subscriber

## Build Information
- **CMake Version**: $(cmake --version | head -1)
- **Compiler**: $(g++ --version | head -1)
- **Build Type**: Release

## Next Steps
- Deploy to target ARM64 device
- Test with real control algorithms
- Validate in multi-node setup

EOF

echo "=== C++ Test Completed ==="
echo "Results saved to: $output_dir/"
echo "View report: cat $output_dir/cpp_test_report.md"
echo "FastDDS C++ test completed successfully"

# Copy built binaries to output directory for deployment
cp bin/fastdds_test_publisher bin/fastdds_test_subscriber ../"$output_dir"/
echo "Binaries copied to: $output_dir/"

cd ..
