"""
Chat widget for AI interaction with command approval buttons.
"""

from typing import Optional, Callable
from dataclasses import dataclass

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QLabel, QPushButton, QTextEdit, QFrame, QTextBrowser
)
from PySide6.QtCore import Qt, Signal, QEvent
from PySide6.QtGui import QKeyEvent

from ..core.command_parser import CommandParser, ParsedCommand
from ..config.chat_history import ChatHistory


@dataclass
class PendingCommand:
    """A command waiting for user approval."""
    command: ParsedCommand
    approve_callback: Callable[[], None]
    decline_callback: Callable[[], None]


class MessageWidget(QFrame):
    """Widget for displaying a single chat message."""

    def __init__(self, role: str, content: str, parent=None):
        super().__init__(parent)
        self._role = role
        self._content = content
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)

        # Role label
        role_label = QLabel("Ти:" if self._role == "user" else "🤖 AI:")
        role_label.setStyleSheet(
            "font-weight: bold; color: #4fc3f7;" if self._role == "user"
            else "font-weight: bold; color: #81c784;"
        )
        layout.addWidget(role_label)

        # Content - використовуємо QTextBrowser для підтримки Markdown і копіювання
        self._content_widget = QTextBrowser()
        self._content_widget.setMarkdown(self._content)
        self._content_widget.setReadOnly(True)
        self._content_widget.setOpenExternalLinks(True)
        self._content_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._content_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._content_widget.setFrameStyle(0)  # Без рамки
        # CSS для красивого Markdown
        markdown_css = """
            QTextBrowser {
                background-color: transparent;
                color: #e0e0e0;
                padding: 5px;
                border: none;
                font-size: 13px;
                line-height: 1.6;
            }
            code {
                background-color: #1e1e1e;
                color: #4fc3f7;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
            pre {
                background-color: #1e1e1e;
                color: #e0e0e0;
                padding: 12px;
                border-radius: 6px;
                border-left: 4px solid #4fc3f7;
                font-family: 'Courier New', monospace;
                font-size: 12px;
                overflow-x: auto;
            }
            pre code {
                background-color: transparent;
                padding: 0;
                color: #e0e0e0;
            }
            a {
                color: #4fc3f7;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
            h1, h2, h3 {
                color: #81c784;
                margin-top: 10px;
                margin-bottom: 5px;
            }
            ul, ol {
                margin-left: 20px;
            }
            blockquote {
                border-left: 4px solid #616161;
                padding-left: 10px;
                margin-left: 0;
                color: #b0b0b0;
                font-style: italic;
            }
        """
        self._content_widget.setStyleSheet(markdown_css)

        # Встановлюємо CSS для документа
        self._content_widget.document().setDefaultStyleSheet(markdown_css)
        # Автоматичне підлаштування висоти
        self._content_widget.document().setDocumentMargin(0)
        self._content_widget.setMaximumHeight(2000)

        layout.addWidget(self._content_widget)

        # Styling
        self.setStyleSheet(f"""
            MessageWidget {{
                background-color: {'#2d3748' if self._role == 'user' else '#1e3a5f'};
                border-radius: 8px;
                margin: 2px;
            }}
        """)

    def update_content(self, content: str):
        """Update message content (for streaming)."""
        self._content = content
        self._content_widget.setMarkdown(content)


