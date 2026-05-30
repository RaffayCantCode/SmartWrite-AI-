import tkinter as tk
import time
import threading
import re
import os
import json
import difflib
import ctypes
import pygetwindow as gw
from pynput import keyboard
from pynput.keyboard import Key, Controller

class PremiumAI:
    def __init__(self):
        self.memory_file = "smartwrite_vocab.json"
        self.user_vocab = self.load_memory()
        
        # Base conversational vocabulary
        self.vocabulary = set([
            "i", "am", "are", "you", "is", "how", "what", "the", "weather", "today", 
            "working", "thing", "want", "to", "look", "at", "it", "good", "friend", 
            "happy", "text", "back", "please", "yeah", "sorry", "been", "awesome",
            "this", "that", "there", "their", "they're", "your", "you're", "too"
        ])
        self.vocabulary.update(self.user_vocab)
        
        # Pass 1: Strict Structural Grammar Map (Regex Patterns)
        self.grammar_map = {
            r"\bare i\b": "am I", r"\bi is\b": "I am", r"\byou am\b": "you are", 
            r"\byou is\b": "you are", r"\bhow is you\b": "how are you", 
            r"\bwhat is you\b": "what are you", r"\bhe are\b": "he is", 
            r"\bshe are\b": "she is", r"\bit are\b": "it is", r"\bthey is\b": "they are",
            r"\bwe was\b": "we were", r"\bhow are weather\b": "how is the weather", 
            r"\b(i)\b(?![a-zA-Z\'])": "I", # Capitalize standalone 'i'
            r"\byour welcome\b": "you're welcome", r"\byour doing\b": "you're doing",
            r"\bto much\b": "too much", r"\bto many\b": "too many",
            r"\bcould of\b": "could have", r"\bshould of\b": "should have",
            r"\balot\b": "a lot", r"\bim\b": "I'm", r"\bdont\b": "don't"
        }

    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, "r") as f: return json.load(f)
        return []

    def learn_word(self, word):
        clean_word = word.lower().strip()
        if clean_word and clean_word.isalpha() and clean_word not in self.user_vocab:
            self.user_vocab.append(clean_word)
            self.vocabulary.add(clean_word)
            with open(self.memory_file, "w") as f: json.dump(self.user_vocab, f)

    def auto_adapt(self, sentence):
        """Silently studies perfect sentences to learn the user's style."""
        words = re.findall(r'\w+', sentence.lower())
        new_learned = False
        for w in words:
            if w not in self.vocabulary and len(w) > 2 and w.isalpha():
                self.user_vocab.append(w)
                self.vocabulary.add(w)
                new_learned = True
        if new_learned:
            with open(self.memory_file, "w") as f: json.dump(self.user_vocab, f)

    def scan_and_fix(self, text):
        # 1. Stutter Catcher (e.g., "the the" -> "the")
        fixed = re.sub(r'\b(\w+)\s+\1\b', r'\1', text, flags=re.IGNORECASE)

        # 2. Grammar Pass: Structural repairs first
        for pattern, replacement in self.grammar_map.items():
            fixed = re.sub(pattern, replacement, fixed, flags=re.IGNORECASE)
        
        # 3. Tokenize perfectly to protect punctuation
        tokens = re.findall(r"[\w']+|[.,!?;]+|\s+", fixed)
        final_text = ""
        
        for token in tokens:
            if re.match(r"[\w']+", token):
                clean_word = token.lower()
                # Only try to spellcheck if the word is unknown
                if clean_word not in self.vocabulary:
                    match = difflib.get_close_matches(clean_word, self.vocabulary, n=1, cutoff=0.80)
                    if match:
                        best_match = match[0]
                        if token.istitle(): best_match = best_match.capitalize()
                        elif token.isupper(): best_match = best_match.upper()
                        final_text += best_match
                    else:
                        final_text += token # Too alien, leave it alone (probably a name)
                else:
                    final_text += token
            else:
                final_text += token 
                
        # 4. Auto-Capitalize Sentences
        def capitalize_match(match):
            return match.group(0).upper()
        final_text = re.sub(r'(^[a-z])|([.!?]\s+[a-z])', capitalize_match, final_text)
                
        return final_text if final_text != text else None


