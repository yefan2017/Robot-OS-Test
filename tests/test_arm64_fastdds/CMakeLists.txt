# CMakeLists.txt for FastDDS C++ Test Programs
cmake_minimum_required(VERSION 3.8)
project(FastDDS_CPP_Tests)

# Set C++ standard
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find FastDDS package
find_package(fastrtps REQUIRED)

# Add executable for publisher test
add_executable(fastdds_test_publisher fastdds_test_publisher.cpp)
target_link_libraries(fastdds_test_publisher fastrtps)

# Add executable for subscriber test
add_executable(fastdds_test_subscriber fastdds_test_subscriber.cpp)
target_link_libraries(fastdds_test_subscriber fastrtps)

# Set output directory
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)

# Installation (optional)
install(TARGETS fastdds_test_publisher fastdds_test_subscriber
        RUNTIME DESTINATION bin)
