def load_word_list(file_path):
    try:
        with open(file_path, "r") as file:
            content = file.read().strip()
            # Split by whitespace to get individual words
            words = content.split()
            # Filter out empty strings and strip whitespace
            return [word.strip() for word in words if word.strip()]
    except FileNotFoundError:
        return ["sample", "words", "for", "testing", "typing", "speed", "and", "accuracy"]