"""
Булева схема (Boolean circuit) - вход задачи CVP.

Схема задаётся последовательностью гейтов. Каждый гейт может ссылаться
только на гейты, объявленные выше, поэтому порядок строк уже является
топологическим порядком схемы.

Текстовый формат:
    x1 = 1              входной гейт со значением 1
    x2 = 0              входной гейт со значением 0
    g1 = AND x1 x2      гейт И
    g2 = OR g1 x1       гейт ИЛИ
    g3 = NOT g2         гейт НЕ
    g4 = NOR g1 g3      гейт ИЛИ-НЕ
    g5 = NAND g1 g3     гейт И-НЕ
    output = g4         выходной гейт (по умолчанию - последний)
"""

from core.text_format import clean_lines

GATE_INPUT = "INPUT"
GATE_NOT = "NOT"
GATE_AND = "AND"
GATE_OR = "OR"
GATE_NOR = "NOR"
GATE_NAND = "NAND"

# Типы гейтов с двумя входами
BINARY_GATES = [GATE_AND, GATE_OR, GATE_NOR, GATE_NAND]
# Монотонные гейты (без отрицания)
MONOTONE_GATES = [GATE_AND, GATE_OR]

# Обозначения гейтов на рисунках
GATE_SYMBOLS = {
    GATE_INPUT: "",
    GATE_NOT: "¬",
    GATE_AND: "∧",
    GATE_OR: "∨",
    GATE_NOR: "↓",
    GATE_NAND: "↑",
}


class Gate:
    """Один гейт схемы."""

    def __init__(self, index, name, gate_type, inputs, value):
        self.index = index          # номер гейта в схеме
        self.name = name            # имя гейта (x1, g5, ...)
        self.gate_type = gate_type  # тип: INPUT, NOT, AND, OR, NOR, NAND
        self.inputs = inputs        # список номеров гейтов-входов
        self.value = value          # значение входного гейта (0/1), для остальных - None

    def is_input(self):
        return self.gate_type == GATE_INPUT


class Circuit:
    """Булева схема из гейтов, упорядоченных топологически."""

    def __init__(self):
        self.gates = []
        self.output = -1
        self.name_to_index = {}

    def add_input(self, name, value):
        """Добавляет входной гейт с константой 0 или 1. Возвращает его номер."""
        if value != 0 and value != 1:
            raise ValueError("Значение входа " + name + " должно быть 0 или 1")
        return self.add_gate_object(name, GATE_INPUT, [], value)

    def add_gate(self, name, gate_type, inputs):
        """Добавляет логический гейт. inputs - номера ранее добавленных гейтов."""
        if gate_type == GATE_NOT:
            if len(inputs) != 1:
                raise ValueError("Гейт NOT (" + name + ") должен иметь ровно один вход")
        elif gate_type in BINARY_GATES:
            if len(inputs) != 2:
                raise ValueError("Гейт " + gate_type + " (" + name + ") должен иметь ровно два входа")
        else:
            raise ValueError("Неизвестный тип гейта: " + gate_type)
        for input_index in inputs:
            if input_index < 0 or input_index >= len(self.gates):
                raise ValueError("Гейт " + name + " ссылается на несуществующий гейт")
        return self.add_gate_object(name, gate_type, inputs, None)

    def add_gate_object(self, name, gate_type, inputs, value):
        index = len(self.gates)
        if name is None or name == "":
            name = "g" + str(index)
        if name in self.name_to_index:
            raise ValueError("Имя гейта '" + name + "' уже используется")
        gate = Gate(index, name, gate_type, inputs, value)
        self.gates.append(gate)
        self.name_to_index[name] = index
        # По умолчанию выходом считается последний добавленный гейт
        self.output = index
        return index

    def set_output(self, index):
        if index < 0 or index >= len(self.gates):
            raise ValueError("Неверный номер выходного гейта")
        self.output = index

    def get_size(self):
        return len(self.gates)

    def get_gate_by_name(self, name):
        if name not in self.name_to_index:
            raise ValueError("Гейт '" + name + "' не объявлен выше")
        return self.gates[self.name_to_index[name]]

    def get_levels(self):
        """
        Уровень гейта: входы имеют уровень 0, остальные - 1 + максимальный
        уровень входов. Гейты одного уровня можно вычислять параллельно.
        """
        levels = []
        for gate in self.gates:
            if gate.is_input():
                levels.append(0)
            else:
                max_level = 0
                for input_index in gate.inputs:
                    if levels[input_index] > max_level:
                        max_level = levels[input_index]
                levels.append(max_level + 1)
        return levels

    def get_depth(self):
        """Глубина схемы - длина самого длинного пути от входа к выходу."""
        levels = self.get_levels()
        depth = 0
        for level in levels:
            if level > depth:
                depth = level
        return depth

    def count_logic_gates(self):
        """Число гейтов, которые нужно вычислить (все, кроме входов)."""
        count = 0
        for gate in self.gates:
            if not gate.is_input():
                count = count + 1
        return count

    def is_monotone(self):
        """Схема монотонна, если в ней только гейты AND и OR."""
        for gate in self.gates:
            if not gate.is_input() and gate.gate_type not in MONOTONE_GATES:
                return False
        return True

    def uses_only_nor(self):
        for gate in self.gates:
            if not gate.is_input() and gate.gate_type != GATE_NOR:
                return False
        return True


def parse_circuit(text):
    """Создаёт схему по тексту (формат описан в начале модуля)."""
    lines = clean_lines(text)
    circuit = Circuit()
    output_name = None

    for line in lines:
        if "=" not in line:
            raise ValueError("Строка должна иметь вид 'имя = ...': " + line)
        parts = line.split("=", 1)
        name = parts[0].strip()
        right_tokens = parts[1].split()
        if name == "" or len(right_tokens) == 0:
            raise ValueError("Неполная строка: " + line)
        if " " in name:
            raise ValueError("Имя гейта не должно содержать пробелов: " + line)

        if name.lower() == "output":
            output_name = right_tokens[0]
            continue

        first = right_tokens[0].upper()
        if len(right_tokens) == 1 and (first == "0" or first == "1"):
            circuit.add_input(name, int(first))
        else:
            gate_type = first
            input_indexes = []
            for token in right_tokens[1:]:
                input_gate = circuit.get_gate_by_name(token)
                input_indexes.append(input_gate.index)
            circuit.add_gate(name, gate_type, input_indexes)

    if circuit.get_size() == 0:
        raise ValueError("Схема пуста")
    if output_name is not None:
        circuit.set_output(circuit.get_gate_by_name(output_name).index)
    return circuit


def circuit_to_text(circuit):
    """Переводит схему в текстовый формат."""
    lines = []
    for gate in circuit.gates:
        if gate.is_input():
            lines.append(gate.name + " = " + str(gate.value))
        else:
            line = gate.name + " = " + gate.gate_type
            for input_index in gate.inputs:
                line = line + " " + circuit.gates[input_index].name
            lines.append(line)
    if circuit.output != circuit.get_size() - 1:
        lines.append("output = " + circuit.gates[circuit.output].name)
    return "\n".join(lines)
