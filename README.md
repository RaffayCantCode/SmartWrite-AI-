🚀 SmartWrite AI

**SmartWrite AI** is a lightweight, context-aware, 100% local desktop writing assistant built in Python. Unlike web-based grammar checkers that force you to copy and paste text, SmartWrite sits as a minimalist, always-on-top overlay that works universally across any application on your operating system (Chrome, VS Code, Discord, Word, etc.).

It utilizes a custom Two-Pass Natural Language Processing (NLP) engine to detect structural grammar issues and spelling mistakes without relying on external APIs or internet connectivity.

✨ Key Features

🌐 Universal App Integration:** Works seamlessly over any text field in Windows.
🧠 Two-Pass NLP Engine:** * *Pass 1 (Context & Grammar):* Fixes structural and homophone errors (e.g., *your/you're*, *to/too*) based on surrounding words.

Pass 2 (Pattern Matching):* Uses `difflib` Gestalt pattern matching for intelligent spellchecking, utilizing strict cutoffs to preserve your intended meaning.
👻 Ghost Window Architecture:** Utilizes Win32 API hooks (`WS_EX_NOACTIVATE`) to ensure the floating widget *never* steals your typing cursor or window focus.
📈 Persistent Ghost Learning:** The AI actively adapts to your writing style. If you type localized slang or unique names, it silently studies structurally perfect sentences and saves unknown words to a local `smartwrite_vocab.json` file.
🎨 Chameleon UI:** The UI actively monitors your OS and changes its accent color to match your active application (e.g., Green for Notepad, Amber for Chrome, Blurple for Discord).
🖱️ Dynamic Expansion:** Click the widget to smoothly drop down and read longer paragraph corrections. 
 
---

🛠️ Installation

1. **Clone the repository:**
   git clone [https://github.com/YourUsername/SmartWrite-AI.git](https://github.com/YourUsername/SmartWrite-AI.git)
   cd SmartWrite-AI
Install the required dependencies:
SmartWrite relies heavily on standard Python libraries (tkinter, re, json, difflib, threading, ctypes). You only need to install the keyboard and window tracking modules:

Bash
pip install pynput pygetwindow

Run the application:
Bash
python smartwrite_ai.py

🎮 How to Use
Once the script is running, the SmartWrite widget will appear in the top right corner of your screen. You can drag it anywhere using the top title bar.

Hotkeys & Controls
F8 (Scan): Highlights your current sentence or paragraph, copies it to the AI brain, and scans it for errors.

Y (Apply Fix): If an error is found, pressing Y will execute a high-speed macro that deletes your incorrect text and pastes the AI's perfect correction.

I (Force Learn): Forces the AI to permanently learn the unique words or names in your sentence.

F9 (Boss Key): Instantly hides the widget off-screen. Press F9 again to return it to its exact previous coordinates.

🏗️ How it Works Under the Hood
SmartWrite bypasses the need for heavy machine-learning models (like TensorFlow) by using highly optimized, rule-based probability arrays and Regex tokenization.

Tokenization & Punctuation Protection: It uses a custom Regex tokenizer (r"[\w']+|[.,!?;]+|\s+") to separate words from exact whitespace and punctuation. This guarantees that your symbols and spacing are never destroyed during the spellcheck process.

Aggressive vs. Strict Guessing: If a typo is minor, the AI requires an 80% match confidence to change it. If a word is complete gibberish, it drops the strictness to 55% to aggressively attempt a rescue, preventing the "real-word error" trap.

Threaded Interception: The clipboard scanning and automated pasting mechanisms are pushed to background threads (threading.Thread) to ensure the Tkinter mainloop remains buttery smooth and responsive.