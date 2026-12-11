"""
Сведение CVP → монотонная CVP (метод «двух проводов», dual-rail).

Для каждого гейта g строятся два гейта монотонной схемы:
    g   - вычисляет значение g,
    ¬g  - вычисляет отрицание g.
Отрицания по законам де Моргана «спускаются» к входам:
    вход x = v :   x = v,              ¬x = 1 - v
    NOT a      :   g = ¬a,             ¬g = a          (новых гейтов нет)
    AND a b    :   g = a ∧ b,          ¬g = ¬a ∨ ¬b
    OR a b     :   g = a ∨ b,          ¬g = ¬a ∧ ¬b
    NOR a b    :   g = ¬a ∧ ¬b,        ¬g = a ∨ b
    NAND a b   :   g = ¬a ∨ ¬b,        ¬g = a ∧ b
Размер схемы увеличивается не более чем в 2 раза.
"""

from core.structures.circuit import Circuit, GATE_INPUT, GATE_NOT, GATE_AND, GATE_OR, GATE_NOR, GATE_NAND


def convert_to_monotone(circuit):
    """
    Возвращает словарь:
      circuit  - новая монотонная схема,
      positive - positive[i] = номер гейта, равного гейту i исходной схемы,
      negative - negative[i] = номер гейта, равного отрицанию гейта i,
      log      - описание преобразования каждого гейта.
    """
    monotone = Circuit()
    positive = []
    negative = []
    log = []

    for gate in circuit.gates:
        name = gate.name
        not_name = "¬" + name
        if gate.gate_type == GATE_INPUT:
            pos = monotone.add_input(name, gate.value)
            neg = monotone.add_input(not_name, 1 - gate.value)
            log.append(name + " = " + str(gate.value) + "  ⇒  " + name + " = " + str(gate.value) + ", " + not_name + " = " + str(1 - gate.value))
        else:
            a = gate.inputs[0]
            a_name = circuit.gates[a].name
            if gate.gate_type == GATE_NOT:
                pos = negative[a]
                neg = positive[a]
                log.append(name + " = ¬" + a_name + "  ⇒  провода меняются местами: " + name + " ≡ ¬" + a_name + ", " + not_name + " ≡ " + a_name)
            else:
                b = gate.inputs[1]
                b_name = circuit.gates[b].name
                if gate.gate_type == GATE_AND:
                    pos = monotone.add_gate(name, GATE_AND, [positive[a], positive[b]])
                    neg = monotone.add_gate(not_name, GATE_OR, [negative[a], negative[b]])
                    rule = name + " = " + a_name + " ∧ " + b_name + ", " + not_name + " = ¬" + a_name + " ∨ ¬" + b_name
                elif gate.gate_type == GATE_OR:
                    pos = monotone.add_gate(name, GATE_OR, [positive[a], positive[b]])
                    neg = monotone.add_gate(not_name, GATE_AND, [negative[a], negative[b]])
                    rule = name + " = " + a_name + " ∨ " + b_name + ", " + not_name + " = ¬" + a_name + " ∧ ¬" + b_name
                elif gate.gate_type == GATE_NOR:
                    pos = monotone.add_gate(name, GATE_AND, [negative[a], negative[b]])
                    neg = monotone.add_gate(not_name, GATE_OR, [positive[a], positive[b]])
                    rule = name + " = ¬" + a_name + " ∧ ¬" + b_name + ", " + not_name + " = " + a_name + " ∨ " + b_name
                elif gate.gate_type == GATE_NAND:
                    pos = monotone.add_gate(name, GATE_OR, [negative[a], negative[b]])
                    neg = monotone.add_gate(not_name, GATE_AND, [positive[a], positive[b]])
                    rule = name + " = ¬" + a_name + " ∨ ¬" + b_name + ", " + not_name + " = " + a_name + " ∧ " + b_name
                else:
                    raise ValueError("Неизвестный тип гейта: " + gate.gate_type)
                log.append(gate.gate_type + "(" + a_name + ", " + b_name + ")  ⇒  " + rule)
        positive.append(pos)
        negative.append(neg)

    monotone.set_output(positive[circuit.output])
    return {"circuit": monotone, "positive": positive, "negative": negative, "log": log}
