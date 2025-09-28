import unittest
from unittest.mock import patch, MagicMock
import numpy as np
from optimization.bayesian_optimizer import BayesianOptimizer

class TestBayesianOptimizer(unittest.TestCase):
    def setUp(self):
        self.optimizer = BayesianOptimizer()
        self.mock_history = [
            {
                "command_id": "test_cmd",
                "params": {"param1": 1, "param2": 0.5},
                "result": {"performance": 0.8}
            },
            {
                "command_id": "test_cmd",
                "params": {"param1": 2, "param2": 1.5},
                "result": {"performance": 0.5}
            }
        ]
        self.param_space = {
            "param1": [1, 10],  # Integer
            "param2": [0.1, 2.0]  # Float
        }

    @patch('optimization.bayesian_optimizer.gp_minimize')
    def test_optimize_minimize(self, mock_gp):
        """Test optimization with minimize objective"""
        # Setup mock return
        mock_result = MagicMock()
        mock_result.x = [3, 1.2]  # Best params
        mock_result.fun = 0.3  # Best value
        mock_gp.return_value = mock_result

        # Run optimization
        best_params = self.optimizer.optimize(
            "test_cmd",
            {"test_cmd": self.param_space},
            self.mock_history,
            "minimize"
        )

        # Verify results
        self.assertEqual(best_params["param1"], 3)
        self.assertEqual(best_params["param2"], 1.2)
        self.assertEqual(self.optimizer.optimization_history["test_cmd"]["best_value"], 0.3)

    def test_create_dimensions(self):
        """Test parameter space dimension creation"""
        mixed_space = {
            "test_cmd": {
                "int_param": [1, 10],
                "float_param": [0.1, 1.0],
                "cat_param": ["a", "b", "c"]
            }
        }
        dimensions = self.optimizer._create_dimensions(mixed_space["test_cmd"])
        
        # Verify dimension types
        self.assertEqual(len(dimensions), 3)
        self.assertEqual(dimensions[0].name, "int_param")
        self.assertEqual(dimensions[1].name, "float_param")
        self.assertEqual(dimensions[2].name, "cat_param")

    def test_prepare_data(self):
        """Test history data preparation"""
        # Update mock history to match command_id
        for entry in self.mock_history:
            entry["command_id"] = "test_cmd"
            
        X, y = self.optimizer._prepare_data(
            self.mock_history,
            {"test_cmd": self.param_space},
            "minimize"
        )
        
        # Verify prepared data
        self.assertEqual(len(X), 2)
        self.assertEqual(len(y), 2)
        self.assertEqual(X[0], [1, 0.5])
        self.assertEqual(y[0], 0.8)  # Minimize keeps original

    def test_prepare_data_maximize(self):
        """Test history data preparation for maximize objective"""
        # Update mock history to match command_id
        for entry in self.mock_history:
            entry["command_id"] = "test_cmd"
            
        X, y = self.optimizer._prepare_data(
            self.mock_history,
            {"test_cmd": self.param_space},
            "maximize"
        )
        self.assertEqual(y[0], -0.8)  # Maximize inverts sign

    def test_decode_parameters(self):
        """Test parameter decoding"""
        decoded = self.optimizer._decode_parameters(
            [5, 1.5],
            {"test_cmd": self.param_space}
        )
        self.assertEqual(decoded["param1"], 5)
        self.assertEqual(decoded["param2"], 1.5)

    def test_simulate_performance(self):
        """Test performance simulation"""
        perf = self.optimizer._simulate_performance(
            [2, 1.0],
            self.param_space
        )
        self.assertIsInstance(perf, float)
        self.assertGreater(perf, 0)

if __name__ == '__main__':
    unittest.main()
