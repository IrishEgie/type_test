import tkinter as tk
from text_gen import TextGenerator
from config import CONFIG

class TypingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Test")
        self.root.geometry("800x400")  # Responsive size
        self.text_generator = TextGenerator()
        self.current_word_index = 0
        self.setup_ui()
        self.bind_events()
        self.reset_test()

    def setup_ui(self):
        # Main frame for centering content
        self.main_frame = tk.Frame(self.root, bg=CONFIG["background_color"])
        self.main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Text display for words
        self.text_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 16),
            bg=CONFIG["background_color"],
            fg=CONFIG["text_color"],
            wraplength=700,
            justify="center"
        )
        self.text_label.pack(pady=20)

        # Input field
        self.input_entry = tk.Entry(
            self.main_frame,
            font=("Helvetica", 14),
            width=30,
            bg=CONFIG["entry_bg_color"],
            fg=CONFIG["text_color"],
            insertbackground=CONFIG["text_color"]
        )
        self.input_entry.pack(pady=10)

    def bind_events(self):
        self.input_entry.bind("<KeyRelease>", self.handle_input)
        self.root.bind("<Return>", lambda event: self.reset_test())

    def handle_input(self, event):
        # Ignore non-character keys like Shift
        if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R"):
            return

        current_input = self.input_entry.get().strip()
        current_word = self.words[self.current_word_index]

        if event.keysym == "space":
            if current_input == current_word:
                self.current_word_index += 1
                self.input_entry.delete(0, tk.END)
                if self.current_word_index >= len(self.words):
                    self.reset_test()
                else:
                    self.update_display()
            else:
                self.input_entry.config(fg="red")
        else:
            # Highlight correct/incorrect input
            self.input_entry.config(fg="red" if current_input != current_word[:len(current_input)] else CONFIG["text_color"])

    def update_display(self):
        # Highlight current word in the text display
        display_text = ""
        for i, word in enumerate(self.words):
            if i == self.current_word_index:
                display_text += f"[{word}] "
            else:
                display_text += f"{word} "
        self.text_label.config(text=display_text.strip())

    def reset_test(self):
        self.words = self.text_generator.generate_words(10)  # Generate 10 words
        self.current_word_index = 0
        self.input_entry.delete(0, tk.END)
        self.input_entry.config(fg=CONFIG["text_color"])
        self.update_display()