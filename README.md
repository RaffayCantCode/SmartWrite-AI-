# SmartWrite AI

SmartWrite AI is a lightweight desktop writing assistant for Windows. It runs as a small always-on-top overlay and helps correct selected text from almost any app, including browsers, editors, chat apps, and document tools.

The project is intentionally simple: it uses local Python logic for grammar rules, spelling suggestions, and personal vocabulary learning. There are no cloud APIs, subscriptions, or account requirements.

## Features

- Works across most Windows text fields and apps
- Floating overlay that stays visible without taking focus from your current window
- Hotkey-based scanning and correction
- Local grammar fixes for common mistakes such as `your/you're`, `to/too`, `could of/could have`, and repeated words
- Spellchecking with Python's built-in similarity matching
- Learns custom words, names, and slang into a local `smartwrite_vocab.json` file
- Accent color changes based on the active app
- Hide/show shortcut for quickly moving the overlay off screen

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- `pip`, which is included with most Python installs

SmartWrite AI uses Windows-specific behavior for window tracking and focus handling, so macOS and Linux are not currently supported.

## Quick Start

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR-USERNAME/SmartWrite-AI-.git
   cd SmartWrite-AI-
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the app:

   ```bash
   python smartwrite.py
   ```

The SmartWrite AI widget should appear near the top-right of your screen.

## How To Use

Select or place your cursor inside the text you want to scan, then use these shortcuts:

| Shortcut | Action |
| --- | --- |
| `F8` | Scan the selected text, or scan the current line if nothing is selected |
| `Y` | Apply the suggested correction |
| `I` | Teach SmartWrite the current words and keep your original text |
| `F9` | Hide or show the widget |

You can drag the widget by its title bar. If a suggested correction is long, click the widget text to expand it.

## How It Works

SmartWrite AI uses a local two-pass correction flow:

1. Grammar rules fix common structural mistakes and known phrase patterns.
2. Tokenized spellchecking compares unknown words against a local vocabulary while preserving punctuation and spacing.

When a sentence does not need correction, SmartWrite can learn unknown words from it. Learned words are stored in `smartwrite_vocab.json`, which is created automatically the first time the app learns something.

## Project Structure

```text
SmartWrite-AI-
|-- smartwrite.py       # Main desktop app and correction engine
|-- requirements.txt    # Python dependencies
`-- README.md           # Project documentation
```

## Troubleshooting

### Python is not recognized

Install Python from [python.org](https://www.python.org/downloads/) and make sure **Add Python to PATH** is selected during installation.

### The app does not respond to hotkeys

Try running the terminal as Administrator. Some apps, especially apps running with elevated permissions, may block keyboard automation from a normal user process.

### Text is not replaced correctly

SmartWrite uses copy, selection, and paste automation. Make sure the target app supports normal keyboard shortcuts such as `Ctrl+C`, `Ctrl+V`, and `Shift+Home`.

### A custom word keeps getting corrected

Scan the sentence and press `I` to teach SmartWrite your word. The word will be saved locally in `smartwrite_vocab.json`.

## Privacy

SmartWrite AI runs locally on your computer. It does not send your text to an external API or remote server.

## Notes For Contributors

This is a small Python desktop project. Good first improvements include:

- Expanding the grammar rule list
- Improving vocabulary coverage
- Adding tests for the correction engine
- Packaging the app into a Windows executable
- Adding a settings panel for shortcuts and learned vocabulary

## License

No license has been added yet. If you plan to publish this repository publicly, consider adding an open-source license such as MIT.