class SmartWriteUI:
    def __init__(self):
        self.ai = PremiumAI()
        self.keyboard_controller = Controller()
        self.pending_correction = None
        self.last_scanned_text = ""
        self.current_error_text = ""
        self.target_window = None 
        
        self.is_visible = True
        self.is_expanded = False 
        
        self.root = tk.Tk()
        self.root.title("SmartWrite AI")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#313244") 
        
        self.screen_width = self.root.winfo_screenwidth()
        self.current_x = self.screen_width - 270
        self.current_y = 30
        self.drag_x, self.drag_y = 0, 0
        
        self.root.geometry(f"250x70+{self.current_x}+{self.current_y}")
        
        # --- FOCUS-STEAL PREVENTION HACK (WS_EX_NOACTIVATE) ---
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style | 0x08000000)
        except Exception:
            pass
        
        self.main_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.main_frame.pack(fill="both", expand=True, padx=1, pady=1)
        
        self.title_bar = tk.Frame(self.main_frame, bg="#181825", height=22, cursor="fleur")
        self.title_bar.pack(fill="x")
        self.title_bar.pack_propagate(False)
        
        self.header = tk.Label(self.title_bar, text="🚀 SmartWrite", fg="#cba6f7", bg="#181825", font=("Segoe UI", 9, "bold"), cursor="fleur")
        self.header.pack(side="left", padx=8)
        
        self.close_btn = tk.Button(self.title_bar, text="✖", fg="#f38ba8", bg="#181825", bd=0, font=("Segoe UI", 8), cursor="hand2", command=self.exit_app)
        self.close_btn.pack(side="right", padx=5)
        
        self.title_bar.bind("<ButtonPress-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)
        self.header.bind("<ButtonPress-1>", self.start_move)
        self.header.bind("<B1-Motion>", self.do_move)
        
        self.status_label = tk.Label(self.main_frame, text="Ready (F8 Scan | F9 Hide)", fg="#a6e3a1", bg="#1e1e2e", font=("Segoe UI", 9), justify="left", wraplength=230)
        self.status_label.pack(anchor="nw", padx=10, pady=5)
        
        self.status_label.bind("<Button-1>", self.toggle_expand)
        
        threading.Thread(target=self.track_active_window, daemon=True).start()
        self.listener = keyboard.Listener(on_press=self.handle_keys)
        self.listener.start()

    def start_move(self, event):
        self.drag_x, self.drag_y = event.x, event.y

    def do_move(self, event):
        self.current_x = self.root.winfo_x() + (event.x - self.drag_x)
        self.current_y = self.root.winfo_y() + (event.y - self.drag_y)
        self.root.geometry(f"+{self.current_x}+{self.current_y}")

    def toggle_visibility(self):
        h = 160 if self.is_expanded else 70
        if self.is_visible:
            self.root.geometry(f"250x{h}+{self.screen_width + 1000}+0") 
            self.is_visible = False
        else:
            self.root.geometry(f"250x{h}+{self.current_x}+{self.current_y}") 
            self.is_visible = True

    def track_active_window(self):
        while True:
            try:
                window = gw.getActiveWindow()
                if window and window.title and "SmartWrite AI" not in window.title:
                    title = window.title.lower()
                    if "notepad" in title: color = "#a6e3a1"
                    elif "chrome" in title or "brave" in title: color = "#f9e2af"
                    elif "code" in title: color = "#89b4fa"
                    elif "discord" in title: color = "#cba6f7"
                    elif "word" in title: color = "#89dceb"
                    else: color = "#f38ba8"
                    self.root.after(0, lambda c=color: self.header.configure(fg=c))
            except Exception:
                pass
            time.sleep(0.5)

    def exit_app(self):
        self.root.destroy()
        os._exit(0)

    def toggle_expand(self, event):
        if self.current_error_text and len(self.current_error_text) >= 28:
            self.is_expanded = not self.is_expanded
            self.render_error_state()

    def render_error_state(self):
        preview = self.current_error_text.replace('\n', ' ')
        if self.is_expanded:
            self.root.geometry(f"250x160+{self.current_x}+{self.current_y}")
            self.status_label.configure(cursor="hand2", fg="#cdd6f4", text=f"💡 Fix: 'Y' | Learn: 'I'\n{preview}")
        else:
            self.root.geometry(f"250x70+{self.current_x}+{self.current_y}")
            display = preview if len(preview) < 28 else preview[:25] + "... (click)"
            cursor_style = "hand2" if len(preview) >= 28 else ""
            self.status_label.configure(cursor=cursor_style, fg="#cdd6f4", text=f"💡 Fix: 'Y' | Learn: 'I'\n{display}")

    def update_ui(self, state, text=""):
        if not self.is_visible: return 
        if state != "error":
            self.is_expanded = False
            self.root.geometry(f"250x70+{self.current_x}+{self.current_y}")
            self.status_label.configure(cursor="")
            
        if state == "idle":
            self.status_label.configure(fg="#a6e3a1", text="Ready (F8 Scan | F9 Hide)")
        elif state == "scanning":
            self.status_label.configure(text="✨ Scanning...", fg="#f9e2af")
        elif state == "error":
            self.is_expanded = False 
            self.current_error_text = text
            self.render_error_state()
        elif state == "correct":
            self.status_label.configure(text="Perfect grammar! ✅", fg="#a6e3a1")

    def trigger_scan(self):
        if not self.is_visible: return
        self.root.after(0, lambda: self.update_ui("scanning"))
        
        # Target Lock Failsafe
        try: self.target_window = gw.getActiveWindow()
        except: self.target_window = None

        try: old_clipboard = self.root.clipboard_get()
        except: old_clipboard = ""

        time.sleep(0.05)
        self.keyboard_controller.press(Key.ctrl)
        self.keyboard_controller.press('c')
        self.keyboard_controller.release('c')
        self.keyboard_controller.release(Key.ctrl)
        time.sleep(0.15)
        
        try: new_clipboard = self.root.clipboard_get()
        except: new_clipboard = ""

        if new_clipboard == old_clipboard or not new_clipboard.strip():
            self.keyboard_controller.press(Key.shift)
            self.keyboard_controller.press(Key.home)
            self.keyboard_controller.release(Key.home)
            self.keyboard_controller.release(Key.shift)
            time.sleep(0.1)
            self.keyboard_controller.press(Key.ctrl)
            self.keyboard_controller.press('c')
            self.keyboard_controller.release('c')
            self.keyboard_controller.release(Key.ctrl)
            time.sleep(0.15)
            try: captured_text = self.root.clipboard_get()
            except: 
                self.root.after(0, lambda: self.update_ui("idle"))
                return
        else:
            captured_text = new_clipboard
            
        if not captured_text.strip():
            self.root.after(0, lambda: self.update_ui("idle"))
            return
            
        self.last_scanned_text = captured_text
        correction = self.ai.scan_and_fix(captured_text)
        
        if correction: 
            self.root.bell()
            self.pending_correction = correction
            self.root.after(0, lambda: self.update_ui("error", self.pending_correction))
        else:
            # Ghost Learning
            threading.Thread(target=self.ai.auto_adapt, args=(captured_text,), daemon=True).start()
            self.pending_correction = None
            self.root.after(0, lambda: self.update_ui("correct"))
            self.root.after(1500, lambda: self.update_ui("idle"))

    def execute_paste_hack(self, payload_text):
        time.sleep(0.15) 
        
        if self.target_window:
            try:
                if gw.getActiveWindow() != self.target_window:
                    self.target_window.activate()
                    time.sleep(0.1)
            except Exception:
                pass
        
        self.root.clipboard_clear()
        self.root.clipboard_append(payload_text)
        self.keyboard_controller.press(Key.shift)
        self.keyboard_controller.press(Key.home)
        self.keyboard_controller.release(Key.home)
        self.keyboard_controller.release(Key.shift)
        time.sleep(0.05)
        self.keyboard_controller.press(Key.ctrl)
        self.keyboard_controller.press('v')
        self.keyboard_controller.release('v')
        self.keyboard_controller.release(Key.ctrl)

    def apply_fix_thread(self):
        if not self.pending_correction: return
        self.execute_paste_hack(self.pending_correction)
        self.pending_correction = None
        self.current_error_text = ""
        self.root.after(0, lambda: self.update_ui("idle"))

    def force_learn_thread(self):
        if not self.last_scanned_text: return
        words = re.findall(r'\w+', self.last_scanned_text.lower())
        for w in words: self.ai.learn_word(w)
        self.execute_paste_hack(self.last_scanned_text)
        self.pending_correction = None
        self.current_error_text = ""
        self.root.after(0, lambda: self.status_label.configure(text="🧠 Learned & Restored!"))
        self.root.after(1500, lambda: self.update_ui("idle"))

    def handle_keys(self, key):
        try:
            if key == keyboard.Key.f8:
                threading.Thread(target=self.trigger_scan, daemon=True).start()
            elif key == keyboard.Key.f9:
                self.root.after(0, self.toggle_visibility)
            elif hasattr(key, 'char') and key.char is not None:
                char = key.char.lower()
                if char == 'y' and self.pending_correction and self.is_visible:
                    threading.Thread(target=self.apply_fix_thread, daemon=True).start()
                elif char == 'i' and self.pending_correction and self.is_visible:
                    threading.Thread(target=self.force_learn_thread, daemon=True).start()
        except Exception:
            pass

    def run(self):
        print("SmartWrite Premium Engine Online. Press F8 to Scan!")
        self.root.mainloop()

if __name__ == "__main__":
    app = SmartWriteUI()
    app.run()