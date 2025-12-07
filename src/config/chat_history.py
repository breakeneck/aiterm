"""
Chat history management for AI Terminal Assistant.
Saves and loads chat messages for persistence across sessions.
"""

import json
from pathlib import Path
from typing import List, Dict
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ChatMessage:
    """Represents a single chat message."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: str


class ChatHistory:
    """
    Manages chat history persistence.
    History is stored in ~/.aiterm/chat_history.json
    """

    _config_dir: Path = Path.home() / ".aiterm"
    _history_file: Path = _config_dir / "chat_history.json"
    _max_messages: int = 100  # Maximum messages to keep

    def __init__(self):
        self._messages: List[ChatMessage] = []
        self._ensure_config_dir()
        self.load()

    def _ensure_config_dir(self) -> None:
        """Create config directory if it doesn't exist."""
        self._config_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> None:
        """Load chat history from file."""
        if self._history_file.exists():
            try:
                with open(self._history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._messages = [
                        ChatMessage(**msg) for msg in data.get('messages', [])
                    ]
            except (json.JSONDecodeError, TypeError, KeyError) as e:
                print(f"Error loading chat history: {e}")
                self._messages = []

    def save(self) -> None:
        """Save chat history to file."""
        try:
            # Keep only last N messages
            messages_to_save = self._messages[-self._max_messages:]
            
            data = {
                'messages': [asdict(msg) for msg in messages_to_save],
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self._history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving chat history: {e}")

    def add_message(self, role: str, content: str) -> None:
        """Add a message to history."""
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat()
        )
        self._messages.append(message)
        self.save()

    def get_messages(self) -> List[ChatMessage]:
        """Get all messages."""
        return self._messages.copy()

    def clear(self) -> None:
        """Clear all chat history."""
        self._messages = []
        self.save()

    def get_conversation_context(self, max_messages: int = 20) -> List[Dict[str, str]]:
        """
        Get recent messages formatted for AI context.
        Returns list of {"role": "user/assistant", "content": "..."}
        """
        recent = self._messages[-max_messages:] if max_messages else self._messages
        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent
        ]

    def __len__(self) -> int:
        """Return number of messages in history."""
        return len(self._messages)

