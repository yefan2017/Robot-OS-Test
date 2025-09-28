import unittest
from unittest.mock import patch, mock_open
import json
import os
from param_management.param_database import ParamDatabase
from param_management.exceptions import VersionError, ConfigError
from param_management.tool_metadata import ToolMetadata

class TestParamDatabase(unittest.TestCase):
    def setUp(self):
        self.test_db_path = "test_db.json"
        self.db = ParamDatabase(self.test_db_path)
        
    def tearDown(self):
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)

    def test_initialization(self):
        """Test database initialization"""
        self.assertEqual(self.db.data, {})
        self.assertEqual(self.db.db_path, self.test_db_path)

    def test_add_and_get_command(self):
        """Test adding and retrieving commands"""
        test_params = {"param1": {"type": "str"}}
        test_metadata = {
            "version": "1.0.0",
            "min_version": "1.0.0",
            "version_checks": [
                {
                    "version": "1.0.0",
                    "changes": []
                }
            ]
        }
        
        # Add command
        self.db.add_command("test_cmd", test_params, test_metadata)
        
        # Verify command exists
        self.assertIn("test_cmd", self.db.data)
        self.assertEqual(self.db.get_command("test_cmd"), test_params)
        
        # Verify metadata
        metadata = self.db.get_command_metadata("test_cmd")
        self.assertIsInstance(metadata, ToolMetadata)
        self.assertEqual(metadata.version, "1.0.0")

    def test_load_yaml_config(self):
        """Test loading commands from YAML config"""
        yaml_content = """
        commands:
          - name: yaml_cmd1
            params:
              param1: {type: str}
            metadata:
              version: 1.0.0
              min_version: 1.0.0
              version_checks:
                - version: 1.0.0
                  changes: []
          - name: yaml_cmd2  
            params:
              param2: {type: int}
        """
        
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            self.db.load_yaml_config("dummy_path.yaml")
            
        self.assertIn("yaml_cmd1", self.db.data)
        self.assertIn("yaml_cmd2", self.db.data)
        self.assertEqual(self.db.get_command("yaml_cmd1"), {"param1": {"type": "str"}})

    def test_save_and_load_db(self):
        """Test database persistence"""
        test_params = {"param1": {"type": "str"}}
        self.db.add_command("persist_cmd", test_params)
        
        # Create new instance to load saved data
        new_db = ParamDatabase(self.test_db_path)
        self.assertIn("persist_cmd", new_db.data)
        self.assertEqual(new_db.get_command("persist_cmd"), test_params)

    def test_version_validation(self):
        """Test version compatibility checking"""
        self.db.add_command("versioned_cmd", {}, {
            "version": "1.0.0",
            "min_version": "1.0.0",
            "version_checks": [
                {
                    "version": "1.0.0",
                    "changes": []
                }
            ]
        })
        
        # Valid versions (should be >= min_version)
        self.assertTrue(self.db.validate_version("versioned_cmd", "1.0.0"))
        self.assertTrue(self.db.validate_version("versioned_cmd", "1.1.0"))
        self.assertTrue(self.db.validate_version("versioned_cmd", "2.0.0"))
        
        # Invalid versions (below min_version)
        self.assertFalse(self.db.validate_version("versioned_cmd", "0.9.0"))

    def test_list_commands(self):
        """Test listing all commands"""
        self.db.add_command("cmd1", {})
        self.db.add_command("cmd2", {})
        
        commands = self.db.list_commands()
        self.assertEqual(len(commands), 2)
        self.assertIn("cmd1", commands)
        self.assertIn("cmd2", commands)

    def test_update_command(self):
        """Test updating command parameters"""
        self.db.add_command("update_cmd", {"param1": {"type": "str"}})
        self.db.update_command("update_cmd", {"params": {"param2": {"type": "int"}}})
        
        params = self.db.get_command("update_cmd")
        self.assertIn("param2", params)
        self.assertEqual(params["param2"]["type"], "int")

    def test_invalid_yaml_loading(self):
        """Test error handling for invalid YAML"""
        with patch("builtins.open", mock_open(read_data="invalid: yaml: content")):
            with self.assertRaises(ConfigError):
                self.db.load_yaml_config("invalid.yaml")

if __name__ == '__main__':
    unittest.main()
