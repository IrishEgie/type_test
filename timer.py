import time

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

    def get_elapsed(self):
        if self.running:
            return time.time() - self.start_time
        return self.elapsed

    def get_remaining(self):
        """Get remaining time in seconds"""
        if self.running:
            elapsed = self.get_elapsed()
            return max(0, self.duration - elapsed)
        return self.duration

    def update(self):
        if self.running:
            elapsed = self.get_elapsed()
            remaining = self.duration - elapsed
            
            # Update timer display
            if hasattr(self.app, 'update_timer_display'):
                self.app.update_timer_display(remaining)
            
            # Update live stats
            if hasattr(self.app, 'update_live_stats'):
                self.app.update_live_stats()
            
            if remaining <= 0:
                # Time's up!
                self.app.complete_test()
            else:
                # Continue updating every 100ms
                self.app.root.after(100, self.update)