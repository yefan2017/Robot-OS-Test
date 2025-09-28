#!/bin/bash

# 到项目目录，从示例复制环境文件
cp .env.example .env
# 配置.env 使用WSL2连接
# 配置.env 使用SSH连接
# 配置.env 使用UART连接

# mamba激活Gauge环境, 环境名称例如gauge_env。mamba命令兼容conda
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
echo "所有测试完成！报告位置: reports/"

# open reports/  # 在macOS上打开报告目录
# explorer reports/  # 在Windows上打开报告目录
