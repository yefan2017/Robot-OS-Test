# 项目设计与功能概览

## Quick Start: Docker Shell 模式

*[For detailed quick testing pipeline, see QUICK_START.md - Quick Testing Pipeline](#)*

run_gauge.sh
```bash
#!/bin/bash

# 到项目目录，从示例复制环境文件
cp .env.example .env
# 配置.env 使用WSL2连接
# 配置.env 使用SSH连接
# 配置.env 使用UART连接

# mamba激活Gauge环境, 环境名称例如gauge_env，mamba命令兼容conda
conda activate gauge_env

# 运行全部测试
gauge run specs/

# 运行单个测试
gauge run specs/1_1_openamp_functionality.spec
gauge run specs/1_2_ipc_performance.spec
gauge run specs/1_3_ethercat_extreme_perf.spec
gauge run specs/1_4_fastdds_performance.spec
gauge run specs/1_5_linux_rt_performance.spec
gauge run specs/1_6_freertos_performance.spec
gauge run specs/1_7_ethercat_performance.spec


# 打开报告目录
echo "所有测试完成！报告文档位置: reports/"
```

```mermaid
graph TD
    A[Start Test] --> B[run_gauge.sh]
    B --> C[Load .env config]
    C --> D[Execute Specs]
    D --> E[Archive Results]
    E --> F[Validate Thresholds]
    F --> G[Generate Reports]
```
## Remote Shell 模式

.env 环境文件里配置好wsl链接参数, 遥控被测“Windows Subsystem for Linux（简称WSL）”运行shell，采集数据。部分指标测试。
```bash
run_demo.py --remote-shell --wsl
```

```mermaid
graph TD
    A[用户执行命令] -->|run_demo.py --remote-shell --wsl| B[初始化环境]
    B --> C[设置DEMO_MODE=true]
    B --> D[配置WSL连接参数]
    C --> E[连接管理器初始化]
    D --> E
    E --> F{WSL连接成功?}
    F -->|是| G[检测WSL主目录]
    F -->|否| H[显示错误信息并退出]
    G --> I[加载命令定义]
    I --> J[读取测试套件配置]
    J --> K[传输测试脚本到WSL]
    K --> L[设置脚本执行权限]
    L --> M[在WSL中执行测试脚本]
    M --> N[收集测试结果]
    N --> O[传输结果文件到本地]
    O --> P[处理生成测试报告]
    P --> Q[完成演示流程]

    subgraph LOCAL本地环境
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        O
        P
        Q
    end

    subgraph WSL环境
        L
        M
        N
    end

    classDef local fill:#fff,stroke:#333
    classDef wsl fill:#f0f0f0,stroke:#666

    class A,B,C,D,E,F,G,H,I,J,K,O,P,Q local
    class L,M,N wsl
```

## tree -L

```txt
robot-os-test/
├── LICENSE
├── README.md
├── command/
│   ├── __init__.py
│   ├── command_executor.py        # 命令执行器
│   ├── command_optimizer.py       # 命令优化器
│   └── parametrized_command.py    # 参数化命令管理
├── connection/
│   ├── __init__.py
│   ├── connection_manager.py      # 连接管理
│   └── file_transfer.py           # 文件传输功能
├── env/
│   └── default/
│       ├── default.properties
│       └── python.properties
├── logs/
│   └── lsp.log
├── manifest.json
├── optimization/
│   ├── __init__.py
│   ├── bayesian_optimizer.py      # 贝叶斯优化器
│   └── param_selector.py          # 参数选择器
├── param_management/
│   ├── __init__.py
│   ├── exceptions.py             # 参数预处理错误
│   ├── param_database.py         # 参数数据库
│   ├── param_extractor.py        # 参数提取器
│   ├── param_formatter.py        # 参数格式化器
│   ├── param_optimizer.py        # 参数优化器
│   ├── param_validator.py        # 参数验证器
│   └── tool_metadata.py          # 版本等超参数提取
├── pressure_test/
│   ├── __init__.py
│   ├── coverage_reporter.py      # 覆盖率报告
│   └── pressure_manager.py       # 压力测试管理
├── reports/
│   ├── ipc_report_20250709_123943.json
│   └── ipc_report_20250709_124022.json
├── requirements.txt              # gauge的python环境
├── run_demo.py                   # 快速demo测试模式
├── run_gauge.sh                  # Gauge运行全部测试
├── scripts/                      # 独立脚本文件夹
│   ├── generate_yaml_params.py
│   ├── initialize_param_db.py    # 参数数据库初始化
│   ├── ipc_latency_test.sh
│   ├── optimize_parameters.py    # 参数优化工具
│   ├── param_db.json             # 测试软件命令格式数据
│   ├── plot_latency.py
│   ├── run_demo.py.bak
│   ├── run_ipc_test.yaml
│   ├── run_pressure_test.py
│   ├── tool_params.yaml
│   └── wsl_cyclictest.sh
├── specs/                        # Gauge规格
│   ├── 1_2_ipc_performance.spec
│   ├── coverage_report.spec
│   ├── example.spec
│   ├── ipc_performance.spec
│   └── linux_rt_performance.spec
├── step_impl/                    # Gauge Step
│   ├── __init__.py
│   ├── connection_manager.py
│   ├── coverage_steps.py
│   ├── ipc_performance.py
│   ├── ipc_steps.py
│   ├── linux_rt_performance.py
│   ├── pressure_steps.py
│   ├── rtos_performance.py
│   └── step_impl.py
├── templates/                    # 快速Demo测试网页报告模板和工具参数模板
│   ├── tool_configs/
│   │   ├── pressure_suites.json
│   │   └── test_commands.json
│   ├── coverage_report.html
│   ├── demo_summary.html
│   ├── ipc_latency_charts.html
│   ├── ipc_performance.html
│   ├── optimization_report.html
│   └── test_report.html
├── tests/                        # 此项目内部Python单元测试
│   ├── test_bayesian_optimizer.py
│   ├── test_command_executor.py
│   ├── test_configs/
│   │   └── script_spec_map.json
│   ├── test_connection_manager.py
│   ├── test_generate_yaml_params.py
│   ├── test_ipc_steps.py
│   ├── test_param_database.py
│   ├── test_path_conversion.py
│   ├── test_pressure_manager.py
│   └── test_run_demo.py
└── utils/
    ├── __init__.py
    ├── data_parser.py            # 数据解析器
    └── report_generator.py       # 报告生成器
```

**测试策略：内核空间——>驱动层——>用户空间——>应用层（test python要求运行在应用层，包括通信抖动测试）**


## 项目架构图

```mermaid
graph TD
    A[测试入口1: run_gauge.sh] --> B[Gauge specs规范]
    B --> C[Step_impl实现]
    C --> D[核心模块]
    D --> E[连接管理]
    D --> F[命令执行]
    D --> G[工具参数管理]
    D --> H[压力参数测试]
    D --> I[参数优化器]
    D --> J[报告生成]
    J --> K[HTML /MD /PDF]
    J --> L[图表生成]
    J <--> M[数据管理]
    L <--> M
    N[测试入口2: run_demo.py] --> D
    N ---> O[remote shell]
    O ---> M
    P[测试入口3: scripts/test_*_embedded_root.sh] --> O
```

## 嵌入式Linux实时性能测试脚本

### 测试入口3: scripts/test_*_embedded_root.sh

专门为嵌入式环境优化的实时性能测试脚本，无需sudo权限，直接在root用户下运行。

#### 主要测试脚本

**Linux RT性能测试 (嵌入式根用户):**
```bash
# 使用Docker嵌入式环境运行
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.5_linux_rt_perf_embedded_root.sh

# 修复文件所有权
sudo chown -R $USER:$USER linux_rt_perf_embedded_root_*/
```

**IPC性能测试 (嵌入式根用户):**
```bash
# 使用Docker嵌入式环境运行
docker run --rm -it --privileged --user root -v $(pwd):/workspace -w /workspace robot-os-test-dev-embedded:latest sh scripts/test_1.2_ipc_perf_embedded_root.sh

# 修复文件所有权
sudo chown -R $USER:$USER ipc_perf_embedded_root_*/
```

#### 关键特性

- **无需sudo**: 直接在root用户下运行，适合嵌入式环境
- **版本兼容**: 自动检测rt-tests版本 (1.0 vs 1.5+)，使用兼容的命令参数
- **目标时间值**: 精确测量关键实时性能指标
- **工具检测**: Shell处理缺失工具，继续可用测试
- **超时保护**: 内置shell超时机制，防止测试卡死

#### 工具兼容性

- **rt-tests 1.0**: 使用 `pi_stress --groups=10 --inversions=100 --duration=10` 和 `pmqtest -t 5 -p 99`
- **rt-tests 1.5+**: 使用 `pi_stress -t 10 -i 100 -l 1000` 和 `pmqtest -t 5 -p 99 -D 5`
- **自动检测**: 脚本自动检测版本并使用兼容命令

#### 测试流程

```mermaid
graph TD
    A[开始测试] --> B[工具可用性检查]
    B --> C[中断延迟测试]
    C --> D[调度延迟测试]
    D --> E[优先级反转测试]
    E --> F[IPC消息延迟测试]
    F --> H[系统信息收集]
    H --> I[结果打包]
    I --> J[Log报告]
```

#### 优势

- **嵌入式友好**: 最小化工具依赖，仅需rt-tests和stress/stress-ng
- **版本感知**: 自动适应不同rt-tests版本(V 1.00,1.50)
- **结果清晰**: 直接报告关键性能
- **快速执行**: ~5分钟
- **容器化**: Docker嵌入式环境中Develop Shell

## 工具参数数据库

### 开源测试软件

#### 测试与加压动作

实时性测试
* RT-Tests Suit (Cyclictest...)
* taskset
* lsoate隔离？

加压加噪
* stress
* 网络加压tomoc?
* stress-ng


#### 观察

内核微观
* perf
* ftrace 

系统介观
* vmstat
* top
* dmsg log
* strace

网络工具
* iperf3

### 动作-观察-反馈

强化学习
OODA

## 数据采集与处理

### 数据采集远程脚本

* run_demo.py --remote-shell --wsl --full-suite

```mermaid
graph TD
    A[User runs run_demo.py --full-suite] --> B[Transfer scripts to WSL]
    B --> C[Execute run_suite.sh in WSL]
    C --> D[Collect log directories]
    D --> E[Process test results]
    E --> F[Generate HTML report]
    F --> G[Open report in browser]

```

### 嵌入式Linux实时性能测试脚本

### 数据分析与可视化

### 数据安全与隐私管理

### 测试驱动优化的价值示例

## 命令行工具参数空间动作生成

### 技术成熟度高的参数自动优化方法

#### 贝叶斯优化

#### 深度强化学习

### 前沿技术的端到端优化方法

#### LLM大语言Agents模型驱动

#### Multi-Agents的自动观测与反馈

#### MLLM多模态GUI Agents大模型驱动

## 并行与扩展

#### 分布式执行

#### 容器化扩展

## VS Code Remote Containers 模式 (推荐用于开发)

使用VS Code Remote Containers插件进行无缝开发和测试，提供优化的容器环境。

### 快速开始

```bash
# 安装VS Code Remote Containers扩展
# 在VS Code中打开项目并使用"Reopen in Container"
# 直接在容器中测试RT性能:
sudo cyclictest --duration=5 --priority=80 --interval=1000 --histogram=100
```

### 优化特性

- **一键容器环境**: 优化的Docker镜像，最小化包依赖
- **完整工具链**: 预装所有RT测试工具 (cyclictest, stress-ng, perf)
- **VS Code集成**: 完整的IDE支持，调试和代码导航
- **实时测试**: 直接在容器中执行命令并捕获stdout
- **环境一致性**: 跨系统一致的开发环境

### 技术细节

**优化的Docker镜像特点:**
- 最小化Python包依赖，仅包含核心测试所需
- 使用uv进行快速Python包管理
- 预装RT测试工具套件
- 支持实时调度和性能分析
- 包含Gauge测试框架

**核心包列表:**
```txt
paramiko, scp, pyserial, getgauge, python-dotenv, 
pyyaml, Jinja2, matplotlib
```

## Docker Container 模式

使用Docker Compose运行隔离的Linux RT性能测试环境，提供可重复、一致的测试执行。

### 快速开始

```bash
# 进入docker目录
cd docker

# 运行主Linux RT性能测试
./run-tests.sh run rt-perf

# 运行Gauge规范测试
./run-tests.sh run gauge

# 启动开发环境
./run-tests.sh run dev
```

### 服务架构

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

### 可用服务

| 服务 | 用途 | 关键工具 | 依赖 |
|------|------|----------|------|
| **linux-rt-perf** | 主要RT性能测试 | cyclictest, stress-ng, perf, pip_stress | 内核模块, debugfs |
| **linux-rt-performance** | 替代测试脚本 | 扩展监控工具 | 内核模块 |
| **gauge-runner** | 规范测试 | Gauge框架, Python | linux-rt-perf |
| **demo-runner** | 报告生成 | matplotlib, Jinja2 | 现有结果 |
| **dev-environment** | 开发环境 | Jupyter, 编辑器, 调试工具 | 所有项目代码 |

### 集成优势

- **环境隔离**: 每个测试在独立的容器中运行
- **工具一致性**: 预装所有RT测试工具
- **结果可重复**: 相同的环境配置确保结果一致性
- **开发友好**: 实时开发环境支持代码修改和调试
- **安全执行**: 最小权限模型和网络隔离

### 与现有工作流集成

```mermaid
graph TD
    A[测试入口1: run_gauge.sh] --> B[Gauge specs规范]
    A --> C[VS Code Remote Containers]
    B --> D[Step_impl实现]
    C --> E[Optimized Container Testing]
    D --> F[核心模块]
    E --> F
    F --> G[连接管理]
    F --> H[命令执行]
    F --> I[工具参数管理]
    F --> J[压力参数测试]
    F --> K[参数优化器]
    F --> L[报告生成]
    L --> M[HTML /MD /PDF]
    L --> N[图表生成]
    L <--> O[数据管理]
    N <--> O
    P[测试入口2: run_demo.py] --> F
    P ---> Q[remote shell]
    Q ---> O
    R[测试入口3: Docker Compose] --> S[Containerized Testing]
    S --> F
```

### 文件结构更新

```txt
robot-os-test/
├── .devcontainer/               # VS Code Remote Containers配置
│   └── devcontainer.json        # 容器开发环境配置
├── docker/                      # Docker容器化配置
│   ├── docker-compose.yml       # 多服务配置
│   ├── Dockerfile.dev-optimized # 优化的开发镜像
│   ├── requirements-minimal.txt # 最小化Python依赖
│   ├── Dockerfile.rt-perf       # RT性能测试镜像
│   ├── Dockerfile.gauge         # Gauge测试运行器
│   ├── Dockerfile.demo          # 演示报告生成器
│   ├── Dockerfile.dev           # 开发环境
│   ├── README.md                # 使用文档
│   ├── VSCODE_REMOTE_CONTAINERS.md # VS Code容器指南
│   └── run-tests.sh            # 辅助脚本
├── doc/develop/                 # 技术文档
│   ├── docker-compose-setup.md  # 详细技术文档
│   └── docker-setup-summary.md  # 快速参考
├── ... [原有文件结构保持不变]
```

### 使用场景

1. **快速开发测试**: VS Code Remote Containers (推荐)
2. **快速测试执行**: `./run-tests.sh run rt-perf`
3. **开发调试**: `docker-compose up dev-environment` (访问 localhost:8080)
4. **规范测试**: `./run-tests.sh run gauge`
5. **结果分析**: `./run-tests.sh run demo`
6. **持续集成**: 可集成到CI/CD流水线中

### 技术特性

- **安全架构**: 最小权限模型，非root用户执行
- **性能优化**: 完整的RT工具链，FlameGraph支持
- **网络隔离**: 内部网络，选择性端口暴露
- **卷策略**: 脚本只读挂载，结果可写挂载
- **健康监控**: 所有服务包含健康检查


## Development Documentation

### Progressive Pressure Testing Implementation

**Latest Development:** The project now includes a comprehensive progressive pressure testing pipeline with 5-stage escalation from zero to extreme pressure.

**Key Features:**
- ✅ Fixed critical priority 99 usage errors (now 98)
- ✅ Added proper IPC testing tools (pmqtest, hackbench)
- ✅ Implemented system load simulation
- ✅ JSON/JSONL.gz outputs for Perfetto analysis
- ✅ 5-stage progressive testing strategy

**Documentation:** See [Development Documentation](./doc/develop/DEVELOP-README.md) for detailed implementation details, issues fixed, and Docker testing instructions.

## 项目模块视角

### module
1
```mermaid
graph TD
    A[Shared Modules] --> B[Connection Manager]
    A --> C[Command Executor]
    A --> D[Data Parser]
    
    B --> E[run_demo.py]
    B --> F[run_gauge.sh]
    C --> E
    C --> F
    D --> E
    D --> F
    
    E --> G[Remote Execution<br>1. Transfer .sh files<br>2. Batch execute<br>3. Collect .tar.gz]
    F --> H[Gauge Framework<br>1. Dynamic commands<br>2. Real-time monitoring<br>3. Integrated reporting]
    
    G --> I[Local Analysis]
    H --> I
    I --> J[Unified Report Generator]
```
2
```mermaid
graph TD
    A[Gauge Step] --> B(Report Generator)
    B --> C{Report Type}
    C --> D[Coverage]
    C --> E[IPC Performance]
    C --> F[Custom]
    D --> G[Use coverage.html template]
    E --> H[Use ipc_performance.html template]
    F --> I[Select custom template]
    G --> J[Generate HTML]
    H --> J
    I --> J
```
3
```mermaid
graph TD
    A[Gauge Steps] --> B[Utils ReportGenerator]
    C[run_demo.py] --> B
    D[HTML Templates] ---> B
    E[Data Capture] --> G
    
    subgraph Utils Module
    G[Data Parser] -. enhanced .-> B
    end
     
    subgraph Gauge Integration
    A --> F[report_steps.py]
    end
```
4
```mermaid
sequenceDiagram
    run_demo.py->>Utils: generate_demo_report()
    Gauge Step->>Utils: generate_unified_report()
    Utils->>Templates: Get template
    Utils->>File System: Save report
    Utils-->>run_demo.py: Report path
    Utils-->>Gauge Step: Report path
```
