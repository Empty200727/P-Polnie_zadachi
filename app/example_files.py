"""
Работа с файлами примеров из папки examples.

Первая строка файла вида '# Название' используется как название примера
в выпадающем списке.
"""

import os

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES_FOLDER = os.path.join(PROJECT_FOLDER, "examples")


def read_text_file(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def write_text_file(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)


def get_example_title(path):
    """Название примера - первая строка-комментарий файла или имя файла."""
    text = read_text_file(path)
    first_line = text.split("\n")[0].strip()
    if first_line.startswith("#"):
        return first_line[1:].strip()
    return os.path.basename(path)


def list_examples(subfolder):
    """Список пар (название, путь) для файлов из examples/subfolder."""
    folder = os.path.join(EXAMPLES_FOLDER, subfolder)
    examples = []
    if not os.path.isdir(folder):
        return examples
    file_names = sorted(os.listdir(folder))
    for file_name in file_names:
        if file_name.endswith(".txt"):
            path = os.path.join(folder, file_name)
            examples.append((get_example_title(path), path))
    return examples


def get_examples_folder(subfolder):
    return os.path.join(EXAMPLES_FOLDER, subfolder)