class CommandApprovalWidget(QFrame):
    """Widget for approving/declining a command."""

    approved = Signal(str)  # command
    declined = Signal()

    def __init__(self, command: ParsedCommand, parent=None):
        super().__init__(parent)
        self._command = command
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Header
        header = QLabel("🔧 Запропонована команда:")
        header.setStyleSheet("font-weight: bold; color: #ffa726;")
        layout.addWidget(header)

        # Command display
        cmd_display = QLabel(self._command.command)
        cmd_display.setWordWrap(True)
        cmd_display.setStyleSheet("""
            background-color: #1e1e1e;
            color: #4fc3f7;
            padding: 10px;
            border-radius: 5px;
            font-family: monospace;
        """)
        layout.addWidget(cmd_display)

        # Warning for dangerous commands
        if CommandParser.is_dangerous_command(self._command.command):
            warning = QLabel("⚠️ Увага: Ця команда може бути небезпечною!")
            warning.setStyleSheet("color: #f44336; font-weight: bold;")
            layout.addWidget(warning)

        # Description if available
        if self._command.description:
            desc = QLabel(self._command.description)
            desc.setStyleSheet("color: #9e9e9e; font-style: italic;")
            desc.setWordWrap(True)
            layout.addWidget(desc)

        # Buttons
        btn_layout = QHBoxLayout()

        approve_btn = QPushButton("✅ Виконати")
        approve_btn.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #66bb6a;
            }
            QPushButton:pressed {
                background-color: #388e3c;
            }
        """)
        approve_btn.clicked.connect(self._on_approve)

        decline_btn = QPushButton("❌ Відхилити")
        decline_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ef5350;
            }
            QPushButton:pressed {
                background-color: #d32f2f;
            }
        """)
        decline_btn.clicked.connect(self._on_decline)

        btn_layout.addWidget(approve_btn)
        btn_layout.addWidget(decline_btn)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Frame styling
        self.setStyleSheet("""
            CommandApprovalWidget {
                background-color: #37474f;
                border: 2px solid #ffa726;
                border-radius: 10px;
                margin: 5px;
            }
        """)

    def _on_approve(self):
        self.approved.emit(self._command.command)
        self.setEnabled(False)
        self.setStyleSheet("""
            CommandApprovalWidget {
                background-color: #1b5e20;
                border: 2px solid #4caf50;
                border-radius: 10px;
                margin: 5px;
                opacity: 0.7;
            }
        """)

    def _on_decline(self):
        self.declined.emit()
        self.setEnabled(False)
        self.setStyleSheet("""
            CommandApprovalWidget {
                background-color: #b71c1c;
                border: 2px solid #f44336;
                border-radius: 10px;
                margin: 5px;
                opacity: 0.7;
            }
        """)


