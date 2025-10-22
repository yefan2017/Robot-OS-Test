#!/bin/bash
# Enhanced Development Scripts for Robot OS Test Development Environment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if development image exists
check_dev_image() {
    if docker images | grep -q "robot-os-test-dev"; then
        return 0
    else
        return 1
    fi
}

# Function to start development environment
start_dev_environment() {
    print_info "Starting development environment..."
    
    if ! check_dev_image; then
        print_error "Development image not found. Please build it first."
        print_info "Run: docker build -f docker/Dockerfile.dev -t robot-os-test-dev:latest ."
        exit 1
    fi
    
    # Create development container with proper mounts
    docker run -it --rm \
        --name rt-dev-session \
        --privileged \
        --cap-add=SYS_ADMIN \
        --cap-add=SYS_PTRACE \
        --cap-add=SYS_NICE \
        --security-opt seccomp=unconfined \
        --security-opt apparmor=unconfined \
        -v $(pwd):/app \
        -v /lib/modules:/lib/modules:ro \
        -v /sys/kernel/debug:/sys/kernel/debug:rw \
        -p 8080:8080 \
        -p 8888:8888 \
        robot-os-test-dev:latest \
        /bin/bash
}

# Function to run quick RT tests
run_quick_rt_tests() {
    print_info "Running quick RT performance tests..."
    
    if ! check_dev_image; then
        print_error "Development image not found. Please build it first."
        exit 1
    fi
    
    docker run -it --rm \
        --privileged \
        --cap-add=SYS_ADMIN \
        --cap-add=SYS_PTRACE \
        --cap-add=SYS_NICE \
        -v $(pwd):/app \
        -v /lib/modules:/lib/modules:ro \
        robot-os-test-dev:latest \
        bash -c "
        echo '=== Quick RT Performance Tests ==='
        echo '1. Testing cyclictest...'
        sudo cyclictest --duration=10s --priority=80 --interval=200 --histogram=100
        echo ''
        echo '2. Testing stress-ng...'
        stress-ng --cpu 2 --timeout 5s --metrics-brief
        echo ''
        echo '3. Testing system tools...'
        which strace && which ltrace && which hwloc-ls
        echo '=== Quick Tests Complete ==='
        "
}

# Function to start Jupyter development
start_jupyter_dev() {
    print_info "Starting Jupyter development environment..."
    
    if ! check_dev_image; then
        print_error "Development image not found. Please build it first."
        exit 1
    fi
    
    docker run -d --rm \
        --name jupyter-dev \
        --privileged \
        --cap-add=SYS_ADMIN \
        --cap-add=SYS_PTRACE \
        -v $(pwd):/app \
        -v /lib/modules:/lib/modules:ro \
        -p 8888:8888 \
        robot-os-test-dev:latest \
        jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root
    
    print_success "Jupyter Lab started on http://localhost:8888"
    print_info "Token will be displayed in container logs. Check with: docker logs jupyter-dev"
}

# Function to run Gauge tests in development
run_gauge_dev() {
    local spec_file=${1:-"specs/1_5_linux_rt_performance.spec"}
    
    print_info "Running Gauge test: $spec_file"
    
    if ! check_dev_image; then
        print_error "Development image not found. Please build it first."
        exit 1
    fi
    
    docker run -it --rm \
        -v $(pwd):/app \
        robot-os-test-dev:latest \
        bash -c "
        cd /app
        gauge run $spec_file
        "
}

# Function to build development image
build_dev_image() {
    print_info "Building development image..."
    
    docker build -f docker/Dockerfile.dev -t robot-os-test-dev:latest .
    
    if [ $? -eq 0 ]; then
        print_success "Development image built successfully"
    else
        print_error "Failed to build development image"
        exit 1
    fi
}

# Function to clean development environment
clean_dev_environment() {
    print_info "Cleaning development environment..."
    
    # Stop and remove containers
    docker stop jupyter-dev 2>/dev/null || true
    docker stop rt-dev-session 2>/dev/null || true
    docker rm jupyter-dev 2>/dev/null || true
    docker rm rt-dev-session 2>/dev/null || true
    
    # Remove dangling images
    docker image prune -f
    
    print_success "Development environment cleaned"
}

# Function to show development status
show_dev_status() {
    print_info "Development Environment Status:"
    
    echo ""
    echo "=== Docker Images ==="
    docker images | grep -E "(robot-os-test|ubuntu)"
    
    echo ""
    echo "=== Running Containers ==="
    docker ps | grep -E "(jupyter-dev|rt-dev-session)"
    
    echo ""
    echo "=== Available Tools ==="
    if check_dev_image; then
        docker run --rm robot-os-test-dev:latest bash -c "
            echo 'RT Tools:'
            which cyclictest && cyclictest --version 2>/dev/null || echo 'cyclictest: available'
            which stress-ng && stress-ng --version 2>/dev/null | head -1
            which strace && strace --version 2>/dev/null | head -1
            
            echo ''
            echo 'Python Environment:'
            python --version
            pip list | grep -E '(gauge|numpy|pandas|matplotlib)' | head -10
            
            echo ''
            echo 'Gauge Framework:'
            gauge --version 2>/dev/null && gauge config
        " 2>/dev/null || true
    else
        print_warning "Development image not built"
    fi
}

# Function to run development tests
run_dev_tests() {
    local test_type=${1:-"all"}
    
    print_info "Running development tests: $test_type"
    
    case $test_type in
        "rt")
            run_quick_rt_tests
            ;;
        "gauge")
            run_gauge_dev
            ;;
        "python")
            docker run --rm -v $(pwd):/app robot-os-test-dev:latest \
                bash -c "cd /app && python -m pytest tests/ -v"
            ;;
        "all")
            run_quick_rt_tests
            echo ""
            run_gauge_dev
            echo ""
            docker run --rm -v $(pwd):/app robot-os-test-dev:latest \
                bash -c "cd /app && python -m pytest tests/ -v"
            ;;
        *)
            print_error "Unknown test type: $test_type"
            print_info "Available types: rt, gauge, python, all"
            exit 1
            ;;
    esac
}

# Function to show help
show_help() {
    echo "Robot OS Test - Development Environment Scripts"
    echo ""
    echo "Usage: $0 [command] [options]"
    echo ""
    echo "Commands:"
    echo "  build              Build development image"
    echo "  start              Start interactive development session"
    echo "  jupyter            Start Jupyter development environment"
    echo "  test [type]        Run development tests (rt, gauge, python, all)"
    echo "  gauge [spec]       Run Gauge specification tests"
    echo "  status             Show development environment status"
    echo "  clean              Clean development environment"
    echo "  help               Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 build                    # Build development image"
    echo "  $0 start                    # Start interactive development session"
    echo "  $0 jupyter                  # Start Jupyter on port 8888"
    echo "  $0 test rt                  # Run quick RT performance tests"
    echo "  $0 test all                 # Run all development tests"
    echo "  $0 gauge specs/1_5_linux_rt_performance.spec"
    echo "  $0 status                   # Show development status"
    echo "  $0 clean                    # Clean development environment"
}

# Main script logic
main() {
    local command=$1
    local argument=$2
    
    case $command in
        "build")
            build_dev_image
            ;;
        "start")
            start_dev_environment
            ;;
        "jupyter")
            start_jupyter_dev
            ;;
        "test")
            run_dev_tests "$argument"
            ;;
        "gauge")
            run_gauge_dev "$argument"
            ;;
        "status")
            show_dev_status
            ;;
        "clean")
            clean_dev_environment
            ;;
        "help"|"")
            show_help
            ;;
        *)
            print_error "Unknown command: $command"
            show_help
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
