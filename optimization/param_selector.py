import numpy as np
from typing import Dict, List, Any

class ParamSelector:
    def __init__(self):
        self.selection_history = {}
    
    def select_parameters(self, param_space: Dict[str, List], strategy: str = "random", history: List[Dict] = None) -> Dict[str, Any]:
        """
        根据策略选择参数
        :param param_space: 参数空间 {参数名: [可选值列表]}
        :param strategy: 选择策略 (random, grid, bayesian, adaptive)
        :param history: 历史执行结果
        :return: 选择的参数
        """
        if strategy == "random":
            return self.random_select(param_space)
        elif strategy == "grid":
            return self.grid_select(param_space)
        elif strategy == "bayesian" and history:
            return self.bayesian_select(param_space, history)
        elif strategy == "adaptive" and history:
            return self.adaptive_select(param_space, history)
        else:
            # 默认随机选择
            return self.random_select(param_space)
    
    def random_select(self, param_space: Dict[str, List]) -> Dict[str, Any]:
        """随机选择参数"""
        params = {}
        for key, values in param_space.items():
            params[key] = np.random.choice(values)
        return params
    
    def grid_select(self, param_space: Dict[str, List]) -> List[Dict[str, Any]]:
        """网格搜索选择参数组合"""
        from itertools import product
        keys = list(param_space.keys())
        values = [param_space[key] for key in keys]
        combinations = []
        for combination in product(*values):
            param_dict = {keys[i]: combination[i] for i in range(len(keys))}
            combinations.append(param_dict)
        return combinations
    
    def bayesian_select(self, param_space: Dict[str, List], history: List[Dict]) -> Dict[str, Any]:
        """基于贝叶斯优化选择参数"""
        # 这里简化实现，实际应调用BayesianOptimizer
        # 提取历史性能数据
        performances = [result.get("performance", 0) for result in history]
        if performances:
            # 选择性能最好的参数
            best_idx = np.argmin(performances)  # 假设最小化性能指标
            return history[best_idx].get("params", {})
        return self.random_select(param_space)
    
    def adaptive_select(self, param_space: Dict[str, List], history: List[Dict]) -> Dict[str, Any]:
        """自适应参数选择"""
        # 分析历史数据，识别最佳参数组合
        if not history:
            return self.random_select(param_space)
        
        # 计算每个参数的性能分布
        param_performance = {}
        for param in param_space.keys():
            values = []
            perfs = []
            for result in history:
                if param in result.get("params", {}):
                    values.append(result["params"][param])
                    perfs.append(result.get("performance", 0))
            
            if values and perfs:
                param_performance[param] = {
                    "values": values,
                    "perfs": perfs
                }
        
        # 选择每个参数的最佳值
        selected_params = {}
        for param, data in param_performance.items():
            # 找到性能最好的值
            best_idx = np.argmin(data["perfs"])
            selected_params[param] = data["values"][best_idx]
        
        return selected_params