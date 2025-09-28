import unittest
from unittest.mock import MagicMock, patch
import os
import json
from run_demo import DemoRunner

class TestDemoRunner(unittest.TestCase):
    def setUp(self):
        # Create mock objects
        self.mock_conn_mgr = MagicMock()
        self.mock_pressure_mgr = MagicMock()
        self.mock_param_cmd = MagicMock()

        # Patch dependencies
        self.patchers = [
            patch('run_demo.ConnectionManager', return_value=self.mock_conn_mgr),
            patch('run_demo.PressureManager', return_value=self.mock_pressure_mgr),
            patch('run_demo.EnhancedParametrizedCommand', return_value=self.mock_param_cmd)
        ]
        for patcher in self.patchers:
            patcher.start()

        # Setup mock returns
        self.mock_conn_mgr.connect.return_value = (True, "")
        self.mock_conn_mgr.connection_type = "wsl"
        self.mock_param_cmd.load_command_definitions.return_value = True

    def tearDown(self):
        # Clean up test files
        if os.path.exists("reports/demo"):
            for f in os.listdir("reports/demo"):
                os.remove(f"reports/demo/{f}")
            os.rmdir("reports/demo")
        # Stop all patchers
        for patcher in self.patchers:
            patcher.stop()

    def test_init_success(self):
        """Test successful initialization"""
        demo = DemoRunner()
        self.assertIsNotNone(demo.wsl_conn)
        self.assertIsNotNone(demo.pressure_mgr)

    def test_init_failure(self):
        """Test initialization with failed connection"""
        self.mock_conn_mgr.connect.return_value = (False, "Connection failed")
        demo = DemoRunner()
        self.assertIsNone(demo.wsl_conn)

    def test_run_demo_success(self):
        """Test successful demo run"""
        demo = DemoRunner()
        
        # Setup mock returns
        self.mock_pressure_mgr.test_results = {
            "wsl_pressure_results": [[{
                "command": "test_cmd",
                "result": {"status": "success"}
            }]],
            "test_mode": "simulated"
        }
        
        demo.run_demo()
        
        # Verify reports were generated
        self.assertTrue(os.path.exists("reports/demo"))
        self.assertTrue(len(os.listdir("reports/demo")) > 0)

    def test_run_demo_failure(self):
        """Test demo run with failed pressure test"""
        demo = DemoRunner()
        
        # Setup mock returns
        self.mock_pressure_mgr.test_results = {
            "wsl_pressure_results": [],
            "test_mode": "simulated"
        }
        
        demo.run_demo()
        
        # Verify reports were still generated
        self.assertTrue(os.path.exists("reports/demo"))

    def test_generate_reports(self):
        """Test report generation"""
        demo = DemoRunner()
        demo.pressure_mgr.test_results = {
            "wsl_pressure_results": [[{
                "command": "test_cmd",
                "result": {
                    "status": "success",
                    "execution_time": 60.0,
                    "output": "test output",
                    "parsed": {
                        "min_latency": 10,
                        "max_latency": 100,
                        "avg_latency": 50,
                        "bogo_ops": 5000
                    }
                }
            }]],
            "test_mode": "simulated"
        }
        
        demo.generate_demo_report("wsl_pressure")
        
        # Verify reports were generated
        report_files = os.listdir("reports/demo")
        self.assertIn("wsl_pressure_test_report.html", report_files)
        self.assertIn("command_coverage_report.html", report_files)
        self.assertIn("optimization_report.html", report_files)
        self.assertIn("demo_summary.html", report_files)

if __name__ == '__main__':
    unittest.main()
