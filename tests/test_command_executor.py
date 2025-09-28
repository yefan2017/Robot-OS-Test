import unittest
from unittest.mock import MagicMock, patch
from command.command_executor import CommandExecutor
import time

class TestCommandExecutor(unittest.TestCase):
    def setUp(self):
        self.mock_conn = MagicMock()
        self.executor = CommandExecutor(self.mock_conn)
        
    def test_single_command_execution(self):
        """Test successful single command execution"""
        self.mock_conn.execute_command.return_value = (True, "test output")
        
        success, result = self.executor.execute("ls")
        
        self.assertTrue(success)
        self.assertEqual(result["command"], "ls")
        self.assertEqual(result["output"], "test output")
        self.assertTrue(result["execution_time"] >= 0)
        self.assertEqual(len(self.executor.get_history()), 1)
        
    def test_failed_command_execution(self):
        """Test failed command execution"""
        self.mock_conn.execute_command.return_value = (False, "error")
        
        success, result = self.executor.execute("invalid")
        
        self.assertFalse(success)
        self.assertEqual(result["output"], "error")
        self.assertEqual(len(self.executor.get_history()), 1)
        
    def test_command_sequence(self):
        """Test executing sequence of commands"""
        self.mock_conn.execute_command.side_effect = [
            (True, "output1"),
            (True, "output2"),
            (False, "error")
        ]
        
        results = self.executor.execute_sequence(["cmd1", "cmd2", "cmd3"])
        
        self.assertEqual(len(results), 3)
        self.assertTrue(results[0]["success"])
        self.assertTrue(results[1]["success"])
        self.assertFalse(results[2]["success"])
        self.assertEqual(len(self.executor.get_history()), 3)
        
    def test_command_history(self):
        """Test command history tracking"""
        self.mock_conn.execute_command.return_value = (True, "output")
        
        self.executor.execute("cmd1")
        self.executor.execute("cmd2")
        
        history = self.executor.get_history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["command"], "cmd1")
        self.assertEqual(history[1]["command"], "cmd2")
        
    @patch('time.sleep')
    def test_command_sequence_delay(self, mock_sleep):
        """Test delay between sequence commands"""
        self.mock_conn.execute_command.return_value = (True, "output")
        
        # Current implementation sleeps after every command
        self.executor.execute_sequence(["cmd1", "cmd2"], delay=2.5)
        self.assertEqual(mock_sleep.call_count, 2)
        mock_sleep.assert_called_with(2.5)
        
        mock_sleep.reset_mock()
        self.executor.execute_sequence(["cmd1", "cmd2", "cmd3"], delay=1.0)
        self.assertEqual(mock_sleep.call_count, 3)
        mock_sleep.assert_called_with(1.0)

if __name__ == '__main__':
    unittest.main()
