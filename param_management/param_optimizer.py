# -*- coding: utf-8 -*-

import numpy as np
from skopt import gp_minimize
from skopt.space import Real, Integer, Categorical
from typing import Dict, List, Any

class ParamOptimizer:
    def __init__(self):
        self.optimization_history = {}
    
    def optimize_parameters(self, param_space: Dict, objective_func: callable, n_calls: int = 20) -> Dict:
        """优化参数配置"""
        # 创建优化空间
        dimensions = self._create_dimensions(param_space)
        
        # 执行贝叶斯优化
        result = gp_minimize(
            objective_func,
            dimensions,
            n_calls=n_calls,
            random_state=42
        )
        
        # 提取最佳参数
        best_params = self._decode_result(result.x, param_space)
        
        # 保存优化结果
        self.optimization_history[len(self.optimization_history)] = {
            "param_space": param_space,
            "best_params": best_params,
            "best_value": result.fun,
            "optimization_data": result
        }
        
        return best_params
    
    def _create_dimensions(self, param_space: Dict) -> List:
        """创建优化空间维度"""
        dimensions = []
        for param, config in param_space.items():
            param_type = config.get("type", "string")
            values = config.get("values", [])
            
            if param_type == "integer" and values:
                dimensions.append(Integer(min(values), max(values), name=param))
            elif param_type == "number" and values:
                dimensions.append(Real(min(values), max(values), name=param))
            elif param_type == "enum" and values:
                dimensions.append(Categorical(values, name=param))
            else:
                # 默认使用第一个值作为类别
                dimensions.append(Categorical([values[0]], name=param))
        
        return dimensions
    
    def _decode_result(self, optimized_params: List, param_space: Dict) -> Dict:
        """解码优化后的参数"""
        decoded = {}
        for i, param in enumerate(param_space.keys()):
            decoded[param] = optimized_params[i]
        return decoded