import unittest
from unittest.mock import MagicMock, patch
import yaml
import os
from scripts.generate_yaml_params import generate_yaml_params, COMMANDS

class TestGenerateYamlParams(unittest.TestCase):
    def setUp(self):
        # Create mock objects
        self.mock_extractor = MagicMock()
        self.mock_formatter = MagicMock()
        self.mock_conn = MagicMock()

        # Sample test data
        self.sample_help_text = "Sample help text"
        self.sample_params = {"param1": {"type": "int", "help": "test param"}}
        self.formatted_params = {"param1": {"type": "integer", "description": "test param"}}

        # Patch dependencies
        self.patchers = [
            patch('scripts.generate_yaml_params.ParamExtractor', return_value=self.mock_extractor),
            patch('scripts.generate_yaml_params.ParamFormatter', return_value=self.mock_formatter),
            patch('scripts.generate_yaml_params.ConnectionManager', return_value=self.mock_conn)
        ]
        for patcher in self.patchers:
            patcher.start()

        # Setup mock returns
        self.mock_conn.send_command.return_value = (True, self.sample_help_text)
        self.mock_extractor.parse_help_text.return_value = self.sample_params
        self.mock_formatter.format_params.return_value = self.formatted_params

    def tearDown(self):
        # Clean up test file
        if os.path.exists("tool_params.yaml"):
            os.remove("tool_params.yaml")
        # Stop all patchers
        for patcher in self.patchers:
            patcher.stop()

    def test_generate_yaml_success(self):
        """Test successful YAML generation"""
        generate_yaml_params()
        
        # Verify YAML file was created
        self.assertTrue(os.path.exists("tool_params.yaml"))
        
        # Verify file content
        with open("tool_params.yaml") as f:
            data = yaml.safe_load(f)
            for cmd in COMMANDS:
                self.assertIn(cmd, data)
                self.assertEqual(data[cmd]["metadata"]["version"], "1.0")

    def test_command_failure(self):
        """Test handling of failed command execution"""
        self.mock_conn.send_command.return_value = (False, "Command failed")
        generate_yaml_params()
        
        # Verify YAML file still created (with other commands)
        self.assertTrue(os.path.exists("tool_params.yaml"))

    def test_no_params_extracted(self):
        """Test handling when no parameters are extracted"""
        self.mock_extractor.parse_help_text.return_value = None
        generate_yaml_params()
        
        # Verify YAML file still created (with other commands)
        self.assertTrue(os.path.exists("tool_params.yaml"))

if __name__ == '__main__':
    unittest.main()
