"""
Voice Command Assistant — Tkinter desktop app

macOS audio troubleshooting:
    /Users/ammar/miniconda3/bin/python -m pip install SpeechRecognition PyAudio pyttsx3

If PyAudio fails to install:
    brew install portaudio
    /Users/ammar/miniconda3/bin/python -m pip install PyAudio

This version can use macOS's built-in `say` command if pyttsx3 fails.
Run with:
    /Users/ammar/miniconda3/bin/python voice_command_assistant_macos_audio_fix.py

Run:
    python voice_command_assistant.py

Notes:
- Google speech recognition requires an internet connection.
- Manual commands work without a microphone.
- This version prints import/interpreter/TTS errors for troubleshooting.
"""

import datetime
import os
import platform
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from urllib.parse import quote_plus
import webbrowser

SR_IMPORT_ERROR = None

try:
    import speech_recognition as sr
    print("SpeechRecognition imported successfully")
except Exception as exc:
    sr = None
    SR_IMPORT_ERROR = repr(exc)
    print("SpeechRecognition import error:", SR_IMPORT_ERROR)

# Diagnostic information
print("\n========== SPEECH RECOGNITION DIAGNOSTICS ==========")
print("Python executable:", sys.executable)
print("SpeechRecognition module:", sr)
print("SpeechRecognition error:", SR_IMPORT_ERROR)

if sr is not None:
    print("SpeechRecognition version:", sr.__version__)
    print("SpeechRecognition location:", sr.__file__)

print("====================================================\n")

PYTTS_IMPORT_ERROR = None
try:
    import pyttsx3
    print("pyttsx3 imported successfully")
except Exception as exc:
    pyttsx3 = None
    PYTTS_IMPORT_ERROR = repr(exc)
    print("pyttsx3 import error:", PYTTS_IMPORT_ERROR)

print("Python running this app:", sys.executable)


