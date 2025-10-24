import unittest
import tempfile
import os
from pathlib import Path
from connection.file_transfer import FileTransfer
from connection.connection_manager import ConnectionManager

class TestPathConversion(unittest.TestCase):
    def setUp(self):
        self.conn_mgr = ConnectionManager()
        self.ft = FileTransfer(self.conn_mgr)
        
    def test_absolute_path_conversion(self):
        """Test conversion of absolute Windows paths"""
        test_cases = [
            ("C:\\Users\\test\\file.txt", "/mnt/c/Users/test/file.txt"),
            ("D:\\project\\src\\main.py", "/mnt/d/project/src/main.py"),
            ("E:\\data\\2023\\report.csv", "/mnt/e/data/2023/report.csv")
        ]
        
        for win_path, expected_wsl in test_cases:
            with self.subTest(win_path=win_path):
                result = self.ft._convert_to_wsl_path(win_path)
                self.assertEqual(result, expected_wsl)
    
    def test_relative_path_conversion(self):
        """Test conversion of relative Windows paths"""
        cwd = os.getcwd()
        rel_path = "data\\input.txt"
        abs_path = os.path.join(cwd, rel_path)
        
        # Convert drive letter to lowercase for comparison
        drive = Path(cwd).drive.lower().rstrip(':')
        path_clean = cwd[len(drive)+1:].replace('\\', '/')
        expected = f"/mnt/{drive}/{path_clean}/data/input.txt"
        
        result = self.ft._convert_to_wsl_path(rel_path)
        self.assertEqual(result, expected)
    
    def test_invalid_paths(self):
        """Test handling of invalid paths"""
        invalid_paths = [
            "",  # empty
            "invalid:path",  # malformed
            "\\\\server\\share\\file.txt",  # UNC path
            "~/.bashrc"  # Linux path
        ]
        
        for path in invalid_paths:
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    self.ft._convert_to_wsl_path(path)
    
    def test_remote_path_generation(self):
        """Test default remote path generation"""
        test_cases = [
            ("data.csv", f"/home/{os.getenv('USER', 'user')}/data.csv"),
            ("config/settings.yaml", f"/home/{os.getenv('USER', 'user')}/settings.yaml"),
            ("..\\parent\\file.txt", f"/home/{os.getenv('USER', 'user')}/file.txt")
        ]
        
        for filename, expected in test_cases:
            with self.subTest(filename=filename):
                result = self.ft._get_remote_path(filename)
                self.assertEqual(result, expected)

if __name__ == '__main__':
    unittest.main()
