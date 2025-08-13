import time
import tkinter as tk

class Timer:
    def __init__(self, app, duration):
        self.app = app
        self.duration = duration  # Duration in seconds
        self.start_time = None
        self.running = False
        self.elapsed = 0.0

    def start(self):
        if not self.running:
            self.start_time = time.time()
            self.running = True
            self.update()

    def stop(self):
        if self.running:
            self.elapsed = self.get_elapsed()
            self.running = False

    def reset(self):
        self.start_time = None
        self.running = False
        self.elapsed = 0.0
        self.app.update_display()  # Update UI to reflect reset timer

    def get_elapsed(self):
        if self.running:
            return time.time() - self.start_time
        return self.elapsed

    def update(self):
        if self.running:
            elapsed = self.get_elapsed()
            if elapsed >= self.duration:
                self.app.complete_test()
            else:
                self.app.update_display()
                self.app.root.after(100, self.update)  # Update every 100ms