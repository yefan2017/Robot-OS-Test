# 项目设计与功能概览

## Quick Start: Gauge Test 模式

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
```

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

系统介观
* vmstat
* top
* dmsg log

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