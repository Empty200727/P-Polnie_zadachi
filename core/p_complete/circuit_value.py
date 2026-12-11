"""
Задача о значении схемы (Circuit Value Problem, CVP).

Дано: булева схема с заданными значениями входов.
Найти: значение выходного гейта.

Теорема Ладнера (1975): задача CVP P-полна. Работу любой машины Тьюринга
с полиномиальным временем можно записать в виде схемы полиномиального
размера, причём саму схему можно построить на логарифмической памяти.

Алгоритм: гейты вычисляются по порядку (порядок уже топологический),
поэтому время работы линейно по размеру схемы - O(n).
"""

from core.result import AlgorithmResult
from core.structures.circuit import GATE_INPUT, GATE_NOT, GATE_AND, GATE_OR, GATE_NOR, GATE_NAND


def compute_gate(gate_type, input_values):
    """Вычисляет значение одного гейта по значениям его входов."""
    if gate_type == GATE_NOT:
        return 1 - input_values[0]
    if gate_type == GATE_AND:
        if input_values[0] == 1 and input_values[1] == 1:
            return 1
        return 0
    if gate_type == GATE_OR:
        if input_values[0] == 1 or input_values[1] == 1:
            return 1
        return 0
    if gate_type == GATE_NOR:
        if input_values[0] == 1 or input_values[1] == 1:
            return 0
        return 1
    if gate_type == GATE_NAND:
        if input_values[0] == 1 and input_values[1] == 1:
            return 0
        return 1
    raise ValueError("Неизвестный тип гейта: " + gate_type)


def evaluate_circuit(circuit, record_steps=True):
    """Последовательно вычисляет все гейты схемы."""
    result = AlgorithmResult("Значение схемы (CVP)")
    values = []
    for i in range(circuit.get_size()):
        values.append(None)

    for gate in circuit.gates:
        if gate.gate_type == GATE_INPUT:
            values[gate.index] = gate.value
            result.add_operations(1)
            text = "Вход " + gate.name + " = " + str(gate.value)
        else:
            input_values = []
            input_texts = []
            for input_index in gate.inputs:
                input_values.append(values[input_index])
                input_texts.append(circuit.gates[input_index].name + "=" + str(values[input_index]))
            values[gate.index] = compute_gate(gate.gate_type, input_values)
            result.add_operations(1 + len(gate.inputs))
            text = gate.name + " = " + gate.gate_type + "(" + ", ".join(input_texts) + ") = " + str(values[gate.index])

        if record_steps:
            result.add_step(text, {"values": list(values), "current": gate.index})

    output_gate = circuit.gates[circuit.output]
    if record_steps:
        result.add_step("Ответ: значение выходного гейта " + output_gate.name + " равно " + str(values[circuit.output]),
                        {"values": list(values), "current": circuit.output})

    result.answer = values[circuit.output]
    result.details["values"] = values
    return result
