import tkinter as tk
from text_gen import TextGenerator
from timer import Timer
from statistics import Statistics
from config import CONFIG

class TypingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Test")
        self.root.geometry("900x650")
        self.root.config(bg=CONFIG["background_color"])
        self.text_generator = TextGenerator()
        self.timer = Timer(self, CONFIG["timer_duration"])
        self.stats = Statistics()
        self.current_word_index = 0
        self.current_typed = ''
        self.word_results = []
        self.test_completed = False
        self.total_keystrokes = 0
        self.setup_ui()
        self.setup_tags()
        self.bind_events()
        self.reset_test()
        self.root.focus_set()

    def setup_ui(self):
        self.main_frame = tk.Frame(self.root, bg=CONFIG["background_color"])
        self.main_frame.pack(expand=True, fill="both", padx=50, pady=30)

        # Timer display at top
        self.timer_frame = tk.Frame(self.main_frame, bg=CONFIG["background_color"])
        self.timer_frame.pack(pady=(0, 40))

        self.timer_label = tk.Label(
            self.timer_frame,
            text="TIME",
            font=("Arial", 12, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["pending_color"]
        )
        self.timer_label.pack()

        self.timer_display = tk.Label(
            self.timer_frame,
            text="30",
            font=("Arial", 48, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["correct_color"]
        )
        self.timer_display.pack()

        # Text widget for typing
        self.text_widget = tk.Text(
            self.main_frame,
            font=("Arial", 24),
            bg=CONFIG["background_color"],
            fg=CONFIG["text_color"],
            wrap="word",
            borderwidth=0,
            relief="flat",
            height=8,
            width=50,
            spacing1=10,
            spacing3=10,
            state="disabled",
            cursor="arrow"
        )
        self.text_widget.pack(expand=True, fill="both", pady=30)

        # Results frame (hidden initially)
        self.results_frame = tk.Frame(self.main_frame, bg=CONFIG["background_color"])
        
        # Results stats
        self.results_stats_frame = tk.Frame(self.results_frame, bg=CONFIG["background_color"])
        self.results_stats_frame.pack(expand=True, fill="both")

        # Restart button (initially hidden)
        self.restart_button = tk.Button(
            self.main_frame,
            text="restart",
            command=self.reset_test,
            font=("Arial", 16),
            bg=CONFIG["pending_color"],
            fg=CONFIG["background_color"],
            relief="flat",
            pady=10,
            padx=40,
            cursor="hand2"
        )

    def setup_tags(self):
        self.text_widget.tag_config("correct", foreground=CONFIG["correct_color"])
        self.text_widget.tag_config("incorrect", foreground=CONFIG["incorrect_color"])
        self.text_widget.tag_config("pending", foreground=CONFIG["pending_color"])
        self.text_widget.tag_config("caret", underline=True)

    def bind_events(self):
        self.root.bind("<Key>", self.handle_key)
        self.root.bind("<Return>", lambda event: self.reset_test() if self.test_completed else None)

    def handle_key(self, event):
        if self.test_completed:
            return

        self.total_keystrokes += 1

        if event.keysym == "BackSpace":
            if self.current_typed:
                self.current_typed = self.current_typed[:-1]
                self.update_display()
        elif event.keysym == "space" and self.current_typed:
            self.advance_word()
            if not self.test_completed and not self.timer.running:
                self.timer.start()
        elif event.char and ord(event.char) >= 32:
            self.current_typed += event.char
            self.update_display()
            if not self.timer.running:
                self.timer.start()

    def advance_word(self):
        if self.test_completed:
            return
            
        if self.current_word_index >= len(self.words):
            return

        word = self.words[self.current_word_index]
        typed = self.current_typed
        result = []
        
        for j in range(max(len(word), len(typed))):
            if j < len(typed) and j < len(word):
                state = "correct" if typed[j] == word[j] else "incorrect"
                result.append((typed[j], state))
            elif j < len(word):
                result.append((word[j], "incorrect"))
            elif j < len(typed):
                result.append((typed[j], "incorrect"))
        
        self.word_results.append(result)
        self.current_word_index += 1
        self.current_typed = ""
        
        if self.current_word_index >= len(self.words):
            self.complete_test()
        else:
            self.update_display()

    def update_timer_display(self, remaining_time):
        """Update the countdown timer display"""
        self.timer_display.config(text=f"{int(remaining_time)}")
        
        # Change color when time is running low
        if remaining_time <= 10:
            self.timer_display.config(fg=CONFIG["incorrect_color"])
        else:
            self.timer_display.config(fg=CONFIG["correct_color"])

    def complete_test(self):
        self.test_completed = True
        self.timer.stop()
        self.show_results()

    def show_results(self):
        """Show final test results in Monkeytype style"""
        print("DEBUG: show_results() called")  # Debug print
        
        # Calculate statistics
        elapsed = self.timer.get_elapsed()
        total_chars = sum(len(result) for result in self.word_results)
        correct_chars = sum(1 for result in self.word_results for _, state in result if state == "correct")
        incorrect_chars = total_chars - correct_chars
        words_typed = len(self.word_results)
        
        print(f"DEBUG: elapsed={elapsed}, words_typed={words_typed}, total_chars={total_chars}")  # Debug
        
        # Calculate metrics
        wpm = int((words_typed / elapsed * 60)) if elapsed > 0 else 0
        accuracy = int((correct_chars / total_chars * 100)) if total_chars > 0 else 100
        
        # Calculate consistency (simplified version)
        consistency = max(0, min(100, accuracy - (incorrect_chars * 2)))
        
        print(f"DEBUG: wpm={wpm}, accuracy={accuracy}, consistency={consistency}")  # Debug
        
        # Clear results frame
        for widget in self.results_stats_frame.winfo_children():
            widget.destroy()

        # Create Monkeytype-style results layout
        # Row 1: WPM and Accuracy
        row1_frame = tk.Frame(self.results_stats_frame, bg=CONFIG["background_color"])
        row1_frame.pack(pady=20)

        # WPM
        wpm_frame = tk.Frame(row1_frame, bg=CONFIG["background_color"])
        wpm_frame.pack(side="left", padx=60)
        
        tk.Label(wpm_frame, text="wpm", font=("Arial", 14), 
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(wpm_frame, text=str(wpm), font=("Arial", 48, "bold"),
                bg=CONFIG["background_color"], fg=CONFIG["correct_color"]).pack()

        # Accuracy
        acc_frame = tk.Frame(row1_frame, bg=CONFIG["background_color"])
        acc_frame.pack(side="left", padx=60)
        
        tk.Label(acc_frame, text="acc", font=("Arial", 14),
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(acc_frame, text=f"{accuracy}%", font=("Arial", 48, "bold"),
                bg=CONFIG["background_color"], fg=CONFIG["correct_color"]).pack()

        # Row 2: Test Type and Time
        row2_frame = tk.Frame(self.results_stats_frame, bg=CONFIG["background_color"])
        row2_frame.pack(pady=20)

        # Test Type
        test_type_frame = tk.Frame(row2_frame, bg=CONFIG["background_color"])
        test_type_frame.pack(side="left", padx=60)
        
        tk.Label(test_type_frame, text="test type", font=("Arial", 14),
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(test_type_frame, text=f"time {CONFIG['timer_duration']} english", font=("Arial", 16),
                bg=CONFIG["background_color"], fg=CONFIG["text_color"]).pack()

        # Time
        time_frame = tk.Frame(row2_frame, bg=CONFIG["background_color"])
        time_frame.pack(side="left", padx=60)
        
        tk.Label(time_frame, text="time", font=("Arial", 14),
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(time_frame, text=f"{CONFIG['timer_duration']}s", font=("Arial", 16),
                bg=CONFIG["background_color"], fg=CONFIG["text_color"]).pack()

        # Row 3: Consistency and Characters
        row3_frame = tk.Frame(self.results_stats_frame, bg=CONFIG["background_color"])
        row3_frame.pack(pady=20)

        # Consistency
        consistency_frame = tk.Frame(row3_frame, bg=CONFIG["background_color"])
        consistency_frame.pack(side="left", padx=60)
        
        tk.Label(consistency_frame, text="consistency", font=("Arial", 14),
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(consistency_frame, text=f"{consistency}%", font=("Arial", 16),
                bg=CONFIG["background_color"], fg=CONFIG["text_color"]).pack()

        # Characters
        chars_frame = tk.Frame(row3_frame, bg=CONFIG["background_color"])
        chars_frame.pack(side="left", padx=60)
        
        tk.Label(chars_frame, text="characters", font=("Arial", 14),
                bg=CONFIG["background_color"], fg=CONFIG["pending_color"]).pack()
        tk.Label(chars_frame, text=f"{correct_chars}/{incorrect_chars}/0/0", font=("Arial", 16),
                bg=CONFIG["background_color"], fg=CONFIG["text_color"]).pack()

        print("DEBUG: About to hide timer and show results")  # Debug
        
        # Hide timer and text widget, show results
        self.timer_frame.pack_forget()
        self.text_widget.pack_forget()
        self.results_frame.pack(expand=True, fill="both")
        self.restart_button.pack(pady=30)
        
        print("DEBUG: Results should now be visible")  # Debug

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

    def reset_test(self):
        """Reset everything for a new test"""
        print("DEBUG: reset_test() called")  # Debug
        
        self.words = self.text_generator.generate_words(50)
        self.current_word_index = 0
        self.current_typed = ""
        self.word_results = []
        self.test_completed = False
        self.total_keystrokes = 0
        self.timer.reset()
        
        # Reset timer display
        self.timer_display.config(text=str(CONFIG["timer_duration"]), fg=CONFIG["correct_color"])
        
        # Hide results and restart button, show typing interface
        self.results_frame.pack_forget()
        self.restart_button.pack_forget()
        self.timer_frame.pack(pady=(0, 40))
        self.text_widget.pack(expand=True, fill="both", pady=30)
        
        self.update_display()