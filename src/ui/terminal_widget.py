"""
Terminal widget - embedded terminal emulator using PTY.
"""

import os
import sys
import signal
from typing import Optional

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit
from PySide6.QtCore import Qt, Signal, QThread, QTimer
from PySide6.QtGui import QFont, QTextCursor, QKeyEvent, QColor, QPalette

# Platform-specific imports
if sys.platform != 'win32':
    import pty
    import select


class TerminalReader(QThread):
    """Thread for reading terminal output."""

    data_ready = Signal(str)
    finished_signal = Signal(int)  # exit code

    def __init__(self, fd: int):
        super().__init__()
        self._fd = fd
        self._running = True

    def run(self):
        """Read data from PTY."""
        while self._running:
            try:
                if sys.platform != 'win32':
                    readable, _, _ = select.select([self._fd], [], [], 0.1)
                    if readable:
                        data = os.read(self._fd, 4096)
                        if data:
                            try:
                                text = data.decode('utf-8', errors='replace')
                                self.data_ready.emit(text)
                            except Exception:
                                pass
                        else:
                            break
            except (OSError, IOError):
                break

    def stop(self):
        """Stop the reader thread."""
        self._running = False


class TerminalWidget(QWidget):
    """
    Terminal emulator widget using PTY (pseudo-terminal).
    Provides a full interactive terminal experience.
    """

    command_finished = Signal(str, str, int)  # command, output, exit_code

    def __init__(self, parent=None):
        super().__init__(parent)
        self._master_fd: Optional[int] = None
        self._slave_fd: Optional[int] = None
        self._pid: Optional[int] = None
        self._reader: Optional[TerminalReader] = None
        self._current_command = ""
        self._command_output = ""
        self._tracking_command = False

        self._setup_ui()
        self._start_terminal()

    def _setup_ui(self):
        """Setup the terminal UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Terminal display
        self._display = QPlainTextEdit()
        self._display.setReadOnly(False)

        # Set terminal-like appearance
        font = QFont("Monospace", 11)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self._display.setFont(font)

        # Dark theme
        palette = self._display.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor("#1e1e1e"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#d4d4d4"))
        self._display.setPalette(palette)

        self._display.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 5px;
            }
        """)

        # Handle key events
        self._display.keyPressEvent = self._handle_key_press

        layout.addWidget(self._display)

    def _start_terminal(self):
        """Start the PTY terminal."""
        if sys.platform == 'win32':
            self._display.appendPlainText("Terminal emulation is limited on Windows.\n")
            return

        try:
            # Create PTY
            self._master_fd, self._slave_fd = pty.openpty()

            # Fork process
            self._pid = os.fork()

            if self._pid == 0:
                # Child process
                os.close(self._master_fd)
                os.setsid()
                os.dup2(self._slave_fd, 0)
                os.dup2(self._slave_fd, 1)
                os.dup2(self._slave_fd, 2)
                os.close(self._slave_fd)

                shell = os.environ.get('SHELL', '/bin/bash')
                os.execvp(shell, [shell])
            else:
                # Parent process
                os.close(self._slave_fd)
                self._slave_fd = None

                # Start reader thread
                self._reader = TerminalReader(self._master_fd)
                self._reader.data_ready.connect(self._on_data_received)
                self._reader.start()

        except Exception as e:
            self._display.appendPlainText(f"Failed to start terminal: {e}\n")

    def _on_data_received(self, data: str):
        """Handle data received from PTY."""
        # Filter ANSI escape codes for basic display
        # A more complete implementation would parse and render them
        import re
        clean_data = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', data)
        clean_data = re.sub(r'\x1b\][^\x07]*\x07', '', clean_data)  # OSC sequences

        cursor = self._display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(clean_data)
        self._display.setTextCursor(cursor)
        self._display.ensureCursorVisible()

        if self._tracking_command:
            self._command_output += clean_data

    def _handle_key_press(self, event: QKeyEvent):
        """Handle keyboard input."""
        if self._master_fd is None:
            return

        key = event.key()
        modifiers = event.modifiers()
        text = event.text()

        # Handle special keys
        if key == Qt.Key.Key_Return or key == Qt.Key.Key_Enter:
            os.write(self._master_fd, b'\n')
        elif key == Qt.Key.Key_Backspace:
            os.write(self._master_fd, b'\x7f')
        elif key == Qt.Key.Key_Tab:
            os.write(self._master_fd, b'\t')
        elif key == Qt.Key.Key_Up:
            os.write(self._master_fd, b'\x1b[A')
        elif key == Qt.Key.Key_Down:
            os.write(self._master_fd, b'\x1b[B')
        elif key == Qt.Key.Key_Right:
            os.write(self._master_fd, b'\x1b[C')
        elif key == Qt.Key.Key_Left:
            os.write(self._master_fd, b'\x1b[D')
        elif key == Qt.Key.Key_Home:
            os.write(self._master_fd, b'\x1b[H')
        elif key == Qt.Key.Key_End:
            os.write(self._master_fd, b'\x1b[F')
        elif modifiers & Qt.KeyboardModifier.ControlModifier:
            if key == Qt.Key.Key_C:
                os.write(self._master_fd, b'\x03')
            elif key == Qt.Key.Key_D:
                os.write(self._master_fd, b'\x04')
            elif key == Qt.Key.Key_Z:
                os.write(self._master_fd, b'\x1a')
            elif key == Qt.Key.Key_L:
                os.write(self._master_fd, b'\x0c')
        elif text:
            os.write(self._master_fd, text.encode('utf-8'))

    def execute_command(self, command: str) -> None:
        """
        Execute a command in the terminal.

        Args:
            command: The command to execute
        """
        if self._master_fd is None:
            self.command_finished.emit(command, "Terminal not available", -1)
            return

        self._current_command = command
        self._command_output = ""
        self._tracking_command = True

        # Write command to terminal
        cmd_bytes = (command + '\n').encode('utf-8')
        os.write(self._master_fd, cmd_bytes)

        # Schedule checking for command completion
        QTimer.singleShot(500, self._check_command_complete)

    def _check_command_complete(self):
        """Check if command has completed (simplified heuristic)."""
        # In a real implementation, you'd track the prompt
        # For now, we'll wait a bit and consider it done
        QTimer.singleShot(1000, self._finish_command_tracking)

    def _finish_command_tracking(self):
        """Finish tracking the current command."""
        if self._tracking_command:
            self._tracking_command = False
            # Emit the command result
            self.command_finished.emit(
                self._current_command,
                self._command_output,
                0  # Exit code tracking would require more sophisticated handling
            )

    def send_input(self, text: str) -> None:
        """Send raw input to terminal."""
        if self._master_fd:
            os.write(self._master_fd, text.encode('utf-8'))

    def clear(self) -> None:
        """Clear the terminal display."""
        self._display.clear()
        if self._master_fd:
            os.write(self._master_fd, b'\x0c')  # Ctrl+L

    def closeEvent(self, event):
        """Clean up when widget is closed."""
        self._cleanup()
        super().closeEvent(event)

    def _cleanup(self):
        """Clean up terminal resources."""
        if self._reader:
            self._reader.stop()
            self._reader.wait(1000)

        if self._master_fd:
            try:
                os.close(self._master_fd)
            except OSError:
                pass
            self._master_fd = None

        if self._pid and self._pid > 0:
            try:
                os.kill(self._pid, signal.SIGTERM)
                os.waitpid(self._pid, os.WNOHANG)
            except OSError:
                pass
            self._pid = None

    def __del__(self):
        self._cleanup()

