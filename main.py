#!/usr/bin/env python3
"""
AI Terminal Assistant - Interactive AI agent for terminal tasks.

A cross-platform Python application with:
- Embedded terminal (left panel)
- AI chat assistant (right panel)
- Command approval system
- Settings for OpenAI API configuration
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from src.ui.main_window import MainWindow


def main():
    """Main application entry point."""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("AI Terminal Assistant")
    app.setOrganizationName("AITerm")

    # Create and show main window
    window = MainWindow()
    window.show()

    # Run application
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
