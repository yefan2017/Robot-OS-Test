import unittest
from unittest.mock import MagicMock, patch
import json
import os
from pressure_test.pressure_manager import PressureManager

class TestPressureManager(unittest.TestCase):
    def setUp(self):
        # Create complete mock environment
        self.mock_conn_mgr = MagicMock()
        self.mock_conn_mgr.connect.return_value = (True, "")
        self.mock_conn_mgr.execute_command.return_value = (True, {"output": "test"})
        
        # Mock command manager
        self.mock_cmd_manager = MagicMock()
        self.mock_cmd_manager.get_history.return_value = [
            {"command_id": "test_cmd", "params": {"param1": 1}, "result": {"performance": 0.8}}
        ]
        self.mock_cmd_manager.get_param_space.return_value = {
            "test_cmd": {"param1": [1, 10]}
        }
        self.mock_cmd_manager.load_command_definitions.return_value = True
        self.mock_cmd_manager.generate_command.return_value = "test_command"
        
        # Mock other dependencies
        self.mock_cmd_executor = MagicMock()
        self.mock_cmd_executor.execute.return_value = (True, {"output": "test"})
        self.mock_data_parser = MagicMock()
        self.mock_data_parser.parse_output.return_value = {"result": "parsed"}
        self.mock_optimizer = MagicMock()
        self.mock_optimizer.optimize.return_value = {"param1": 2}
        
        # Initialize manager with all mocks
        self.manager = PressureManager(self.mock_conn_mgr)
        self.manager.cmd_manager = self.mock_cmd_manager
        self.manager.cmd_executor = self.mock_cmd_executor
        self.manager.data_parser = self.mock_data_parser
        self.manager.optimizer = self.mock_optimizer
        
        # Setup test config
        self.test_config = {
            "commands": [
                {
                    "id": "test_cmd",
                    "params": {"param1": 1},
                    "timeout": 10
                }
            ]
        }
        
        # Create temp test file
        self.test_file = "test_suite.json"
        with open(self.test_file, 'w') as f:
            json.dump(self.test_config, f)

    def tearDown(self):
        # Clean up test file
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_load_test_suite_success(self):
        """Test loading a test suite successfully"""
        result = self.manager.load_test_suite("test_suite", self.test_file)
        self.assertTrue(result)
        self.assertIn("test_suite", self.manager.test_suites)

    def test_load_test_suite_file_not_found(self):
        """Test loading non-existent test suite"""
        result = self.manager.load_test_suite("missing", "nonexistent.json")
        self.assertFalse(result)

    def test_run_test_suite_success(self):
        """Test running a test suite successfully"""
        # Setup mock returns
        self.mock_cmd_executor.execute.return_value = (True, {"output": "test"})
        self.mock_data_parser.parse_output.return_value = {"result": "parsed"}
        
        # Load and run suite
        self.manager.load_test_suite("test_suite", self.test_file)
        result = self.manager.run_test_suite("test_suite")
        self.assertTrue(result)

    def test_optimize_parameters(self):
        """Test parameter optimization"""
        # Setup mock returns
        self.mock_optimizer.optimize.return_value = {"param1": 2}
        self.mock_cmd_manager.get_history.return_value = [
            {"command_id": "test_cmd", "params": {"param1": 1}, "result": {"performance": 0.8}}
        ]
        self.mock_cmd_manager.get_param_space.return_value = {
            "test_cmd": {"param1": [1, 10]}
        }
        
        # Load and run with optimization
        self.manager.load_test_suite("test_suite", self.test_file)
        result = self.manager.run_test_suite("test_suite", optimize=True)
        self.assertTrue(result)
        # Verify params were updated
        self.assertEqual(
            self.manager.test_suites["test_suite"]["commands"][0]["params"],
            {"param1": 2}
        )

if __name__ == '__main__':
    unittest.main()
