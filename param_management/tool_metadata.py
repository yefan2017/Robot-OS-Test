from dataclasses import dataclass
from typing import Dict, List, Optional
from packaging import version

@dataclass
class VersionChange:
    parameter: str
    added: bool = False
    deprecated: bool = False
    behavior_changed: Optional[str] = None

@dataclass
class VersionCheck:
    version: str
    changes: List[VersionChange]

@dataclass
class ToolMetadata:
    version: str
    min_version: str
    version_checks: List[VersionCheck]
    dependencies: Dict[str, str] = None

    def is_version_compatible(self, current_version: str) -> bool:
        """Check if current version meets minimum requirements"""
        try:
            return version.parse(current_version) >= version.parse(self.min_version)
        except version.InvalidVersion:
            return False
