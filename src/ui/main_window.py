"""
Main window of the AI Terminal Assistant application.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QSplitter,
    QStatusBar, QMessageBox
)
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QAction, QKeySequence

from .terminal_widget import TerminalWidget
from .chat_widget import ChatWidget
from .settings_dialog import SettingsDialog
from ..core.ai_client import AIClient
from ..config.settings import Settings


class MainWindow(QMainWindow):
    """
    Main application window with terminal and chat panels.
    """
    
    def __init__(self):
        super().__init__()
        self._settings = Settings()
        self._ai_client = AIClient()
        
        self._setup_ui()
        self._setup_menu()
        self._setup_status_bar()
        self._connect_signals()
        
        self._check_api_key()
    
    def _setup_ui(self):
        """Setup the main UI layout."""
        self.setWindowTitle("🤖 AI Terminal Assistant")
        self.setMinimumSize(1200, 700)
        
        # Central widget with splitter
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Terminal (left side)
        self._terminal = TerminalWidget()
        splitter.addWidget(self._terminal)
        
        # Chat (right side)
        self._chat = ChatWidget()
        splitter.addWidget(self._chat)
        
        # Set initial sizes (60% terminal, 40% chat)
        splitter.setSizes([700, 500])
        
        layout.addWidget(splitter)
        
        # Apply dark theme
        self._apply_theme()
    
    def _apply_theme(self):
        """Apply application theme."""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #121212;
            }
            QMenuBar {
                background-color: #1e1e1e;
                color: #e0e0e0;
                padding: 5px;
            }
            QMenuBar::item {
                padding: 5px 10px;
                border-radius: 3px;
            }
            QMenuBar::item:selected {
                background-color: #4fc3f7;
                color: #121212;
            }
            QMenu {
                background-color: #2d2d2d;
                color: #e0e0e0;
                border: 1px solid #444;
            }
            QMenu::item {
                padding: 8px 25px;
            }
            QMenu::item:selected {
                background-color: #4fc3f7;
                color: #121212;
            }
            QStatusBar {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QSplitter::handle {
                background-color: #4fc3f7;
                width: 3px;
            }
        """)
    
    def _setup_menu(self):
        """Setup menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("📁 Файл")
        
        new_session = QAction("🔄 Нова сесія", self)
        new_session.setShortcut(QKeySequence("Ctrl+N"))
        new_session.triggered.connect(self._new_session)
        file_menu.addAction(new_session)
        
        file_menu.addSeparator()
        
        settings_action = QAction("⚙️ Налаштування", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self._open_settings)
        file_menu.addAction(settings_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("🚪 Вихід", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("👁️ Вигляд")
        
        clear_terminal = QAction("🧹 Очистити термінал", self)
        clear_terminal.setShortcut(QKeySequence("Ctrl+L"))
        clear_terminal.triggered.connect(self._terminal.clear)
        view_menu.addAction(clear_terminal)
        
        clear_chat = QAction("🗑️ Очистити чат", self)
        clear_chat.triggered.connect(self._clear_all)
        view_menu.addAction(clear_chat)
        
        # Help menu
        help_menu = menubar.addMenu("❓ Допомога")
        
        about_action = QAction("ℹ️ Про програму", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_status_bar(self):
        """Setup status bar."""
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._update_status("Готовий до роботи")
    
    def _update_status(self, message: str):
        """Update status bar message."""
        self._status_bar.showMessage(message)
    
    def _connect_signals(self):
        """Connect widget signals."""
        # Chat signals
        self._chat.message_sent.connect(self._on_user_message)
        self._chat.command_approved.connect(self._on_command_approved)
        self._chat.command_declined.connect(self._on_command_declined)
        
        # Terminal signals
        self._terminal.command_finished.connect(self._on_command_finished)

        # AI client signals (thread-safe)
        self._ai_client.token_received.connect(self._on_ai_token)
        self._ai_client.response_complete.connect(self._on_ai_complete)
        self._ai_client.error_occurred.connect(self._on_ai_error)

        # Load chat history into AI client
        conversation_context = self._chat.get_conversation_context()
        if conversation_context:
            self._ai_client.load_conversation_history(conversation_context)

    def _check_api_key(self):
        """Check if API key is configured."""
        if not self._settings.has_api_key():
            self._chat.add_system_message(
                "⚠️ API ключ не налаштований. Перейдіть в Файл → Налаштування щоб додати OpenAI API ключ."
            )
    
    @Slot(str)
    def _on_user_message(self, message: str):
        """Handle user message from chat."""
        if not self._ai_client.is_configured():
            self._chat.add_system_message(
                "❌ Спочатку налаштуйте API ключ в налаштуваннях!"
            )
            return
        
        self._update_status("🤔 AI думає...")
        self._chat.set_input_enabled(False)
        self._chat.start_assistant_message()
        
        # Signals will be emitted and handled by connected slots
        self._ai_client.send_message(message)

    @Slot(str)
    def _on_ai_token(self, token: str):
        """Handle streaming token from AI."""
        self._chat.append_to_assistant_message(token)
    
    @Slot(str)
    def _on_ai_complete(self, full_response: str):
        """Handle complete AI response."""
        self._chat.finish_assistant_message(full_response)
        self._chat.set_input_enabled(True)
        self._update_status("✅ Готовий")
    
    @Slot(Exception)
    def _on_ai_error(self, error: Exception):
        """Handle AI error."""
        self._chat.add_system_message(f"❌ Помилка: {str(error)}")
        self._chat.set_input_enabled(True)
        self._update_status("❌ Помилка")
    
    @Slot(str)
    def _on_command_approved(self, command: str):
        """Handle approved command."""
        self._update_status(f"▶️ Виконую: {command[:50]}...")
        self._chat.add_system_message(f"▶️ Виконую команду: {command}")
        self._terminal.execute_command(command)
    
    @Slot(str)
    def _on_command_declined(self, command: str):
        """Handle declined command."""
        self._chat.add_system_message(f"❌ Команду відхилено: {command}")
        self._update_status("Команду відхилено")
    
    @Slot(str, str, int)
    def _on_command_finished(self, command: str, output: str, exit_code: int):
        """Handle command execution result."""
        status = "успішно" if exit_code == 0 else f"з помилкою (код {exit_code})"
        self._chat.add_system_message(f"✅ Команда завершена {status}")
        self._update_status(f"Команда завершена {status}")
        
        # Send result to AI for analysis if configured
        if self._ai_client.is_configured():
            self._chat.start_assistant_message()
            self._chat.set_input_enabled(False)
            self._update_status("🤔 AI аналізує результат...")
            
            # Signals will be emitted and handled by connected slots
            self._ai_client.send_command_result(command, output, exit_code)

    def _new_session(self):
        """Start a new session."""
        self._ai_client.clear_conversation()
        self._chat.clear_chat()
        self._terminal.clear()
        self._update_status("🔄 Нова сесія")
        self._check_api_key()
    
    def _clear_all(self):
        """Clear chat and conversation."""
        self._ai_client.clear_conversation()
        self._chat.clear_chat()
        self._update_status("🗑️ Чат очищено")
    
    def _open_settings(self):
        """Open settings dialog."""
        dialog = SettingsDialog(self)
        if dialog.exec():
            # Refresh AI client with new settings
            self._ai_client = AIClient()
            self._update_status("⚙️ Налаштування оновлено")
            
            if self._settings.has_api_key():
                self._chat.add_system_message("✅ API ключ налаштовано!")
    
    def _show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "Про AI Terminal Assistant",
            """
            <h2>🤖 AI Terminal Assistant</h2>
            <p>Версія 1.0.0</p>
            <p>Інтерактивний AI помічник для роботи з терміналом.</p>
            <p>Функції:</p>
            <ul>
                <li>Вбудований термінал</li>
                <li>AI асистент на базі OpenAI</li>
                <li>Виконання команд з підтвердженням</li>
                <li>Аналіз результатів команд</li>
            </ul>
            <p>© 2024</p>
            """
        )
    
    def closeEvent(self, event):
        """Handle window close."""
        self._terminal._cleanup()
        event.accept()

