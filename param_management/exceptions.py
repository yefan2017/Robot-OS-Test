from typing import Dict

class CommandBuilderError(Exception):
    """Base exception for command builder errors"""
    pass

class ConfigError(CommandBuilderError):
    """Configuration related errors"""
    pass

class VersionError(CommandBuilderError):
    """Version compatibility errors"""
    pass

class TemplateError(CommandBuilderError):
    """Template processing errors"""
    pass

class ValidationError(CommandBuilderError):
    """Parameter validation errors"""
    
    def __init__(self, message: str, errors: Dict[str, str] = None):
        super().__init__(message)
        self.errors = errors or {}
        
    def __str__(self):
        if self.errors:
            return f"{super().__str__()}: {self.errors}"
        return super().__str__()