class VoiceCommandAssistant:
    BG = "#f3f6fc"
    BLUE = "#173e9a"
    ACCENT = "#1769e0"

    def __init__(self, root):
        self.root = root
        self.root.title("Voice Command Assistant")
        self.root.geometry("1000x760")
        self.root.minsize(820, 650)
        self.root.configure(bg=self.BG)

        self.recognizer = sr.Recognizer() if sr else None
        self.engine = None
        self.tts_mode = None
        self.listening = False

        # Try pyttsx3 first. On macOS, fall back to the built-in `say` command.
        if pyttsx3 is not None:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 175)
                self.engine.setProperty("volume", 0.9)
                self.tts_mode = "pyttsx3"
                print("pyttsx3 initialized successfully")
            except Exception as exc:
                print("pyttsx3 initialization error:", repr(exc))

        if self.engine is None and platform.system() == "Darwin":
            if subprocess.run(
                ["which", "say"], capture_output=True, text=True
            ).returncode == 0:
                self.tts_mode = "mac_say"
                print("Using built-in macOS `say` for speech output.")

        if self.engine is None and self.tts_mode is None:
            print("No text-to-speech engine is available.")

        self._build_ui()
        self.add_history("Assistant", "Hello! Click Listen or type a command.")
        self.set_status("Ready")

    def _build_ui(self):
        header = tk.Frame(self.root, bg=self.BLUE, padx=18, pady=18)
        header.pack(fill="x")
        tk.Label(
            header, text="🎙  Voice Command Assistant",
            font=("Arial", 23, "bold"), fg="white", bg=self.BLUE
        ).pack()
        tk.Label(
            header, text="Control your computer with voice or text commands",
            font=("Arial", 11), fg="#e5edff", bg=self.BLUE
        ).pack(pady=(4, 0))

        buttons = tk.Frame(self.root, bg=self.BG, padx=16, pady=12)
        buttons.pack(fill="x")
        self.listen_btn = tk.Button(
            buttons, text="🎙  Listen", command=self.start_listening,
            bg="#172b4d", fg="black", activebackground="#087f5b",
            font=("Arial", 12, "bold"), relief="flat", padx=18, pady=10
        )
        self.listen_btn.pack(side="left", fill="x", expand=True, padx=4)
        tk.Button(
            buttons, text="🔊  Speak Text", command=self.speak_dialog,
            bg="#172b4d", fg="black", font=("Arial", 12, "bold"),
            relief="flat", padx=14, pady=10
        ).pack(side="left", fill="x", expand=True, padx=4)
        tk.Button(
            buttons, text="🗑  Clear History", command=self.clear_history,
            bg="#172b4d", fg="black", font=("Arial", 12, "bold"),
            relief="flat", padx=14, pady=10
        ).pack(side="left", fill="x", expand=True, padx=4)
        tk.Button(
            buttons, text="✕  Exit", command=self.root.destroy,
            bg="#172b4d", fg="black", font=("Arial", 12, "bold"),
            relief="flat", padx=14, pady=10
        ).pack(side="left", padx=4)

        command_frame = tk.Frame(self.root, bg=self.BG, padx=20)
        command_frame.pack(fill="x")
        tk.Label(
            command_frame, text="Or Type Command Manually:",
            font=("Arial", 11, "bold"), bg=self.BG, fg="#152238"
        ).pack(anchor="w", pady=(2, 7))

        row = tk.Frame(command_frame, bg=self.BG)
        row.pack(fill="x")
        self.command_entry = ttk.Entry(row, font=("Arial", 12))
        self.command_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.command_entry.bind("<Return>", lambda _event: self.run_typed_command())
        tk.Button(
            row, text="▶ Run Command", command=self.run_typed_command,
            bg=self.ACCENT, fg="black", font=("Arial", 11, "bold"),
            relief="flat", padx=18, pady=10
        ).pack(side="left")

        body = tk.Frame(self.root, bg=self.BG, padx=16, pady=14)
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg="white", highlightbackground="#dbe4f0", highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(
            left, text="💬  Command History", bg="black", fg="#dbe4f0",
            font=("Arial", 13, "bold"), anchor="w", padx=12, pady=10
        ).pack(fill="x")
        self.history = scrolledtext.ScrolledText(
            left, wrap="word", font=("Arial", 10), bg="white",
            relief="flat", padx=10, pady=6, state="disabled"
        )
        self.history.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.history.tag_config("assistant", foreground="#1556a8")
        self.history.tag_config("user", foreground="#16805d")

        right = tk.Frame(
            body, bg="white", width=250,
            highlightbackground="#dbe4f0", highlightthickness=1
        )
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Label(
            right, text="⬇  Assistant Status", bg="white", fg="#172b4d",
            font=("Arial", 13, "bold"), pady=10
        ).pack(fill="x")
        self.status_icon = tk.Label(right, text="🎙", font=("Arial", 58), fg=self.ACCENT, bg="white")
        self.status_icon.pack(pady=(35, 4))
        self.status_label = tk.Label(
            right, text="Ready", font=("Arial", 17, "bold"),
            fg=self.ACCENT, bg="white"
        )
        self.status_label.pack()
        self.status_detail = tk.Label(
            right, text="Type a command or press Listen.",
            wraplength=210, justify="center", font=("Arial", 10),
            bg="#edf4ff", fg="#344563", padx=12, pady=18
        )
        self.status_detail.pack(fill="x", padx=12, pady=24)

        examples = tk.Frame(
            self.root, bg="white", padx=12, pady=10,
            highlightbackground="#dbe4f0", highlightthickness=1
        )
        examples.pack(fill="x", padx=16, pady=(0, 14))
        tk.Label(
            examples, text="💡 Example Commands", bg="white", fg="#172b4d",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 8))
        cmds = [
            "Open YouTube", "Open Google", "Open Gmail", "Open Calculator",
            "Open Notepad", "Search Python tutorials", "What time is it?",
            "What is today's date?", "Open ChatGPT"
        ]
        grid_frame = tk.Frame(examples, bg="white")
        grid_frame.pack(fill="x")
        for i, cmd in enumerate(cmds):
            tk.Button(
                grid_frame, text=cmd, command=lambda c=cmd: self.execute_command(c),
                font=("Arial", 9), relief="groove", bg="#f8fafc",
                padx=8, pady=5
            ).grid(row=i // 5, column=i % 5, sticky="ew", padx=3, pady=3)
        for col in range(5):
            grid_frame.grid_columnconfigure(col, weight=1)

    def add_history(self, speaker, text):
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        tag = "assistant" if speaker == "Assistant" else "user"
        self.history.configure(state="normal")
        self.history.insert("end", f"[{stamp}] {speaker}: ", tag)
        self.history.insert("end", text + "\n\n")
        self.history.see("end")
        self.history.configure(state="disabled")

    def set_status(self, text, detail=None):
        self.status_label.configure(text=text)
        self.status_detail.configure(text=detail or text)
        self.status_icon.configure(
            text="⚠" if text.lower() in ("error", "not available") else "🎙"
        )

    def say(self, text):
        if self.tts_mode is None:
            print("Text-to-speech unavailable: no speech engine initialized.")
            return

        def worker():
            try:
                if self.tts_mode == "mac_say":
                    subprocess.run(["say", text], check=True)
                else:
                    self.engine.say(text)
                    self.engine.runAndWait()
            except Exception as exc:
                print("Text-to-speech runtime error:", repr(exc))

        threading.Thread(target=worker, daemon=True).start()

    def speak_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Speak Text")
        win.geometry("430x190")
        win.transient(self.root)
        tk.Label(
            win, text="Enter text for the assistant to speak:",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=14, pady=(14, 6))
        entry = ttk.Entry(win, font=("Arial", 11))
        entry.pack(fill="x", padx=14, ipady=6)
        entry.focus_set()

        def speak():
            text = entry.get().strip()
            if text:
                self.add_history("You", "Speak: " + text)
                if self.tts_mode:
                    self.say(text)
                    self.add_history("Assistant", "Speaking the requested text.")
                else:
                    messagebox.showwarning(
                        "Text-to-speech unavailable",
                        "No speech engine is available. Check the VS Code terminal.",
                        parent=win
                    )
            win.destroy()

        tk.Button(
            win, text="Speak", command=speak, bg=self.ACCENT, fg="white",
            relief="flat", padx=18, pady=6
        ).pack(pady=12)

    def clear_history(self):
        self.history.configure(state="normal")
        self.history.delete("1.0", "end")
        self.history.configure(state="disabled")
        self.add_history("Assistant", "History cleared.")

    def run_typed_command(self):
        command = self.command_entry.get().strip()
        if command:
            self.command_entry.delete(0, "end")
            self.execute_command(command)

    def start_listening(self):
        if self.listening:
            return
        if not sr:
            messagebox.showerror(
                "SpeechRecognition import failed",
                "SpeechRecognition could not be imported by this Python.\n"
                "Check the VS Code terminal for the interpreter and import error."
            )
            return
        if not self.recognizer:
            self.recognizer = sr.Recognizer()

        self.listening = True
        self.listen_btn.configure(state="disabled", text="Listening...")
        self.set_status("Listening...", "Please speak now. Listening times out after 10 seconds.")
        threading.Thread(target=self._listen_worker, daemon=True).start()

    def _listen_worker(self):
        result = None
        error = None
        try:
            # Microphone support needs PyAudio, even when SpeechRecognition imports.
            if not hasattr(sr, "Microphone"):
                raise RuntimeError(
                    "SpeechRecognition has no Microphone support. Install PyAudio "
                    "in this Python environment."
                )
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=10)
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=8)
            result = self.recognizer.recognize_google(audio)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            print("Speech recognition error:", repr(exc))
        self.root.after(0, lambda: self._finish_listening(result, error))

    def _finish_listening(self, result, error):
        self.listening = False
        self.listen_btn.configure(state="normal", text="🎙  Listen")
        if result:
            self.add_history("You", result)
            self.set_status("Command received", result)
            self.execute_command(result, already_logged=True)
        else:
            self.set_status("Not recognized", error or "Could not recognize speech.")
            self.add_history("Assistant", "I could not understand the voice command. Try again or type it.")
            if error:
                messagebox.showwarning(
                    "Voice recognition issue",
                    error + "\n\nCheck microphone permissions and PyAudio. "
                    "Google recognition also needs internet access."
                )

    def execute_command(self, raw_command, already_logged=False):
        command = raw_command.strip()
        if not command:
            return
        if not already_logged:
            self.add_history("You", command)
        c = command.lower().strip()
        response = "Sorry, I don't know that command yet."

        if any(x in c for x in ("what time", "current time", "tell me the time", "time is it")):
            response = "The time is " + datetime.datetime.now().strftime("%I:%M %p").lstrip("0") + "."
        elif any(x in c for x in ("today's date", "todays date", "what is the date", "current date", "what date")):
            response = "Today's date is " + datetime.datetime.now().strftime("%B %d, %Y") + "."
        elif c.startswith("search ") or c.startswith("google "):
            query = command.split(" ", 1)[1].strip()
            webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
            response = f"Searching Google for {query}."
        elif "youtube" in c and any(x in c for x in ("search", "find")):
            query = command.lower().split("youtube", 1)[-1].replace("for", "", 1).strip()
            if not query:
                query = command.split(" ", 1)[-1]
            webbrowser.open("https://www.youtube.com/results?search_query=" + quote_plus(query))
            response = f"Searching YouTube for {query}."
        elif "youtube" in c:
            webbrowser.open("https://www.youtube.com")
            response = "Opening YouTube."
        elif "google" in c and "search" not in c:
            webbrowser.open("https://www.google.com")
            response = "Opening Google."
        elif "gmail" in c:
            webbrowser.open("https://mail.google.com")
            response = "Opening Gmail."
        elif "chatgpt" in c:
            webbrowser.open("https://chatgpt.com")
            response = "Opening ChatGPT."
        elif "github" in c:
            webbrowser.open("https://github.com")
            response = "Opening GitHub."
        elif "calculator" in c:
            try:
                if platform.system() == "Windows":
                    subprocess.Popen(["calc.exe"])
                elif platform.system() == "Darwin":
                    subprocess.Popen(["open", "-a", "Calculator"])
                else:
                    subprocess.Popen(["gnome-calculator"])
                response = "Opening Calculator."
            except Exception as exc:
                print("Calculator launch error:", repr(exc))
                response = "I could not open Calculator on this computer."
        elif "notepad" in c or "text editor" in c:
            try:
                if platform.system() == "Windows":
                    subprocess.Popen(["notepad.exe"])
                elif platform.system() == "Darwin":
                    subprocess.Popen(["open", "-a", "TextEdit"])
                else:
                    subprocess.Popen(["gedit"])
                response = "Opening the text editor."
            except Exception as exc:
                print("Text editor launch error:", repr(exc))
                response = "I could not open the text editor."
        elif c.startswith("open website "):
            url = command[len("open website "):].strip()
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            webbrowser.open(url)
            response = "Opening " + url
        elif c.startswith("open "):
            site = c[5:].strip()
            known = {
                "youtube": "https://youtube.com",
                "google": "https://google.com",
                "gmail": "https://mail.google.com",
                "chatgpt": "https://chatgpt.com",
                "github": "https://github.com",
                "stackoverflow": "https://stackoverflow.com",
            }
            if site in known:
                webbrowser.open(known[site])
                response = "Opening " + site.title() + "."
            else:
                response = f"I don't have an app shortcut for {site}. Try 'open website example.com'."
        elif c.startswith("say "):
            response = command[4:]
            self.say(response)
        elif c in ("help", "show commands", "what can you do"):
            response = (
                "You can open websites, search Google, open Calculator or TextEdit, "
                "ask the time/date, or say 'say hello'."
            )

        self.add_history("Assistant", response)
        self.set_status("Done", response)
        self.say(response)


if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceCommandAssistant(root)
    root.mainloop()
