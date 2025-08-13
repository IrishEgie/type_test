class Statistics:
    def __init__(self):
        pass

    def calculate_wpm(self, words_typed, elapsed_time):
        """Calculate Words Per Minute"""
        if elapsed_time == 0:
            return 0
        return (words_typed / elapsed_time) * 60

    def calculate_cpm(self, correct_chars, elapsed_time):
        """Calculate Correct Characters Per Minute"""
        if elapsed_time == 0:
            return 0
        return (correct_chars / elapsed_time) * 60

    def calculate_accuracy(self, correct_chars, total_chars):
        """Calculate accuracy percentage"""
        if total_chars == 0:
            return 100
        return (correct_chars / total_chars) * 100

    def calculate_error_rate(self, incorrect_chars, total_chars):
        """Calculate error rate percentage"""
        if total_chars == 0:
            return 0
        return (incorrect_chars / total_chars) * 100

    def analyze_word_results(self, word_results):
        """Analyze word results and return comprehensive statistics"""
        total_chars = 0
        correct_chars = 0
        incorrect_chars = 0
        
        for word_result in word_results:
            for char, state in word_result:
                total_chars += 1
                if state == "correct":
                    correct_chars += 1
                else:
                    incorrect_chars += 1
        
        return {
            'total_chars': total_chars,
            'correct_chars': correct_chars,
            'incorrect_chars': incorrect_chars,
            'accuracy': self.calculate_accuracy(correct_chars, total_chars),
            'error_rate': self.calculate_error_rate(incorrect_chars, total_chars)
        }