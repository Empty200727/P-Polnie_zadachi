"""
Сведение CVP → NOR-CVP: замена всех гейтов на гейты ИЛИ-НЕ (NOR).

NOR - функционально полный базис:
    ¬a      = NOR(a, a)
    a ∨ b   = NOR(NOR(a, b), NOR(a, b))
    a ∧ b   = NOR(NOR(a, a), NOR(b, b))
    a ↑ b   = ¬(a ∧ b)
Каждый гейт заменяется подсхемой постоянного размера (не больше 4 гейтов).
"""

from core.structures.circuit import Circuit, GATE_INPUT, GATE_NOT, GATE_AND, GATE_OR, GATE_NOR, GATE_NAND


def add_and_of_nors(nor_circuit, name, a, b):
    """
    Добавляет гейты NOR(a, a) = ¬a и NOR(b, b) = ¬b - первую часть
    подсхемы для a ∧ b. Возвращает пару их номеров.
    """
    not_a = nor_circuit.add_gate(name + ".1", GATE_NOR, [a, a])
    not_b = nor_circuit.add_gate(name + ".2", GATE_NOR, [b, b])
    return not_a, not_b


def convert_to_nor(circuit):
    """
    Возвращает словарь:
      circuit  - схема только из входов и гейтов NOR,
      mapping  - mapping[i] = номер гейта новой схемы, равного гейту i,
      log      - описание замены каждого гейта.
    """
    nor_circuit = Circuit()
    mapping = []
    log = []
    for gate in circuit.gates:
        name = gate.name
        if gate.gate_type == GATE_INPUT:
            new_index = nor_circuit.add_input(name, gate.value)
            log.append(name + " = " + str(gate.value) + "  ⇒  вход без изменений")
        elif gate.gate_type == GATE_NOT:
            a = mapping[gate.inputs[0]]
            new_index = nor_circuit.add_gate(name, GATE_NOR, [a, a])
            log.append(name + " = NOT  ⇒  NOR(a, a): 1 гейт")
        elif gate.gate_type == GATE_NOR:
            a = mapping[gate.inputs[0]]
            b = mapping[gate.inputs[1]]
            new_index = nor_circuit.add_gate(name, GATE_NOR, [a, b])
            log.append(name + " = NOR  ⇒  без изменений: 1 гейт")
        elif gate.gate_type == GATE_OR:
            a = mapping[gate.inputs[0]]
            b = mapping[gate.inputs[1]]
            middle = nor_circuit.add_gate(name + ".1", GATE_NOR, [a, b])
            new_index = nor_circuit.add_gate(name, GATE_NOR, [middle, middle])
            log.append(name + " = OR  ⇒  NOR(NOR(a,b), NOR(a,b)): 2 гейта")
        elif gate.gate_type == GATE_AND:
            a = mapping[gate.inputs[0]]
            b = mapping[gate.inputs[1]]
            pair = add_and_of_nors(nor_circuit, name, a, b)
            new_index = nor_circuit.add_gate(name, GATE_NOR, [pair[0], pair[1]])
            log.append(name + " = AND  ⇒  NOR(NOR(a,a), NOR(b,b)): 3 гейта")
        elif gate.gate_type == GATE_NAND:
            a = mapping[gate.inputs[0]]
            b = mapping[gate.inputs[1]]
            pair = add_and_of_nors(nor_circuit, name, a, b)
            and_index = nor_circuit.add_gate(name + ".3", GATE_NOR, [pair[0], pair[1]])
            new_index = nor_circuit.add_gate(name, GATE_NOR, [and_index, and_index])
            log.append(name + " = NAND  ⇒  ¬(a ∧ b) через NOR: 4 гейта")
        else:
            raise ValueError("Неизвестный тип гейта: " + gate.gate_type)
        mapping.append(new_index)

    nor_circuit.set_output(mapping[circuit.output])
    return {"circuit": nor_circuit, "mapping": mapping, "log": log}
