import random
from utils import load_word_list

class TextGenerator:
    def __init__(self):
        self.words = load_word_list("data/words_easy.txt")

    def generate_words(self, count):
        return random.sample(self.words, min(count, len(self.words)))