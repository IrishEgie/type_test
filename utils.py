def load_word_list(file_path):
    try:
        with open(file_path, "r") as file:
            return [word.strip() for word in file.readlines() if word.strip()]
    except FileNotFoundError:
        return ["sample", "words", "for", "testing", "typing", "speed", "and", "accuracy"]