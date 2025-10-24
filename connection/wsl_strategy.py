# -*- coding: utf-8 -*-

import subprocess
import time
import os
import re
import logging
import shlex
from typing import Tuple, Dict, Any
from .connection_strategy import ConnectionStrategy
from utils.encoding_utils import safe_str, get_system_encoding

class WSLStrategy(ConnectionStrategy):
    def __init__(self, config: dict):
        self.config = config
        self.connection_state = "disconnected"
        self.last_activity = time.time()
        # Get WSL distribution from config or default
        if not self.config.get('WSL_DISTRO'):
            self.config['WSL_DISTRO'] = "Ubuntu-20.04"  # Use hyphenated name
        
        
        # Auto-detect system encoding with GBK fallback for Chinese systems
        self.encoding = self._detect_system_encoding()
        logging.info(f"Using detected encoding: {self.encoding}")
        
    def connect(self) -> Tuple[bool, str]:
        if self.connection_state == "connected":
            return True, "Already connected"
            
        try:
            # 使用二进制输出避免编码问题
            distro_check = subprocess.run(
                ["wsl", "--list", "--quiet"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=5
          )
        
            # 动态检测编码
            encoding = self._detect_encoding(distro_check.stdout)
            stdout = distro_check.stdout.decode(encoding, errors='replace').strip()
        
            # 标准化发行版名称比较 )
            normalized_distro = self._normalize_wsl_name(self.config['WSL_DISTRO'])
            normalized_output = [self._normalize_wsl_name(name) for name in stdout.splitlines()]
        
            if normalized_distro not in normalized_output:
                # 显示原始发行版名称以便调试
                error_msg = f"WSL distribution '{self.config['WSL_DISTRO']}' (normalized: '{normalized_distro}') not found. Available: {', '.join(stdout.splitlines())} (normalized: {', '.join(normalized_output)})"
                return False, error_msg

            self.connection_state = "connected"  # 状态更新
            logging.info(f"WSL distribution normalized: '{normalized_distro}'")
                         
            return True, f"{normalized_distro}"
        except Exception as e:
            return False, f"WSL connection failed, Exception: {safe_str(e)}"
    
    def _detect_encoding(self, data: bytes) -> str:
        """自动检测二进制数据的编码"""
        if data.startswith(b'\xff\xfe') or data.startswith(b'\xfe\xff'):
            return 'utf-16'
        try:
            # 优先尝试UTF-8
            data.decode('utf-8')
            return 'utf-8'
        except UnicodeDecodeError:
            try:
                # 尝试GBK编码（中文系统常见）
                data.decode('gbk')
                return 'gbk'
            except:
                try:
                    # 尝试系统默认编码
                    import locale
                    return locale.getpreferredencoding()
                except:
                    return 'utf-8'  # Ultimate fallback
                    
    def _detect_system_encoding(self) -> str:
        """检测系统默认编码"""
        try:
            import locale
            return locale.getpreferredencoding()
        except:
            return 'gbk'  # Default to GBK for Chinese systems

    def _normalize_wsl_name(self, name: str) -> str:
        """标准化WSL名称：移除特殊字符但保留连字符和点号"""
        if not name:
            return ""
        # 保留字母、数字、连字符(-)和点号(.)
        cleaned = re.sub(r"[^a-zA-Z0-9\-\.,]", "", name)
        # 统一转为小写
        return cleaned

    def _convert_to_wsl_path(self, path: str) -> str:
        """
        Convert path to WSL format using wslpath command
        - Handles both Windows and Linux-style paths
        - Returns absolute WSL path
        """
        # Return Linux paths directly
        if path.startswith('/'):
            return path
        
        # Properly handle Windows paths: C:\path\to\file -> /mnt/c/path/to/file
        if ':' in path:
            # Normalize path: replace backslashes with forward slashes
            normalized_path = path.replace('\\', '/')
            # Extract drive letter and path
            drive, rest = normalized_path.split(':', 1)
            drive = drive.lower()
            # Remove leading slashes
            if rest.startswith('/'):
                rest = rest[1:]
            return f"/mnt/{drive}/{rest}"
        
        # Handle relative paths by converting to absolute
        abs_path = os.path.abspath(path)
        if ':' in abs_path:
            return self._convert_to_wsl_path(abs_path)
        
        # Fallback: return the path with backslashes replaced
        return path.replace('\\', '/')

    def disconnect(self) -> str:
        self.connection_state = "disconnected"
        return "WSL disconnected"
    
    def send_command(self, command: str, timeout: int = None) -> Tuple[bool, str]:
        if self.connection_state != "connected":
            return False, "Not connected"
            
        try:
            # Run command and capture binary output
            result = subprocess.run(
                ["wsl", "-d", self.config['WSL_DISTRO'], "bash", "-c", command],
                capture_output=True,
                timeout=timeout or 30
            )
            self.last_activity = time.time()
            
            # Decode with error handling
            try:
                output = result.stdout.decode(self.encoding, errors='replace')
            except UnicodeDecodeError:
                output = result.stdout.decode('gbk', errors='replace')
                
            if result.stderr:
                try:
                    error_output = result.stderr.decode(self.encoding, errors='replace')
                except UnicodeDecodeError:
                    error_output = result.stderr.decode('gbk', errors='replace')
                output = output + "\nError: " + error_output
            
            return result.returncode == 0, output
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, f"Command failed: {safe_str(e)}"
    
    def wait_for_response(self, pattern: str, timeout: int = None) -> Tuple[bool, str]:
        # WSL doesn't support persistent sessions like SSH/UART
        return False, "Not implemented for WSL"
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "type": "wsl",
            "state": self.connection_state,
            "last_activity": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity))
        }
    
    def transfer_file(self, local_path: str, remote_path: str) -> bool:
        try:
            # Get absolute home directory
            home_dir = self._get_wsl_home()
            
            # Convert remote path
            abs_remote = remote_path.replace('~', home_dir)
            remote_dir = os.path.dirname(abs_remote)
            
            # Create directory in WSL
            result = subprocess.run(
                ["wsl", "--distribution", self.config['WSL_DISTRO'], "mkdir", "-p", remote_dir],
                capture_output=True,
                text=True,
                encoding=self.encoding,
                errors='replace'
            )
            if result.returncode != 0:
                logging.error(f"Directory creation failed: {result.stderr}")
                return False
                
            # Copy file using wsl command with Windows path
            # Use the Windows path directly since WSL can access Windows filesystem
            win_path = os.path.abspath(local_path)
            # Convert Windows path to WSL format
            win_path_clean = win_path[2:].replace('\\', '/')
            wsl_path = "/mnt/c/" + win_path[0].lower() + win_path_clean
            result = subprocess.run(
                ["wsl", "--distribution", self.config['WSL_DISTRO'], "cp", wsl_path, abs_remote],
                capture_output=True,
                text=True,
                encoding=self.encoding,
                errors='replace'
            )
            if result.returncode != 0:
                logging.error(f"File transfer failed: {result.stderr}")
                return False
            return True
        except Exception as e:
            logging.error(f"File transfer failed: {safe_str(e)}")
            return False
            
    def _get_wsl_home(self) -> str:
        """Get absolute home directory path"""
        try:
            result = subprocess.run(
                ["wsl", "--distribution", self.config['WSL_DISTRO'], "echo", "$HOME"],
                capture_output=True,
                text=True,
                encoding=self.encoding,
                errors='replace',
                check=True
            )
            return result.stdout.strip()
        except Exception as e:
            logging.error(f"Failed to get WSL home directory: {safe_str(e)}")
            return "/home"
        
    def get_file(self, remote_path: str, local_path: str) -> bool:
        try:
            # Ensure local directory exists
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            # Use wsl command to copy file directly
            result = subprocess.run(
                ["wsl", "--distribution", self.config['WSL_DISTRO'], 
                 "cp", remote_path, self._convert_to_wsl_path(local_path)],
                capture_output=True,
                text=True,
                encoding=self.encoding,
                errors='replace'
            )
            return result.returncode == 0
        except Exception as e:
            logging.error(f"File download failed: {safe_str(e)}")
            return False
