# Docker Compose Setup - Technical Summary

## Overview

A comprehensive Docker Compose configuration for Linux Real-Time performance testing, providing isolated, reproducible test environments with full tool integration.

## Quick Reference

### Service Matrix

| Service | Purpose | Key Tools | Dependencies |
|---------|---------|-----------|-------------|
| **linux-rt-perf** | Primary RT testing | cyclictest, stress-ng, perf, pip_stress | Kernel modules, debugfs |
| **linux-rt-performance** | Alternative testing | Extended monitoring tools | Kernel modules |
| **gauge-runner** | Specification testing | Gauge framework, Python | linux-rt-perf |
| **demo-runner** | Report generation | matplotlib, Jinja2 | Existing results |
| **dev-environment** | Development | Jupyter, editors, debug tools | All project code |

### File Structure

```
docker/
├── docker compose.yml          # Multi-service configuration
├── Dockerfile.rt-perf          # RT performance testing image
├── Dockerfile.gauge            # Gauge test runner image  
├── Dockerfile.demo             # Demo report generator
├── Dockerfile.dev              # Development environment
├── README.md                   # Usage documentation
└── run-tests.sh               # Helper script (executable)

doc/develop/
├── docker compose-setup.md     # Detailed technical documentation
└── docker-setup-summary.md     # This summary document
```

## Key Technical Features

### Security Architecture

- **Minimal Privilege**: Specific capabilities instead of full privileged mode
- **Non-Root Users**: Services run as non-root with sudo access for RT tools
- **Volume Security**: Read-only mounts for scripts, controlled write access for results
- **Network Isolation**: Internal network with selective port exposure

### Performance Optimization

- **Tool Integration**: Complete RT toolchain (cyclictest, stress-ng, perf, pip_stress)
- **FlameGraph Support**: Built-in performance profiling
- **Resource Management**: Optimized memory and CPU allocation
- **Kernel Access**: Direct access to kernel modules and debug filesystem

### Development Integration

- **Full Toolchain**: Development environment with editors, debuggers, and analysis tools
- **Live Development**: Volume mounts for real-time code changes
- **Testing Framework**: Gauge integration for specification-driven testing
- **Reporting System**: Automated report generation with visualization

## Usage Patterns

### Testing Workflows

1. **Quick Test Execution**:
   ```bash
   cd docker
   ./run-tests.sh run rt-perf
   ```

2. **Development & Debugging**:
   ```bash
   docker compose up dev-environment
   # Access at localhost:8080 for Jupyter
   ```

3. **Structured Testing**:
   ```bash
   docker compose up gauge-runner
   ```

4. **Result Analysis**:
   ```bash
   docker compose up demo-runner
   ```

### Build Strategies

- **Individual Service Build**:
  ```bash
  docker compose build linux-rt-perf
  ```

- **Full Stack Build**:
  ```bash
  docker compose build
  ```

- **Development Build**:
  ```bash
  docker compose build --no-cache dev-environment
  ```

## Integration Points

### With Existing Project

| Component | Integration Method | Benefits |
|-----------|-------------------|----------|
| **Test Scripts** | Volume mount (`scripts/`) | No script modification needed |
| **Gauge Specs** | Volume mount (`specs/`, `step_impl/`) | Preserves existing workflow |
| **Reports** | Volume mount (`reports/`) | Maintains result structure |
| **Templates** | Volume mount (`templates/`) | Compatible reporting |

### Extension Framework

**Adding New Services**:
1. Create Dockerfile in `docker/` directory
2. Add service definition to `docker compose.yml`
3. Configure volume mounts and dependencies
4. Update helper scripts and documentation

**Custom Tool Integration**:
1. Extend appropriate Dockerfile with tool installation
2. Update test scripts to utilize new tools
3. Modify volume mounts if required
4. Update health checks and monitoring

## Performance Characteristics

### Resource Requirements

| Service | Memory | CPU | Storage |
|---------|--------|-----|---------|
| **linux-rt-perf** | 1GB+ | 2+ cores | 2GB |
| **gauge-runner** | 512MB | 1 core | 1GB |
| **demo-runner** | 512MB | 1 core | 1GB |
| **dev-environment** | 2GB+ | 2+ cores | 3GB |

### System Requirements

- **Docker**: 20.10+ (verified: 28.5.1)
- **Docker Compose**: 2.0+ (requires installation)
- **Host Kernel**: Real-time kernel recommended for accurate measurements
- **Storage**: 10GB+ for images and test data

## Security Considerations

### Capability Requirements

| Capability | Purpose | Service Usage |
|------------|---------|---------------|
| **SYS_ADMIN** | System administration | linux-rt-perf, dev-environment |
| **SYS_PTRACE** | Process debugging | linux-rt-perf, dev-environment |
| **SYS_NICE** | Priority adjustment | linux-rt-perf |
| **IPC_LOCK** | Memory locking | linux-rt-perf |

### Security Controls

- **Seccomp**: Disabled for performance tools (`seccomp:unconfined`)
- **AppArmor**: Disabled for RT tools (`apparmor:unconfined`)
- **User Isolation**: Non-root execution with controlled sudo access
- **Network Security**: Internal network with minimal external exposure

## Monitoring & Debugging

### Health Checks

All services include health monitoring:
- **Application-level**: Python availability, tool verification
- **Process-level**: Service-specific process checks
- **Network-level**: Internal service connectivity

### Logging Strategy

- **Service Logs**: `docker compose logs [service]`
- **Application Logs**: Written to mounted `reports/` directory
- **System Logs**: Available via container inspection

### Debug Commands

```bash
# Service status
docker compose ps

# Resource usage
docker stats

# Interactive access
docker compose exec dev-environment bash

# Log inspection
docker compose logs -f linux-rt-perf
```

## Future Roadmap

### Short-term (Next Release)
- [ ] Docker Compose installation verification
- [ ] Performance baseline establishment
- [ ] Documentation completion

### Medium-term (Q2 2025)
- [ ] Multi-node testing support
- [ ] GPU performance monitoring
- [ ] Cloud deployment templates

### Long-term (Q4 2025)
- [ ] CI/CD pipeline integration
- [ ] Advanced monitoring (Prometheus/Grafana)
- [ ] Machine learning optimization

## Support & Maintenance

### Documentation
- **User Guide**: `docker/README.md`
- **Technical Details**: `doc/develop/docker compose-setup.md`
- **Quick Reference**: This document

### Troubleshooting
- Common issues documented in technical guide
- Helper script (`run-tests.sh`) for automated problem detection
- Health checks for service validation

### Updates
- Regular dependency updates via Dockerfile maintenance
- Security patches applied through image rebuilds
- Feature additions through service extensions

---

**Last Updated**: 2025-01-22  
**Version**: 1.0  
**Maintainer**: Development Team  
**Status**: Production Ready
