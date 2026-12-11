"""
Вспомогательные функции для разбора текстового ввода.

Во всех текстовых форматах проекта:
  - строки, начинающиеся с '#', считаются комментариями;
  - пустые строки пропускаются;
  - строки вида 'ключ = значение' задают параметры задачи
    (например, 'start = 0' или 'word = baaba').
"""


def clean_lines(text):
    """Удаляет комментарии и пустые строки. Возвращает список строк."""
    result = []
    for raw_line in text.split("\n"):
        line = raw_line
        comment_position = line.find("#")
        if comment_position >= 0:
            line = line[:comment_position]
        line = line.strip()
        if line != "":
            result.append(line)
    return result


def split_parameters(lines):
    """
    Делит строки на строки данных и параметры вида 'ключ = значение'.
    Возвращает пару (строки_данных, словарь_параметров).
    """
    data_lines = []
    parameters = {}
    for line in lines:
        if "=" in line and "->" not in line:
            parts = line.split("=", 1)
            key = parts[0].strip().lower()
            value = parts[1].strip()
            parameters[key] = value
        else:
            data_lines.append(line)
    return data_lines, parameters


def get_int_parameter(parameters, key, default_value):
    """Возвращает целочисленный параметр или значение по умолчанию."""
    if key not in parameters:
        return default_value
    value = parameters[key]
    try:
        return int(value)
    except ValueError:
        raise ValueError("Параметр '" + key + "' должен быть целым числом, а получено: " + value)


def get_bool_parameter(parameters, key, default_value):
    """Возвращает логический параметр (yes/no, да/нет, 1/0, true/false)."""
    if key not in parameters:
        return default_value
    value = parameters[key].lower()
    if value == "yes" or value == "да" or value == "1" or value == "true":
        return True
    if value == "no" or value == "нет" or value == "0" or value == "false":
        return False
    raise ValueError("Параметр '" + key + "' должен быть yes или no, а получено: " + value)


def parse_int(token, line):
    """Переводит строку в целое число с понятным сообщением об ошибке."""
    try:
        return int(token)
    except ValueError:
        raise ValueError("Ожидалось целое число, а получено '" + token + "' в строке: " + line)
