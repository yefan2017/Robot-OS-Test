import unittest
import os
from unittest.mock import patch, MagicMock
from connection.connection_manager import ConnectionManager
import paramiko
import serial

class TestConnectionManager(unittest.TestCase):
    def setUp(self):
        self.conn_mgr = ConnectionManager()
        
    @patch.dict('os.environ', {'use_wsl': 'true'})
    def test_wsl_connection(self):
        """Test WSL connection type detection"""
        self.assertEqual(self.conn_mgr.get_connection_type(), "wsl")
        
    @patch.dict('os.environ', {'TARGET_IP': '127.0.0.1', 'TARGET_PASSWORD': 'test'})
    def test_ssh_connection(self):
        """Test SSH connection type detection"""
        self.assertEqual(self.conn_mgr.get_connection_type(), "ssh")
        
    @patch.dict('os.environ', {'UART_PORT': 'COM1'})
    def test_uart_connection(self):
        """Test UART connection type detection"""
        self.assertEqual(self.conn_mgr.get_connection_type(), "uart")
        
    @patch('paramiko.SSHClient')
    @patch.dict('os.environ', {'TARGET_IP': '127.0.0.1', 'TARGET_PASSWORD': 'test'})
    def test_ssh_connect_success(self, mock_ssh):
        """Test successful SSH connection"""
        mock_client = MagicMock()
        mock_ssh.return_value = mock_client
        success, message = self.conn_mgr.connect()
        self.assertTrue(success)
        self.assertEqual(self.conn_mgr.connection_state, "connected")
        
    @patch('serial.Serial')
    @patch.dict('os.environ', {'UART_PORT': 'COM1'})
    def test_uart_connect_success(self, mock_serial):
        """Test successful UART connection"""
        mock_serial.return_value = MagicMock()
        success, message = self.conn_mgr.connect()
        self.assertTrue(success)
        self.assertEqual(self.conn_mgr.connection_state, "connected")
        
    @patch.dict('os.environ', {'use_wsl': 'true'})
    def test_wsl_connect_success(self):
        """Test WSL connection"""
        success, message = self.conn_mgr.connect()
        self.assertTrue(success)
        self.assertEqual(self.conn_mgr.connection_state, "connected")
        
    @patch('paramiko.SSHClient')
    @patch.dict('os.environ', {'TARGET_IP': '127.0.0.1', 'TARGET_PASSWORD': 'test'})
    def test_ssh_command_execution(self, mock_ssh):
        """Test SSH command execution"""
        mock_client = MagicMock()
        mock_ssh.return_value = mock_client
        self.conn_mgr.connect()
        success, message = self.conn_mgr.send_command("ls")
        self.assertTrue(success)
        
    @patch('subprocess.run')
    @patch.dict('os.environ', {'use_wsl': 'true'})
    def test_wsl_command_execution(self, mock_run):
        """Test WSL command execution"""
        mock_run.return_value = MagicMock(stdout="test output", stderr="", returncode=0)
        self.conn_mgr.connect()
        success, message = self.conn_mgr.send_command("ls")
        self.assertTrue(success)
        self.assertIn("test output", message)
        
    @patch('connection.file_transfer.FileTransfer.upload_file')
    @patch.dict('os.environ', {'use_wsl': 'true'})
    def test_file_transfer_to_wsl(self, mock_upload):
        """Test file transfer to WSL"""
        mock_upload.return_value = (True, "Success")
        self.conn_mgr.connect()
        result = self.conn_mgr.transfer_file("local.txt", "remote.txt")
        self.assertTrue(result)
        
    @patch('connection.file_transfer.FileTransfer.download_file')
    @patch.dict('os.environ', {'use_wsl': 'true'})
    def test_file_download_from_wsl(self, mock_download):
        """Test file download from WSL"""
        mock_download.return_value = (True, "Success")
        self.conn_mgr.connect()
        result = self.conn_mgr.get_file("remote.txt", "local.txt")
        self.assertTrue(result)
        
    def test_disconnect(self):
        """Test disconnecting all connections"""
        with patch.object(self.conn_mgr, 'ssh', MagicMock()):
            with patch.object(self.conn_mgr, 'serial', MagicMock()):
                message = self.conn_mgr.disconnect()
                self.assertEqual(message, "Disconnected")
                self.assertEqual(self.conn_mgr.connection_state, "disconnected")

if __name__ == '__main__':
    unittest.main()
