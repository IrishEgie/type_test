import tkinter as tk
from text_gen import TextGenerator
from timer import Timer
from statistics import Statistics
from config import CONFIG

class TypingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Test")
        self.root.geometry("1000x700")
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

        # Timer and stats header
        self.header_frame = tk.Frame(self.main_frame, bg=CONFIG["background_color"])
        self.header_frame.pack(fill="x", pady=(0, 30))

        # Timer display (left side)
        self.timer_frame = tk.Frame(self.header_frame, bg=CONFIG["background_color"])
        self.timer_frame.pack(side="left")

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
            text="60",
            font=("Arial", 36, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["correct_color"]
        )
        self.timer_display.pack()

        # Live stats (right side)
        self.live_stats_frame = tk.Frame(self.header_frame, bg=CONFIG["background_color"])
        self.live_stats_frame.pack(side="right")

        # WPM
        self.wpm_frame = tk.Frame(self.live_stats_frame, bg=CONFIG["background_color"])
        self.wpm_frame.pack(side="left", padx=(0, 30))

        self.wpm_label = tk.Label(
            self.wpm_frame,
            text="WPM",
            font=("Arial", 12, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["pending_color"]
        )
        self.wpm_label.pack()

        self.wpm_display = tk.Label(
            self.wpm_frame,
            text="0",
            font=("Arial", 28, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["correct_color"]
        )
        self.wpm_display.pack()

        # Accuracy
        self.accuracy_frame = tk.Frame(self.live_stats_frame, bg=CONFIG["background_color"])
        self.accuracy_frame.pack(side="left")

        self.accuracy_label = tk.Label(
            self.accuracy_frame,
            text="ACCURACY",
            font=("Arial", 12, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["pending_color"]
        )
        self.accuracy_label.pack()

        self.accuracy_display = tk.Label(
            self.accuracy_frame,
            text="100%",
            font=("Arial", 28, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["correct_color"]
        )
        self.accuracy_display.pack()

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
        
        self.results_title = tk.Label(
            self.results_frame,
            text="Test Results",
            font=("Arial", 24, "bold"),
            bg=CONFIG["background_color"],
            fg=CONFIG["correct_color"]
        )
        self.results_title.pack(pady=(0, 20))

        # Results stats in a grid
        self.results_stats_frame = tk.Frame(self.results_frame, bg=CONFIG["background_color"])
        self.results_stats_frame.pack(pady=20)

        # Restart button
        self.restart_button = tk.Button(
            self.main_frame,
            text="Restart Test (Enter)",
            command=self.reset_test,
            font=("Arial", 14, "bold"),
            bg=CONFIG["pending_color"],
            fg=CONFIG["background_color"],
            relief="flat",
            pady=10,
            padx=30,
            cursor="hand2"
        )
        self.restart_button.pack(pady=20)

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
            self.update_live_stats()

    def update_live_stats(self):
        """Update live WPM and accuracy during typing"""
        if not self.timer.running:
            return

        elapsed = self.timer.get_elapsed()
        if elapsed == 0:
            return

        # Calculate WPM (words per minute)
        words_typed = len(self.word_results)
        wpm = (words_typed / elapsed) * 60
        
        # Calculate accuracy
        total_chars = 0
        correct_chars = 0
        
        for word_result in self.word_results:
            for char, state in word_result:
                total_chars += 1
                if state == "correct":
                    correct_chars += 1
        
        # Include current word being typed
        if self.current_typed and self.current_word_index < len(self.words):
            current_word = self.words[self.current_word_index]
            for i, char in enumerate(self.current_typed):
                total_chars += 1
                if i < len(current_word) and char == current_word[i]:
                    correct_chars += 1

        accuracy = (correct_chars / total_chars * 100) if total_chars > 0 else 100

        # Update displays
        self.wpm_display.config(text=f"{int(wpm)}")
        self.accuracy_display.config(text=f"{int(accuracy)}%")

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
        """Show detailed test results"""
        self.update_display()
        
        # Calculate final statistics
        elapsed = self.timer.get_elapsed()
        total_chars = sum(len(result) for result in self.word_results)
        correct_chars = sum(1 for result in self.word_results for _, state in result if state == "correct")
        incorrect_chars = total_chars - correct_chars
        words_typed = len(self.word_results)
        
        # Calculate metrics
        wpm = (words_typed / elapsed * 60) if elapsed > 0 else 0
        accuracy = (correct_chars / total_chars * 100) if total_chars > 0 else 0
        cpm = (correct_chars / elapsed * 60) if elapsed > 0 else 0
        
        # Clear and setup results display
        for widget in self.results_stats_frame.winfo_children():
            widget.destroy()

        # Create stats grid
        stats = [
            ("WPM", f"{int(wpm)}", "Words Per Minute"),
            ("Accuracy", f"{int(accuracy)}%", "Correct Characters"),
            ("CPM", f"{int(cpm)}", "Correct Chars Per Min"),
            ("Time", f"{elapsed:.1f}s", "Total Time"),
            ("Characters", f"{total_chars}", "Total Typed"),
            ("Errors", f"{incorrect_chars}", "Incorrect Characters")
        ]

        for i, (label, value, description) in enumerate(stats):
            row = i // 3
            col = i % 3
            
            stat_frame = tk.Frame(self.results_stats_frame, bg=CONFIG["background_color"])
            stat_frame.grid(row=row, column=col, padx=30, pady=15)
            
            value_label = tk.Label(
                stat_frame,
                text=value,
                font=("Arial", 28, "bold"),
                bg=CONFIG["background_color"],
                fg=CONFIG["correct_color"]
            )
            value_label.pack()
            
            label_label = tk.Label(
                stat_frame,
                text=label,
                font=("Arial", 12, "bold"),
                bg=CONFIG["background_color"],
                fg=CONFIG["pending_color"]
            )
            label_label.pack()
            
            desc_label = tk.Label(
                stat_frame,
                text=description,
                font=("Arial", 9),
                bg=CONFIG["background_color"],
                fg=CONFIG["text_color"]
            )
            desc_label.pack()

        # Show results frame
        self.text_widget.pack_forget()
        self.results_frame.pack(expand=True, fill="both", pady=30)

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
        self.words = self.text_generator.generate_words(50)
        self.current_word_index = 0
        self.current_typed = ""
        self.word_results = []
        self.test_completed = False
        self.total_keystrokes = 0
        self.timer.reset()
        
        # Reset displays
        self.timer_display.config(text=str(CONFIG["timer_duration"]), fg=CONFIG["correct_color"])
        self.wpm_display.config(text="0")
        self.accuracy_display.config(text="100%")
        
        # Hide results and show text widget
        self.results_frame.pack_forget()
        self.text_widget.pack(expand=True, fill="both", pady=30)
        
        self.update_display()