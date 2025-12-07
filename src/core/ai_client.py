"""
AI Client module for interacting with OpenAI API.
"""

from typing import Optional, Any
from dataclasses import dataclass, field
import threading

from openai import OpenAI
from PySide6.QtCore import QObject, Signal

from ..config.settings import Settings


@dataclass
class Message:
    """Represents a chat message."""
    role: str  # 'user', 'assistant', 'system'
    content: str


@dataclass
class Conversation:
    """Manages conversation history."""
    messages: list[Message] = field(default_factory=list)

    SYSTEM_PROMPT = """Ти - AI асистент для роботи з терміналом. Ти допомагаєш користувачу виконувати команди в консолі.

Правила:
1. Коли пропонуєш команду для виконання, обгортай її в блок коду з ```bash або ```sh
2. Давай короткі, чіткі пояснення
3. Якщо бачиш результат команди, аналізуй його і пропонуй наступні кроки
4. Попереджай про потенційно небезпечні команди
5. Відповідай мовою користувача

Приклад формату команди:
```bash
ls -la
```
"""

    def __post_init__(self):
        # Add system message if empty
        if not self.messages:
            self.messages.append(Message(role="system", content=self.SYSTEM_PROMPT))

    def add_user_message(self, content: str) -> None:
        """Add a user message to the conversation."""
        self.messages.append(Message(role="user", content=content))

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to the conversation."""
        self.messages.append(Message(role="assistant", content=content))

    def add_command_result(self, command: str, result: str, exit_code: int) -> None:
        """Add command execution result to context."""
        status = "успішно" if exit_code == 0 else f"з помилкою (код {exit_code})"
        content = f"Виконана команда: `{command}`\nРезультат ({status}):\n```\n{result}\n```"
        self.messages.append(Message(role="user", content=content))

    def to_api_format(self) -> list[dict[str, Any]]:
        """Convert to OpenAI API format."""
        return [{"role": m.role, "content": m.content} for m in self.messages]

    def clear(self) -> None:
        """Clear conversation history, keeping system prompt."""
        self.messages = [Message(role="system", content=self.SYSTEM_PROMPT)]

    def load_from_history(self, history_messages: list[dict[str, str]]) -> None:
        """Load conversation from history messages."""
        self.clear()
        for msg in history_messages:
            self.messages.append(Message(role=msg["role"], content=msg["content"]))


class AIClient(QObject):
    """
    Client for interacting with OpenAI API.
    Supports streaming responses with Qt signals for thread safety.
    """

    # Signals for thread-safe communication
    token_received = Signal(str)  # Emitted for each token
    response_complete = Signal(str)  # Emitted when response is complete
    error_occurred = Signal(Exception)  # Emitted on error

    def __init__(self):
        super().__init__()
        self._settings = Settings()
        self._client: Optional[OpenAI] = None
        self._conversation = Conversation()
        self._current_thread: Optional[threading.Thread] = None
        self._stop_generation = False

    def _get_client(self) -> OpenAI:
        """Get or create OpenAI client."""
        if self._client is None or not self._settings.has_api_key():
            if not self._settings.has_api_key():
                raise ValueError("OpenAI API key is not configured. Please set it in Settings.")
            self._client = OpenAI(api_key=self._settings.openai_api_key)
        return self._client

    def is_configured(self) -> bool:
        """Check if AI client is properly configured."""
        return self._settings.has_api_key()

    def load_conversation_history(self, history_messages: list[dict[str, str]]) -> None:
        """Load conversation history from chat history."""
        self._conversation.load_from_history(history_messages)

    def send_message(self, message: str) -> None:
        """
        Send a message and stream the response.
        Emits signals: token_received, response_complete, error_occurred

        Args:
            message: User message
        """
        self._stop_generation = False

        def _stream():
            try:
                client = self._get_client()
                self._conversation.add_user_message(message)

                stream = client.chat.completions.create(
                    model=self._settings.model,
                    messages=self._conversation.to_api_format(),
                    stream=True
                )

                full_response = ""
                for chunk in stream:
                    if self._stop_generation:
                        break

                    if chunk.choices and chunk.choices[0].delta.content:
                        token = chunk.choices[0].delta.content
                        full_response += token
                        self.token_received.emit(token)

                self._conversation.add_assistant_message(full_response)
                self.response_complete.emit(full_response)

            except Exception as e:
                self.error_occurred.emit(e)

        self._current_thread = threading.Thread(target=_stream, daemon=True)
        self._current_thread.start()

    def send_command_result(
        self,
        command: str,
        result: str,
        exit_code: int
    ) -> None:
        """
        Send command execution result and get AI analysis.
        Emits signals: token_received, response_complete, error_occurred

        Args:
            command: The executed command
            result: Command output
            exit_code: Command exit code
        """
        self._stop_generation = False

        def _stream():
            try:
                client = self._get_client()
                self._conversation.add_command_result(command, result, exit_code)

                stream = client.chat.completions.create(
                    model=self._settings.model,
                    messages=self._conversation.to_api_format(),
                    stream=True
                )

                full_response = ""
                for chunk in stream:
                    if self._stop_generation:
                        break

                    if chunk.choices and chunk.choices[0].delta.content:
                        token = chunk.choices[0].delta.content
                        full_response += token
                        self.token_received.emit(token)

                self._conversation.add_assistant_message(full_response)
                self.response_complete.emit(full_response)

            except Exception as e:
                self.error_occurred.emit(e)

        self._current_thread = threading.Thread(target=_stream, daemon=True)
        self._current_thread.start()

    def stop_generation(self) -> None:
        """Stop current response generation."""
        self._stop_generation = True

    def clear_conversation(self) -> None:
        """Clear conversation history."""
        self._conversation.clear()

    @property
    def conversation(self) -> Conversation:
        """Get current conversation."""
        return self._conversation

