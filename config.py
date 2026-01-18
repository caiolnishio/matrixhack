"""
Configuration module for MatrixHack Automated Agent

This module provides configuration management for the agent system.
"""

import json
import os
from typing import Any, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class AgentConfig:
    """Configuration for automated agent"""
    name: str = "MatrixHackAgent"
    log_level: str = "INFO"
    auto_correct: bool = True
    max_retries: int = 3
    timeout: int = 300  # seconds
    enable_monitoring: bool = True
    quality_threshold: float = 0.85
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'AgentConfig':
        """Create configuration from dictionary"""
        return cls(**{k: v for k, v in config_dict.items() if k in cls.__annotations__})
    
    @classmethod
    def from_json(cls, json_path: str) -> 'AgentConfig':
        """Load configuration from JSON file"""
        with open(json_path, 'r') as f:
            config_dict = json.load(f)
        return cls.from_dict(config_dict)
    
    @classmethod
    def from_env(cls) -> 'AgentConfig':
        """Load configuration from environment variables"""
        return cls(
            name=os.getenv('AGENT_NAME', 'MatrixHackAgent'),
            log_level=os.getenv('AGENT_LOG_LEVEL', 'INFO'),
            auto_correct=os.getenv('AGENT_AUTO_CORRECT', 'true').lower() == 'true',
            max_retries=int(os.getenv('AGENT_MAX_RETRIES', '3')),
            timeout=int(os.getenv('AGENT_TIMEOUT', '300')),
            enable_monitoring=os.getenv('AGENT_MONITORING', 'true').lower() == 'true',
            quality_threshold=float(os.getenv('AGENT_QUALITY_THRESHOLD', '0.85'))
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return asdict(self)
    
    def to_json(self, json_path: str):
        """Save configuration to JSON file"""
        with open(json_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)


class ConfigManager:
    """Manages agent configuration with validation"""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize configuration manager"""
        self.config = config or AgentConfig()
    
    def validate(self) -> bool:
        """Validate configuration parameters"""
        if self.config.max_retries < 0:
            raise ValueError("max_retries must be non-negative")
        
        if self.config.timeout <= 0:
            raise ValueError("timeout must be positive")
        
        if not 0 <= self.config.quality_threshold <= 1:
            raise ValueError("quality_threshold must be between 0 and 1")
        
        if self.config.log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
            raise ValueError(f"Invalid log_level: {self.config.log_level}")
        
        return True
    
    def update(self, **kwargs):
        """Update configuration parameters"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        self.validate()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return getattr(self.config, key, default)


# Default configuration
DEFAULT_CONFIG = AgentConfig()
