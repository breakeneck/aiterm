# 🤖 AI Terminal Assistant

Interactive AI assistant for terminal work powered by OpenAI GPT.

![Version](https://img.shields.io/badge/version-1.1.1-blue)
![Python](https://img.shields.io/badge/python-3.10+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

[🇺🇦 Українська версія](README_UA.md)

## ✨ Key Features

### 💬 AI Chat
- **History Persistence** - chat is saved between sessions
- **Markdown Support** - beautiful formatting of responses
- **Text Copying** - select and Ctrl+C
- **Context Memory** - AI remembers previous conversations

### 💻 Built-in Terminal
- Full-featured terminal emulator
- Command execution with confirmation
- AI-powered result analysis

### 🔒 Security
- Warnings for dangerous commands
- Confirmation before execution
- Ability to decline commands

## 📦 Installation

### Dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt content:**
```
PySide6>=6.6.0
openai>=1.0.0
```

### API Key Setup

1. Get API key: https://platform.openai.com/api-keys
2. Run the app: `python main.py`
3. Open: **File → Settings**
4. Enter API key (starts with `sk-...`)
5. Choose model (recommended `gpt-4o-mini`)

## 🚀 Quick Start

```bash
python main.py
```

## 📖 Usage

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Enter` | Send message |
| `Shift+Enter` | New line |
| `Ctrl+L` | Clear terminal |
| `Ctrl+Q` | Quit |

### Example AI Commands

**Basic Operations:**
```
show files in current directory
go to home directory
create file test.txt with text "Hello"
```

**System Information:**
```
show system information
how much disk space is used?
which processes consume the most memory?
```

**Git Operations:**
```
show git repository status
make a commit with message "Initial commit"
```

**Search & Filter:**
```
find all Python files in current directory
show last 10 lines from log.txt
```

## 🎨 Interface Features

### Markdown Formatting

AI responses support full Markdown:

#### Code Blocks
\```bash
ls -la
cd /home/user
\```

#### Inline Code
The `pwd` command shows current directory

#### Lists
- Item 1
- Item 2
  - Sub-item 2.1

#### Headers
# H1
## H2
### H3

#### Links
[OpenAI](https://openai.com)

### Text Copying

1. **Select** text with mouse in chat
2. **Copy:** `Ctrl+C` or right-click → Copy
3. **Paste:** `Ctrl+V`

Works for both your messages and AI responses!

## 📁 Project Structure

```
aiterm/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── CHANGELOG.md           # Change history (English)
├── README.md              # This documentation (English)
├── README_UA.md           # Ukrainian documentation
├── THREADING_FIX.md       # Threading fix documentation
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── settings.py         # Settings (API, theme)
│   │   └── chat_history.py     # Chat history storage
│   ├── core/
│   │   ├── ai_client.py        # OpenAI API client
│   │   └── command_parser.py   # Command parsing
│   └── ui/
│       ├── main_window.py      # Main window
│       ├── chat_widget.py      # Chat widget
│       ├── terminal_widget.py  # Terminal widget
│       └── settings_dialog.py  # Settings dialog
└── tests/
```

## 🗂️ Configuration Files

All settings are stored in `~/.aiterm/`:

```
~/.aiterm/
├── config.json          # API key, model, theme
└── chat_history.json    # Chat history (last 100 messages)
```

### chat_history.json Format

```json
{
  "messages": [
    {
      "role": "user",
      "content": "show files",
      "timestamp": "2024-12-07T12:30:00"
    },
    {
      "role": "assistant",
      "content": "Here's the command:\n```bash\nls -la\n```",
      "timestamp": "2024-12-07T12:30:05"
    }
  ],
  "last_updated": "2024-12-07T12:30:05"
}
```

## 🔧 Settings

### Available Models

- `gpt-4o` - newest, most powerful
- `gpt-4o-mini` - fast, economical (recommended)
- `gpt-4-turbo` - previous generation GPT-4
- `gpt-4` - original GPT-4
- `gpt-3.5-turbo` - budget-friendly, fast

### History Size

Change maximum saved messages:

```python
# src/config/chat_history.py
_max_messages: int = 100  # Change to desired value
```

## 🛠️ Development

### Run with Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

### Testing

```bash
# TODO: Add tests
python -m pytest tests/
```

## 🐛 Known Issues

- IDE warning about `QEvent.modifiers` (doesn't affect functionality)
- Type hints for OpenAI API (cosmetic)

## 📝 Usage Examples

### Scenario 1: Project Setup

**You:**
```
create a new Python project with Flask app structure
```

**AI:**
```markdown
I'll create the basic structure:

\```bash
mkdir myflask && cd myflask
mkdir -p app/{templates,static/{css,js},models}
touch app/__init__.py app/routes.py app/models.py
touch requirements.txt run.py
\```

This command will create a Flask project structure.
```

**→ Buttons:** ✅ Execute | ❌ Decline

### Scenario 2: Error Analysis

**You:**
```
run pytest and see why tests are failing
```

**AI executes:**
```bash
pytest -v
```

**AI analyzes result:**
```markdown
Found 2 errors:

1. **test_user_login** - ImportError: No module named 'flask_login'
2. **test_database** - Connection refused

**Solution:**
\```bash
pip install flask-login
\```
```

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

## 📄 License

MIT License - use freely!

## 🙏 Acknowledgments

- [OpenAI](https://openai.com) - AI API
- [PySide6](https://wiki.qt.io/Qt_for_Python) - GUI framework
- Python community

---

**Made with ❤️ to improve terminal workflow**

## 📞 Contact

Questions? Found a bug? Create an issue on GitHub!

---

## 🚦 Quick Start (TL;DR)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
python main.py

# 3. Configure API key
# File → Settings → paste key

# 4. Start working!
# Type: "show files"
```

**Done! Enjoy AI Terminal Assistant! 🎉**

## 🆕 Latest Updates

### Version 1.1.1 - December 7, 2024
- 🐛 **Fixed:** Critical segmentation fault on startup
- ✅ **Changed:** AIClient now uses Qt Signals for thread-safe UI updates
- 📚 **Added:** THREADING_FIX.md documentation

### Version 1.1.0 - December 7, 2024
- ✨ **New:** Chat history persistence between sessions
- ✨ **New:** Full Markdown support in AI responses
- ✨ **New:** Text copying from chat messages
- ✨ **New:** Enter to send, Shift+Enter for new line

See [CHANGELOG.md](CHANGELOG.md) for full history.

## 🌍 Language Versions

- **English:** [README.md](README.md) (you are here)
- **Українська:** [README_UA.md](README_UA.md)

