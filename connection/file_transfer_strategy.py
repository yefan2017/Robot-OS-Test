# -*- coding: utf-8 -*-

import abc
import paramiko
import subprocess
import logging

class FileTransferStrategy(abc.ABC):
    @abc.abstractmethod
    def upload_file(self, local_path: str, remote_path: str) -> bool:
        pass

    @abc.abstractmethod
    def download_file(self, remote_path: str, local_path: str) -> bool:
        pass

class SSHFileTransferStrategy(FileTransferStrategy):
    def __init__(self, ssh_client: paramiko.SSHClient):
        self.ssh = ssh_client
        
    def upload_file(self, local_path: str, remote_path: str) -> bool:
        try:
            sftp = self.ssh.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            return True
        except Exception as e:
            logging.error(f"SSH upload failed: {str(e)}")
            return False
            
    def download_file(self, remote_path: str, local_path: str) -> bool:
        try:
            sftp = self.ssh.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            return True
        except Exception as e:
            logging.error(f"SSH download failed: {str(e)}")
            return False

class WSLFileTransferStrategy(FileTransferStrategy):
    def _convert_to_wsl_path(self, windows_path: str) -> str:
        """Convert Windows path to WSL path using wslpath"""
        result = subprocess.run(
            ['wsl', 'wslpath', '-a', windows_path],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            raise ValueError(f"Path conversion failed: {result.stderr}")
        return result.stdout.strip()
    
    def upload_file(self, local_path: str, remote_path: str) -> bool:
        try:
            wsl_path = self._convert_to_wsl_path(remote_path)
            subprocess.run(['wsl', 'cp', local_path, wsl_path], check=True)
            return True
        except subprocess.CalledProcessError as e:
            logging.error(f"WSL upload failed: {str(e)}")
            return False
            
    def download_file(self, remote_path: str, local_path: str) -> bool:
        try:
            wsl_path = self._convert_to_wsl_path(remote_path)
            subprocess.run(['wsl', 'cp', wsl_path, local_path], check=True)
            return True
        except subprocess.CalledProcessError as e:
            logging.error(f"WSL download failed: {str(e)}")
            return False
