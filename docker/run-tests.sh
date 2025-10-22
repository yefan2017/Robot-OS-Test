#!/bin/bash
# Helper script for running Linux RT performance tests with Docker Compose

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

# Function to check prerequisites
check_prerequisites() {
    print_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check if we're in the right directory
    if [ ! -f "docker-compose.yml" ]; then
        print_error "Please run this script from the docker directory"
        exit 1
    fi
    
    print_success "Prerequisites check passed"
}

# Function to build images
build_images() {
    print_info "Building Docker images..."
    docker-compose build "$@"
    print_success "Docker images built successfully"
}

# Function to run specific test
run_test() {
    local test_name=$1
    local service_name=""
    
    case $test_name in
        "rt-perf")
            service_name="linux-rt-perf"
            ;;
        "rt-performance")
            service_name="linux-rt-performance"
            ;;
        "gauge")
            service_name="gauge-runner"
            ;;
        "demo")
            service_name="demo-runner"
            ;;
        "dev")
            service_name="dev-environment"
            ;;
        *)
            print_error "Unknown test: $test_name"
            print_info "Available tests: rt-perf, rt-performance, gauge, demo, dev"
            exit 1
            ;;
    esac
    
    print_info "Running $test_name test (service: $service_name)..."
    docker-compose up --build "$service_name"
}

# Function to show logs
show_logs() {
    local service_name=$1
    if [ -z "$service_name" ]; then
        print_info "Showing logs for all services..."
        docker-compose logs -f
    else
        print_info "Showing logs for $service_name..."
        docker-compose logs -f "$service_name"
    fi
}

# Function to clean up
cleanup() {
    print_info "Cleaning up Docker resources..."
    docker-compose down
    print_success "Cleanup completed"
}

# Function to show status
show_status() {
    print_info "Current Docker Compose status:"
    docker-compose ps
}

# Function to show help
show_help() {
    echo "Linux RT Performance Test Runner"
    echo ""
    echo "Usage: $0 [command] [options]"
    echo ""
    echo "Commands:"
    echo "  build [service]     Build Docker images (optionally specific service)"
    echo "  run <test>          Run specific test"
    echo "  logs [service]      Show logs (optionally for specific service)"
    echo "  status              Show current status"
    echo "  clean               Clean up Docker resources"
    echo "  help                Show this help message"
    echo ""
    echo "Available tests:"
    echo "  rt-perf         - Main Linux RT performance test"
    echo "  rt-performance  - Alternative RT performance test"
    echo "  gauge           - Gauge specification tests"
    echo "  demo            - Demo with existing results"
    echo "  dev             - Development environment"
    echo ""
    echo "Examples:"
    echo "  $0 build                    # Build all images"
    echo "  $0 run rt-perf              # Run main RT performance test"
    echo "  $0 logs rt-perf             # Show logs for RT performance test"
    echo "  $0 clean                    # Clean up Docker resources"
}

# Main script logic
main() {
    local command=$1
    local argument=$2
    
    case $command in
        "build")
            check_prerequisites
            build_images "$argument"
            ;;
        "run")
            check_prerequisites
            if [ -z "$argument" ]; then
                print_error "Please specify a test to run"
                show_help
                exit 1
            fi
            run_test "$argument"
            ;;
        "logs")
            check_prerequisites
            show_logs "$argument"
            ;;
        "status")
            check_prerequisites
            show_status
            ;;
        "clean")
            check_prerequisites
            cleanup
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
