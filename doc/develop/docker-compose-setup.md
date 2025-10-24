# Docker Compose Setup for Linux RT Performance Testing

## Architecture Overview

### Multi-Service Design
The Docker Compose setup implements a modular architecture with specialized services for different testing scenarios:

```mermaid
graph TB
    A[Docker Compose] --> B[linux-rt-perf]
    A --> C[linux-rt-performance]
    A --> D[gauge-runner]
    A --> E[demo-runner]
    A --> F[dev-environment]
    
    B --> G[RT Tools Suite]
    C --> H[System Monitoring]
    D --> I[Gauge Framework]
    E --> J[Report Generation]
    F --> K[Development Tools]
    
    G --> L[cyclictest]
    G --> M[stress-ng]
    G --> N[perf]
    G --> O[pip_stress]
    
    I --> P[Spec Execution]
    I --> Q[HTML Reports]
    
    J --> R[Data Analysis]
    J --> S[Visualization]
    
    K --> T[Jupyter]
    K --> U[Code Editor]
    K --> V[Debug Tools]
```

## Service Specifications

### 1. linux-rt-perf Service

**Purpose**: Primary Linux RT performance testing with comprehensive tool suite

**Configuration**:
```yaml
linux-rt-perf:
  build:
    context: ..
    dockerfile: docker/Dockerfile.rt-perf
  privileged: true
  cap_add:
    - SYS_ADMIN
    - SYS_PTRACE
    - SYS_NICE
    - IPC_LOCK
  security_opt:
    - seccomp:unconfined
    - apparmor:unconfined
```

**Tools Installed**:
- **RT Testing**: cyclictest, stress-ng, rt-tests
- **Performance Analysis**: perf, strace, ltrace
- **System Monitoring**: hwloc, numactl, iperf3
- **FlameGraph**: Complete flame graph generation stack
- **Custom Tools**: pip_stress (built from LTP source)

**Volume Mounts**:
- `../scripts:/app/scripts:ro` - Test scripts (read-only)
- `../reports:/app/reports` - Test results (read-write)
- `/lib/modules:/lib/modules:ro` - Kernel modules
- `/sys/kernel/debug:/sys/kernel/debug:rw` - Debug filesystem

### 2. linux-rt-performance Service

**Purpose**: Alternative test script execution with system monitoring

**Configuration**:
```yaml
linux-rt-performance:
  build:
    context: ..
    dockerfile: docker/Dockerfile.rt-perf
  privileged: true
  command: ["/app/scripts/linux-rt-performance.sh"]
```

**Features**:
- Extended system monitoring during tests
- Comprehensive result packaging
- Background monitoring processes (top, vmstat)

### 3. gauge-runner Service

**Purpose**: Execute Gauge specifications for structured testing

**Configuration**:
```yaml
gauge-runner:
  build:
    context: ..
    dockerfile: docker/Dockerfile.gauge
  volumes:
    - ../specs:/app/specs:ro
    - ../step_impl:/app/step_impl:ro
  depends_on:
    - linux-rt-perf
```

**Gauge Components**:
- **Gauge Core**: Test specification framework
- **Python Plugin**: Step implementation execution
- **HTML Report**: Test result visualization
- **Dependencies**: OpenJDK 11, Python 3.8+

### 4. demo-runner Service

**Purpose**: Process existing test results and generate reports

**Configuration**:
```yaml
demo-runner:
  build:
    context: ..
    dockerfile: docker/Dockerfile.demo
  environment:
    - DEMO_MODE=true
  command: ["python", "run_demo.py", "--report-only"]
```

**Features**:
- Local result processing (no remote execution)
- HTML report generation with charts
- Data visualization using matplotlib
- Template-based reporting with Jinja2

### 5. dev-environment Service

**Purpose**: Interactive development environment with all tools

**Configuration**:
```yaml
dev-environment:
  build:
    context: ..
    dockerfile: docker/Dockerfile.dev
  ports:
    - "8080:8080"
  tty: true
  stdin_open: true
```

**Development Tools**:
- **Editors**: vim, nano
- **Monitoring**: htop, tree
- **Python Development**: pylint, autopep8, black, pytest
- **Jupyter**: Interactive notebooks for data analysis
- **Version Control**: git with proper bash configuration

## Security Architecture

### Privilege Model

**Minimal Privilege Principle**:
```yaml
# Instead of full privileged mode, use specific capabilities:
cap_add:
  - SYS_ADMIN    # System administration operations
  - SYS_PTRACE   # Process tracing and debugging
  - SYS_NICE     # Nice value adjustments
  - IPC_LOCK     # Lock memory for RT processes
```

**Security Options**:
```yaml
security_opt:
  - seccomp:unconfined    # Disable seccomp filtering for perf
  - apparmor:unconfined   # Disable AppArmor for RT tools
```

### User Management

**Non-Root Execution**:
```dockerfile
# Create non-root user with sudo access
RUN useradd -m -s /bin/bash tester && \
    echo "tester ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

USER tester
```

**Volume Security**:
- Script directories mounted as read-only
- Reports directory with proper user permissions
- Kernel modules mounted read-only

## Network Configuration

### Default Network
```yaml
networks:
  default:
    name: rt-test-network
```

**Features**:
- Isolated network for test services
- Service discovery via container names
- No external network exposure (except dev environment)

### Port Mapping
- **dev-environment**: Port 8080 for Jupyter/web interfaces
- **Other services**: No external ports (internal communication only)

