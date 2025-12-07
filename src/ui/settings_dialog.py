"""
Settings dialog for configuring the application.
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QSpinBox,
    QTabWidget, QWidget, QMessageBox
)
from PySide6.QtCore import Qt

from ..config.settings import Settings


class SettingsDialog(QDialog):
    """Dialog for application settings."""
    
    MODELS = [
        "gpt-4o",
        "gpt-4o-mini",
        "gpt-4-turbo",
        "gpt-4",
        "gpt-3.5-turbo",
    ]
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._settings = Settings()
        self._setup_ui()
        self._load_settings()
    
    def _setup_ui(self):
        self.setWindowTitle("⚙️ Налаштування")
        self.setMinimumWidth(450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        
        # Tab widget
        tabs = QTabWidget()
        
        # API Tab
        api_tab = QWidget()
        api_layout = QFormLayout(api_tab)
        api_layout.setSpacing(15)
        
        # API Key
        self._api_key_input = QLineEdit()
        self._api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._api_key_input.setPlaceholderText("sk-...")
        self._api_key_input.setMinimumWidth(300)
        
        api_key_layout = QHBoxLayout()
        api_key_layout.addWidget(self._api_key_input)
        
        show_key_btn = QPushButton("👁️")
        show_key_btn.setMaximumWidth(40)
        show_key_btn.setCheckable(True)
        show_key_btn.toggled.connect(self._toggle_key_visibility)
        api_key_layout.addWidget(show_key_btn)
        
        api_layout.addRow("OpenAI API Key:", api_key_layout)
        
        # Model selection
        self._model_combo = QComboBox()
        self._model_combo.addItems(self.MODELS)
        api_layout.addRow("Модель:", self._model_combo)
        
        # Help text
        help_label = QLabel(
            "💡 Отримати API ключ можна на <a href='https://platform.openai.com/api-keys'>platform.openai.com</a>"
        )
        help_label.setOpenExternalLinks(True)
        help_label.setStyleSheet("color: #81d4fa;")
        api_layout.addRow("", help_label)
        
        tabs.addTab(api_tab, "🔑 API")
        
        # Appearance Tab
        appearance_tab = QWidget()
        appearance_layout = QFormLayout(appearance_tab)
        appearance_layout.setSpacing(15)
        
        # Font size
        self._font_size_spin = QSpinBox()
        self._font_size_spin.setRange(8, 24)
        self._font_size_spin.setValue(12)
        appearance_layout.addRow("Розмір шрифту:", self._font_size_spin)
        
        # Theme
        self._theme_combo = QComboBox()
        self._theme_combo.addItems(["dark", "light"])
        appearance_layout.addRow("Тема:", self._theme_combo)
        
        tabs.addTab(appearance_tab, "🎨 Вигляд")
        
        # Terminal Tab
        terminal_tab = QWidget()
        terminal_layout = QFormLayout(terminal_tab)
        terminal_layout.setSpacing(15)
        
        # Shell
        self._shell_input = QLineEdit()
        self._shell_input.setPlaceholderText("Залиште порожнім для системного шелу")
        terminal_layout.addRow("Shell:", self._shell_input)
        
        tabs.addTab(terminal_tab, "💻 Термінал")
        
        layout.addWidget(tabs)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton("💾 Зберегти")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #66bb6a;
            }
        """)
        save_btn.clicked.connect(self._save_settings)
        
        cancel_btn = QPushButton("❌ Скасувати")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #616161;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        # Dialog styling
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
            }
            QLineEdit, QComboBox, QSpinBox {
                background-color: #2d2d2d;
                color: #e0e0e0;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 8px;
            }
            QTabWidget::pane {
                border: 1px solid #444;
                border-radius: 5px;
                background-color: #252525;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #e0e0e0;
                padding: 10px 20px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #4fc3f7;
                color: #121212;
            }
        """)
    
    def _toggle_key_visibility(self, show: bool):
        """Toggle API key visibility."""
        self._api_key_input.setEchoMode(
            QLineEdit.EchoMode.Normal if show else QLineEdit.EchoMode.Password
        )
    
    def _load_settings(self):
        """Load current settings into the form."""
        self._api_key_input.setText(self._settings.openai_api_key)
        
        model_index = self._model_combo.findText(self._settings.model)
        if model_index >= 0:
            self._model_combo.setCurrentIndex(model_index)
        
        self._font_size_spin.setValue(self._settings.font_size)
        
        theme_index = self._theme_combo.findText(self._settings.theme)
        if theme_index >= 0:
            self._theme_combo.setCurrentIndex(theme_index)
        
        self._shell_input.setText(self._settings._settings.terminal_shell)
    
    def _save_settings(self):
        """Save settings and close dialog."""
        api_key = self._api_key_input.text().strip()
        
        # Validate API key format (basic check)
        if api_key and not api_key.startswith(('sk-', 'sess-')):
            QMessageBox.warning(
                self,
                "Невірний формат",
                "API ключ повинен починатися з 'sk-'"
            )
            return
        
        # Save settings
        self._settings.openai_api_key = api_key
        self._settings.model = self._model_combo.currentText()
        self._settings.font_size = self._font_size_spin.value()
        self._settings.theme = self._theme_combo.currentText()
        self._settings.terminal_shell = self._shell_input.text().strip()
        
        QMessageBox.information(
            self,
            "Збережено",
            "Налаштування успішно збережено!"
        )
        self.accept()