class ChatWidget(QWidget):
    """
    Chat widget for AI interaction.
    Displays messages and provides command approval UI.
    """

    message_sent = Signal(str)  # user message
    command_approved = Signal(str)  # command to execute
    command_declined = Signal(str)  # declined command

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_assistant_message: Optional[MessageWidget] = None
        self._chat_history = ChatHistory()
        self._setup_ui()
        self._restore_history()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # Chat header
        header = QLabel("🤖 AI Terminal Assistant")
        header.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #4fc3f7;
            padding: 10px;
            background-color: #1e3a5f;
            border-radius: 5px;
        """)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Scrollable message area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #121212;
            }
        """)

        self._message_container = QWidget()
        self._message_layout = QVBoxLayout(self._message_container)
        self._message_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._message_layout.setSpacing(5)
        self._message_layout.addStretch()

        scroll.setWidget(self._message_container)
        self._scroll_area = scroll
        layout.addWidget(scroll, 1)

        # Input area
        input_frame = QFrame()
        input_frame.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 8px;
                padding: 5px;
            }
        """)
        input_layout = QVBoxLayout(input_frame)
        input_layout.setContentsMargins(5, 5, 5, 5)

        self._input_field = QTextEdit()
        self._input_field.setPlaceholderText("Напиши повідомлення... (Enter для відправки, Shift+Enter для нового рядка)")
        self._input_field.setMaximumHeight(80)
        self._input_field.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                color: #e0e0e0;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        self._input_field.installEventFilter(self)
        input_layout.addWidget(self._input_field)

        # Send button
        btn_layout = QHBoxLayout()

        self._send_btn = QPushButton("📤 Надіслати")
        self._send_btn.setStyleSheet("""
            QPushButton {
                background-color: #4fc3f7;
                color: #121212;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #81d4fa;
            }
            QPushButton:disabled {
                background-color: #555;
                color: #888;
            }
        """)
        self._send_btn.clicked.connect(self._on_send)

        self._clear_btn = QPushButton("🗑️ Очистити")
        self._clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #616161;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        self._clear_btn.clicked.connect(self.clear_chat)

        btn_layout.addWidget(self._send_btn)
        btn_layout.addWidget(self._clear_btn)
        btn_layout.addStretch()

        input_layout.addLayout(btn_layout)
        layout.addWidget(input_frame)

        # Widget styling
        self.setStyleSheet("background-color: #121212;")

    def eventFilter(self, obj, event):
        """Handle Enter key in input field."""
        if obj == self._input_field and event.type() == QEvent.Type.KeyPress:
            key_event: QKeyEvent = event  # type: ignore
            if key_event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if key_event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                    # Shift+Enter = new line (default behavior)
                    return False
                else:
                    # Enter = send message
                    self._on_send()
                    return True
        return super().eventFilter(obj, event)

    def _on_send(self):
        """Handle send button click."""
        text = self._input_field.toPlainText().strip()
        if text:
            self._input_field.clear()
            self.add_user_message(text)
            self.message_sent.emit(text)

    def add_user_message(self, content: str):
        """Add a user message to the chat."""
        msg = MessageWidget("user", content)
        self._insert_message_widget(msg)
        self._chat_history.add_message("user", content)

    def add_assistant_message(self, content: str):
        """Add a complete assistant message."""
        msg = MessageWidget("assistant", content)
        self._insert_message_widget(msg)
        self._current_assistant_message = None
        self._chat_history.add_message("assistant", content)

        # Check for commands in the message
        commands = CommandParser.parse_response(content)
        for cmd in commands:
            self._add_command_approval(cmd)

    def start_assistant_message(self):
        """Start a new streaming assistant message."""
        self._current_assistant_message = MessageWidget("assistant", "")
        self._insert_message_widget(self._current_assistant_message)

    def append_to_assistant_message(self, token: str):
        """Append token to current streaming message."""
        if self._current_assistant_message:
            current = self._current_assistant_message._content
            self._current_assistant_message.update_content(current + token)

    def finish_assistant_message(self, full_content: str):
        """Finish the current assistant message and check for commands."""
        if self._current_assistant_message:
            self._current_assistant_message.update_content(full_content)
            self._current_assistant_message = None

        self._chat_history.add_message("assistant", full_content)

        # Check for commands
        commands = CommandParser.parse_response(full_content)
        for cmd in commands:
            self._add_command_approval(cmd)

    def _add_command_approval(self, command: ParsedCommand):
        """Add command approval widget."""
        approval = CommandApprovalWidget(command)
        approval.approved.connect(self.command_approved.emit)
        approval.declined.connect(lambda: self.command_declined.emit(command.command))
        self._insert_message_widget(approval)

    def _insert_message_widget(self, widget: QWidget):
        """Insert widget before the stretch."""
        count = self._message_layout.count()
        self._message_layout.insertWidget(count - 1, widget)

        # Scroll to bottom
        from PySide6.QtCore import QTimer
        QTimer.singleShot(50, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        """Scroll chat to bottom."""
        scrollbar = self._scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_chat(self):
        """Clear all messages."""
        while self._message_layout.count() > 1:  # Keep stretch
            item = self._message_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Clear history
        self._chat_history.clear()

    def set_input_enabled(self, enabled: bool):
        """Enable/disable input."""
        self._input_field.setEnabled(enabled)
        self._send_btn.setEnabled(enabled)

    def _restore_history(self):
        """Restore chat history from previous session."""
        messages = self._chat_history.get_messages()

        if messages:
            # Add info message
            info = QLabel(f"📜 Відновлено {len(messages)} повідомлень з попередньої сесії")
            info.setStyleSheet("""
                color: #81c784;
                background-color: #1b5e20;
                padding: 8px;
                border-radius: 5px;
                margin: 5px;
                font-style: italic;
            """)
            info.setWordWrap(True)
            info.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._insert_message_widget(info)

            # Restore messages (without re-saving to history)
            for msg in messages:
                widget = MessageWidget(msg.role, msg.content)
                self._insert_message_widget(widget)

    def add_system_message(self, content: str):
        """Add a system notification message."""
        msg = QLabel(content)
        msg.setStyleSheet("""
            color: #ffa726;
            background-color: #3e2723;
            padding: 10px;
            border-radius: 5px;
            margin: 5px;
        """)
        msg.setWordWrap(True)
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._insert_message_widget(msg)

    def get_conversation_context(self, max_messages: int = 20):
        """Get recent conversation context for AI."""
        return self._chat_history.get_conversation_context(max_messages)

