# -*- coding: utf-8 -*-

import numpy as np
from skopt import gp_minimize
from skopt.space import Real, Integer, Categorical
from typing import Dict, List, Tuple, Any  # 添加了Tuple导入

class CommandOptimizer:
    def __init__(self):
        self.optimization_history = {}
    
    def optimize(self, command_id: str, param_space: Dict, history: List[Dict], objective: str = "minimize") -> Dict[str, Any]:
        """使用贝叶斯优化选择最佳参数"""
        # 准备优化空间
        dimensions = self._create_dimensions(param_space)
        
        # 准备历史数据
        X, y = self._prepare_data(history, param_space, objective)
        
        # 定义目标函数
        def objective_function(params):
            return self._simulate_performance(params, param_space)
        
        # 使用贝叶斯优化
        res = gp_minimize(
            objective_function,
            dimensions,
            n_calls=20,
            n_random_starts=5,
            x0=X,
            y0=y
        )
        
        # 提取最佳参数
        best_params = self._decode_parameters(res.x, param_space)
        
        # 保存优化结果
        self.optimization_history[command_id] = {
            "best_params": best_params,
            "best_value": res.fun,
            "optimization_data": res
        }
        
        return best_params
    
    def _create_dimensions(self, param_space: Dict) -> List:
        """创建优化空间维度"""
        dimensions = []
        for param, space in param_space.items():
            if isinstance(space[0], int):
                dimensions.append(Integer(space[0], space[-1], name=param))
            elif isinstance(space[0], float):
                dimensions.append(Real(space[0], space[-1], name=param))
            else:
                dimensions.append(Categorical(space, name=param))
        return dimensions
    
    def _prepare_data(self, history: List[Dict], param_space: Dict, objective: str) -> Tuple:
        """准备历史数据用于优化"""
        X = []
        y = []
        
        for entry in history:
            if entry["command_id"] in param_space:
                params = []
                for param in param_space.keys():
                    if param in entry["params"]:
                        params.append(entry["params"][param])
                    else:
                        # 使用默认值
                        params.append(param_space[param][0])
                X.append(params)
                
                # 提取性能指标（假设存储在结果中）
                result = entry.get("result", {})
                performance = result.get("performance", 1.0)
                y.append(performance if objective == "minimize" else -performance)
        
        return X, y
    
    def _simulate_performance(self, params: List, param_space: Dict) -> float:
        """模拟性能（在实际应用中应替换为真实执行）"""
        # 这里使用简单模型：参数值之和的倒数
        # 在实际应用中，这里应该执行命令并测量性能
        param_values = [p for p in params if isinstance(p, (int, float))]
        return 1.0 / (sum(param_values) + 1e-6)
    
    def _decode_parameters(self, optimized_params: List, param_space: Dict) -> Dict:
        """解码优化后的参数"""
        decoded = {}
        for i, param in enumerate(param_space.keys()):
            decoded[param] = optimized_params[i]
        return decoded