## Volume Strategy

### Host-Container Data Flow

```mermaid
graph LR
    A[Host Scripts] --> B[Container /app/scripts]
    C[Container Results] --> D[Host /reports]
    E[Host Kernel] --> F[Container /lib/modules]
    G[Host DebugFS] --> H[Container /sys/kernel/debug]
```

### Volume Types

1. **Read-Only Volumes**:
   - Scripts and specifications
   - Kernel modules and headers
   - Template files

2. **Read-Write Volumes**:
   - Test results and reports
   - Temporary files
   - Log directories

3. **System Volumes**:
   - Kernel debug filesystem
   - Process information
   - System statistics

## Environment Configuration

### Core Environment Variables

```yaml
environment:
  - FLAMEGRAPH_DIR=/app/FlameGraph
  - DEMO_MODE=false
  - PYTHONPATH=/app
  - TZ=Asia/Hong_Kong
  - DEBIAN_FRONTEND=noninteractive
```

### Service-Specific Variables

**linux-rt-perf**:
- `FLAMEGRAPH_DIR`: Path to flame graph tools
- `DEMO_MODE`: Control demo behavior

**gauge-runner**:
- `PYTHONPATH`: Python module search path

**demo-runner**:
- `DEMO_MODE=true`: Enable demo processing

## Build Optimization

### Multi-Stage Build Strategy

**Base Layer** (Common Dependencies):
```dockerfile
FROM ubuntu:20.04
RUN apt-get update && apt-get install -y \
    build-essential \
    python3 \
    python3-pip
```

**Tool-Specific Layers**:
```dockerfile
# RT Tools Layer
RUN apt-get install -y rt-tests stress-ng perf

# Development Tools Layer  
RUN apt-get install -y vim htop jupyter

# Gauge Framework Layer
RUN curl -SsL https://downloads.gauge.org/stable | sh
```

### Cache Optimization

**Order of Operations**:
1. Base system packages
2. Python dependencies (requirements.txt)
3. Tool installations
4. Project code copy
5. User and permission setup

## Health Monitoring

### Service Health Checks

```yaml
healthcheck:
  test: ["CMD", "python3", "-c", "import sys; sys.exit(0)"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 5s
```

**Service-Specific Health Checks**:

- **linux-rt-perf**: `ps aux | grep cyclictest`
- **gauge-runner**: `gauge --version`
- **demo-runner**: Python import check
- **dev-environment**: Python availability

## Performance Considerations

### Resource Allocation

**Memory Requirements**:
- Base service: 512MB
- RT testing: 1GB+ (for stress tests)
- Development: 2GB+ (for tooling)

**CPU Requirements**:
- RT tests benefit from CPU isolation
- Development environment: 2+ cores recommended
- Gauge tests: 1 core sufficient

### Kernel Requirements

**Host System**:
- Real-time kernel recommended for accurate measurements
- Kernel headers for perf tool
- Debug symbols for detailed analysis

**Container Access**:
- `/lib/modules` for kernel module access
- `/sys/kernel/debug` for performance counters
- `/proc` for process information

## Troubleshooting Guide

### Common Issues

**Permission Denied**:
```bash
# Fix volume permissions
sudo chown -R $USER:$USER ../reports
```

**Missing Tools**:
```bash
# Check tool availability in container
docker exec -it linux-rt-perf-test which cyclictest
```

**Performance Counters**:
```bash
# Enable perf in container
echo 1 > /proc/sys/kernel/perf_event_paranoid
```

**Network Issues**:
```bash
# Check service connectivity
docker compose exec gauge-runner ping linux-rt-perf
```

### Debug Commands

**Service Inspection**:
```bash
# Check service status
docker compose ps

# View service logs
docker compose logs linux-rt-perf

# Interactive debugging
docker compose run --rm dev-environment
```

**Resource Monitoring**:
```bash
# Container resource usage
docker stats

# Detailed container info
docker inspect linux-rt-perf-test
```

## Integration Points

### With Existing Project

**Script Integration**:
- Mounts existing `scripts/` directory
- Preserves current script behavior
- Maintains result directory structure

**Gauge Integration**:
- Uses existing `specs/` and `step_impl/` directories
- Maintains Gauge configuration
- Preserves report generation

**Reporting Integration**:
- Compatible with existing report templates
- Maintains data format consistency
- Supports all visualization components

### Extension Points

**Adding New Services**:
1. Create new Dockerfile in `docker/` directory
2. Add service definition to `docker compose.yml`
3. Update volume mounts and dependencies
4. Add to helper scripts

**Custom Tool Integration**:
1. Add tool installation to appropriate Dockerfile
2. Update volume mounts if needed
3. Modify test scripts to use new tools
4. Update documentation

## Future Enhancements

### Planned Improvements

1. **Multi-Node Testing**: Distributed RT performance testing
2. **GPU Support**: CUDA and OpenCL performance monitoring
3. **Cloud Integration**: AWS/GCP container deployment
4. **CI/CD Pipeline**: Automated testing and reporting
5. **Advanced Monitoring**: Prometheus/Grafana integration

### Scalability Considerations

- Horizontal scaling for multiple test targets
- Resource isolation for concurrent tests
- Result aggregation for distributed testing
- Centralized logging and monitoring

---

*Last Updated: $(date +%Y-%m-%d)*  
*Maintainer: Development Team*  
*Version: 1.0*
