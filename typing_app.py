import tkinter as tk
from text_gen import TextGenerator
from timer import Timer
from config import CONFIG

class TypingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Test")
        self.root.geometry("800x600")
        self.root.config(bg=CONFIG["background_color"])
        self.text_generator = TextGenerator()
        self.timer = Timer(self, CONFIG["timer_duration"])
        self.current_word_index = 0
        self.current_typed = ''
        self.word_results = []  # List of list of (char, state) for previous words
        self.test_completed = False
        self.setup_ui()
        self.setup_tags()
        self.bind_events()
        self.reset_test()
        self.root.focus_set()

    def setup_ui(self):
        self.main_frame = tk.Frame(self.root, bg=CONFIG["background_color"])
        self.main_frame.pack(expand=True, fill="both", padx=50, pady=50)

        self.status_label = tk.Label(
            self.main_frame,
            text="Start typing...",
            font=("Arial", 12),
            bg=CONFIG["background_color"],
            fg=CONFIG["text_color"]
        )
        self.status_label.pack(pady=(0, 20))

        self.text_widget = tk.Text(
            self.main_frame,
            font=("Arial", 24),
            bg=CONFIG["background_color"],
            fg=CONFIG["text_color"],
            wrap="word",
            borderwidth=0,
            relief="flat",
            height=10,
            width=50,
            spacing1=5,
            spacing3=5,
            state="disabled"
        )
        self.text_widget.pack(expand=True, fill="both")

        self.restart_button = tk.Button(
            self.main_frame,
            text="Restart Test (Enter)",
            command=self.reset_test,
            font=("Arial", 12),
            bg=CONFIG.get("button_color", "#444444"),
            fg=CONFIG["text_color"],
            relief="flat",
            pady=5
        )
        self.restart_button.pack(pady=(20, 0))

    def setup_tags(self):
        self.text_widget.tag_config("correct", foreground=CONFIG["correct_color"])
        self.text_widget.tag_config("incorrect", foreground=CONFIG["incorrect_color"])
        self.text_widget.tag_config("pending", foreground=CONFIG["pending_color"])
        self.text_widget.tag_config("caret", underline=True)

    def bind_events(self):
        self.root.bind("<Key>", self.handle_key)
        self.root.bind("<Return>", lambda event: self.reset_test())

    def handle_key(self, event):
        if self.test_completed:
            return

        if event.keysym == "BackSpace":
            if self.current_typed:
                self.current_typed = self.current_typed[:-1]
                self.update_display()
        elif event.keysym == "space" and self.current_typed:  # Prevent advancing on empty input
            self.advance_word()
            if not self.test_completed:
                self.timer.start()  # Start timer on first space
        elif event.char and ord(event.char) >= 32:  # Printable characters excluding space
            self.current_typed += event.char
            self.update_display()
            if not self.timer.running:
                self.timer.start()  # Start timer on first keypress

    def advance_word(self):
        if self.test_completed:
            return
            
        # Make sure we have a valid word to process
        if self.current_word_index >= len(self.words):
            print(f"DEBUG: Trying to advance beyond available words. Index: {self.current_word_index}, Total words: {len(self.words)}")
            return

        # Process the current word
        word = self.words[self.current_word_index]
        typed = self.current_typed
        result = []
        
        print(f"DEBUG: Processing word {self.current_word_index + 1}/{len(self.words)}: '{word}' vs typed: '{typed}'")
        
        for j in range(max(len(word), len(typed))):
            if j < len(typed) and j < len(word):
                state = "correct" if typed[j] == word[j] else "incorrect"
                result.append((typed[j], state))
            elif j < len(word):
                result.append((word[j], "incorrect"))
            elif j < len(typed):
                result.append((typed[j], "incorrect"))
        
        # Store the result
        self.word_results.append(result)
        
        # Move to next word
        self.current_word_index += 1
        self.current_typed = ""
        
        print(f"DEBUG: After processing - current_word_index: {self.current_word_index}, total_words: {len(self.words)}")
        
        # Check if we've completed all words
        if self.current_word_index >= len(self.words):
            print("DEBUG: Test completed!")
            self.complete_test()
        else:
            self.update_display()

    def complete_test(self):
        self.test_completed = True
        self.timer.stop()
        self.show_completion()

    def show_completion(self):
        self.update_display()
        total_chars = sum(len(result) for result in self.word_results)
        correct_chars = sum(1 for result in self.word_results for _, state in result if state == "correct")
        accuracy = (correct_chars / total_chars * 100) if total_chars > 0 else 0
        self.status_label.config(
            text=f"Test Complete! Accuracy: {accuracy:.1f}% | Time: {self.timer.get_elapsed():.1f}s | Press Enter to restart"
        )

    def update_display(self):
        self.text_widget.config(state="normal")
        self.text_widget.delete("1.0", tk.END)

        for i in range(len(self.words)):
            if i < len(self.word_results):
                for char, state in self.word_results[i]:
                    self.text_widget.insert(tk.END, char, state)
            elif i == self.current_word_index and not self.test_completed:
                word = self.words[i]
                typed = self.current_typed
                for j in range(len(typed)):
                    state = "correct" if j < len(word) and typed[j] == word[j] else "incorrect"
                    self.text_widget.insert(tk.END, typed[j], state)
                for j in range(len(typed), len(word)):
                    tags = "pending"
                    if j == len(typed):
                        tags = ("pending", "caret")
                    self.text_widget.insert(tk.END, word[j], tags)
            else:
                for char in self.words[i]:
                    self.text_widget.insert(tk.END, char, "pending")
            if i < len(self.words) - 1:
                self.text_widget.insert(tk.END, " ")

        self.text_widget.config(state="disabled")
        
        # Update status with debug info
        if not self.test_completed:
            words_completed = len(self.word_results)
            total_words = len(self.words)
            elapsed = self.timer.get_elapsed()
            print(f"DEBUG: Status update - completed: {words_completed}, total: {total_words}")
            self.status_label.config(text=f"Progress: {words_completed}/{total_words} words | Time: {elapsed:.1f}s")

    def reset_test(self):
        print("DEBUG: Resetting test...")
        self.words = self.text_generator.generate_words(50)
        print(f"DEBUG: Generated {len(self.words)} words: {self.words[:10]}...")  # Show first 10 words
        self.current_word_index = 0
        self.current_typed = ""
        self.word_results = []
        self.test_completed = False
        self.timer.reset()
        self.status_label.config(text="Start typing...")
        self.update_display()