import unittest
from unittest.mock import MagicMock, patch
import os
import json
from step_impl.ipc_steps import (
    run_priority_processes, 
    run_ipc_performance,
    verify_p99_latency,
    generate_ipc_report
)

class TestIPCSteps(unittest.TestCase):
    def setUp(self):
        # Mock ConnectionManager
        self.mock_conn = MagicMock()
        self.mock_conn.execute_command.return_value = {
            "status": 0,
            "stdout": "99th percentile latency: 12.5 us\n",
            "stderr": ""
        }
        self.mock_conn.get_connection.return_value = {
            "host": "localhost",
            "type": "wsl"
        }
        
        # Patch dependencies
        self.patchers = [
            patch('step_impl.ipc_steps.conn_mgr', self.mock_conn),
            patch('step_impl.ipc_steps.Messages'),
            patch('step_impl.ipc_steps.os.getenv', return_value="15")
        ]
        for patcher in self.patchers:
            patcher.start()

    def tearDown(self):
        for patcher in self.patchers:
            patcher.stop()

    def test_run_priority_processes(self):
        """Test process creation step"""
        run_priority_processes()
        self.mock_conn.execute_command.assert_called_once()

    def test_run_ipc_performance(self):
        """Test IPC performance test execution"""
        run_ipc_performance()
        self.mock_conn.execute_command.assert_called_once()

    def test_verify_p99_latency_success(self):
        """Test successful latency verification"""
        verify_p99_latency()
        self.mock_conn.execute_command.assert_called_with("cat /tmp/ipc_results.log")

    def test_verify_p99_latency_failure(self):
        """Test failed latency verification"""
        self.mock_conn.execute_command.return_value = {
            "status": 0,
            "stdout": "No latency data",
            "stderr": ""
        }
        with self.assertRaises(AssertionError):
            verify_p99_latency()

    @patch('builtins.open')
    @patch('json.dump')
    def test_generate_ipc_report(self, mock_json_dump, mock_open):
        """Test report generation"""
        # Setup mock return
        test_output = "test results"
        self.mock_conn.execute_command.return_value = {
            "status": 0,
            "stdout": test_output,
            "stderr": ""
        }
        
        # Mock connection info
        conn_info = {
            "host": "localhost",
            "type": "wsl"
        }
        self.mock_conn.get_connection.return_value = conn_info
        
        generate_ipc_report()
        
        # Verify json.dump was called with expected structure
        args, kwargs = mock_json_dump.call_args
        report = args[0]
        self.assertEqual(report["test"], "IPC Performance")
        self.assertEqual(report["results"], test_output)
        self.assertEqual(report["environment"], conn_info)

if __name__ == '__main__':
    unittest.main()
