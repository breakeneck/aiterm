"""
Command parser module for extracting executable commands from AI responses.
"""

import re
from typing import List, NamedTuple
from enum import Enum


class CommandType(Enum):
    """Type of command extracted from AI response."""
    SHELL = "shell"
    PYTHON = "python"
    EXPLANATION = "explanation"


class ParsedCommand(NamedTuple):
    """Represents a parsed command from AI response."""
    command: str
    command_type: CommandType
    description: str = ""


class CommandParser:
    """
    Parses AI responses to extract executable commands.
    Supports markdown code blocks and inline commands.
    """

    # Regex patterns for command extraction
    CODE_BLOCK_PATTERN = re.compile(
        r'```(?P<lang>bash|sh|shell|python|py)?\s*\n(?P<code>.*?)```',
        re.DOTALL | re.IGNORECASE
    )

    INLINE_COMMAND_PATTERN = re.compile(
        r'`([^`]+)`'
    )

    COMMAND_MARKER_PATTERN = re.compile(
        r'\[COMMAND\]\s*(.+?)\s*\[/COMMAND\]',
        re.DOTALL
    )

    @classmethod
    def parse_response(cls, response: str) -> List[ParsedCommand]:
        """
        Parse AI response and extract all commands.

        Args:
            response: The AI response text

        Returns:
            List of ParsedCommand objects
        """
        commands = []

        # First, try to find explicit command markers
        marker_matches = cls.COMMAND_MARKER_PATTERN.findall(response)
        for cmd in marker_matches:
            cmd = cmd.strip()
            if cmd:
                commands.append(ParsedCommand(
                    command=cmd,
                    command_type=CommandType.SHELL,
                    description="Запропонована команда"
                ))

        # If no markers found, look for code blocks
        if not commands:
            for match in cls.CODE_BLOCK_PATTERN.finditer(response):
                lang = match.group('lang') or 'bash'
                code = match.group('code').strip()

                if not code:
                    continue

                cmd_type = CommandType.PYTHON if lang.lower() in ('python', 'py') else CommandType.SHELL

                # Get context around the code block for description
                start = max(0, match.start() - 100)
                context = response[start:match.start()].strip()
                # Take last line as description
                desc_lines = context.split('\n')
                description = desc_lines[-1] if desc_lines else ""

                commands.append(ParsedCommand(
                    command=code,
                    command_type=cmd_type,
                    description=description
                ))

        return commands

    @classmethod
    def extract_single_command(cls, response: str) -> ParsedCommand | None:
        """
        Extract the first/main command from response.

        Args:
            response: The AI response text

        Returns:
            ParsedCommand or None if no command found
        """
        commands = cls.parse_response(response)
        return commands[0] if commands else None

    @classmethod
    def is_dangerous_command(cls, command: str) -> bool:
        """
        Check if command might be dangerous.

        Args:
            command: The command to check

        Returns:
            True if command seems dangerous
        """
        dangerous_patterns = [
            r'\brm\s+-rf\s+[/~]',  # rm -rf / or ~
            r'\bmkfs\b',
            r'\bdd\s+.*of=/dev/',
            r'>\s*/dev/sd[a-z]',
            r'\bformat\b.*[cC]:',
            r'\b:(){ :\|:& };:',  # Fork bomb
            r'\bchmod\s+-R\s+777\s+/',
            r'\bsudo\s+rm\s+-rf\s+--no-preserve-root',
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                return True
        return False

    @classmethod
    def format_command_for_display(cls, command: str, max_length: int = 80) -> str:
        """
        Format command for display in UI.

        Args:
            command: The command to format
            max_length: Maximum display length

        Returns:
            Formatted command string
        """
        # Remove extra whitespace
        command = ' '.join(command.split())

        if len(command) > max_length:
            return command[:max_length - 3] + "..."
        return command

