"""
Configuration settings module for AI Terminal Assistant.
Handles loading and saving of application settings including API keys.
"""

import json
import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict


@dataclass
class AppSettings:
    """Data class holding all application settings."""
    openai_api_key: str = ""
    model: str = "gpt-4o-mini"
    theme: str = "dark"
    font_size: int = 12
    terminal_shell: str = ""  # Empty means use system default


class Settings:
    """
    Singleton class for managing application settings.
    Settings are stored in ~/.aiterm/config.json
    """

    _instance: Optional['Settings'] = None
    _config_dir: Path = Path.home() / ".aiterm"
    _config_file: Path = _config_dir / "config.json"

    def __new__(cls) -> 'Settings':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._settings = AppSettings()
        self._ensure_config_dir()
        self.load()

    def _ensure_config_dir(self) -> None:
        """Create config directory if it doesn't exist."""
        self._config_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> None:
        """Load settings from config file."""
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._settings = AppSettings(**data)
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Error loading settings: {e}")
                self._settings = AppSettings()

    def save(self) -> None:
        """Save current settings to config file."""
        try:
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self._settings), f, indent=2)
        except IOError as e:
            print(f"Error saving settings: {e}")

    @property
    def openai_api_key(self) -> str:
        return self._settings.openai_api_key

    @openai_api_key.setter
    def openai_api_key(self, value: str) -> None:
        self._settings.openai_api_key = value
        self.save()

    @property
    def model(self) -> str:
        return self._settings.model

    @model.setter
    def model(self, value: str) -> None:
        self._settings.model = value
        self.save()

    @property
    def theme(self) -> str:
        return self._settings.theme

    @theme.setter
    def theme(self, value: str) -> None:
        self._settings.theme = value
        self.save()

    @property
    def font_size(self) -> int:
        return self._settings.font_size

    @font_size.setter
    def font_size(self, value: int) -> None:
        self._settings.font_size = value
        self.save()

    @property
    def terminal_shell(self) -> str:
        """Get terminal shell, defaults to system shell if not set."""
        if self._settings.terminal_shell:
            return self._settings.terminal_shell
        # Return system default shell
        return os.environ.get('SHELL', '/bin/bash')

    @terminal_shell.setter
    def terminal_shell(self, value: str) -> None:
        self._settings.terminal_shell = value
        self.save()

    def has_api_key(self) -> bool:
        """Check if OpenAI API key is configured."""
        return bool(self._settings.openai_api_key)

    def reset(self) -> None:
        """Reset all settings to defaults."""
        self._settings = AppSettings()
        self.save()

