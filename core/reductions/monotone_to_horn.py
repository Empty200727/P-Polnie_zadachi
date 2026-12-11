"""
Сведение монотонная CVP → HORN-SAT.

Каждому гейту соответствует переменная с тем же именем:
    вход x = 1  :  факт        → x
    вход x = 0  :  дизъюнктов нет
    g = a ∧ b   :  правило     a ∧ b → g
    g = a ∨ b   :  два правила a → g,  b → g

Утверждение: переменная g выводится алгоритмом пометок (входит в
минимальную модель) тогда и только тогда, когда значение гейта g равно 1.
Доказывается индукцией по номеру гейта.

Чтобы получить именно задачу HORN-SAT (выполнимость), добавляется цель
out → 0. Тогда формула НЕвыполнима  ⇔  значение схемы равно 1.
"""

from core.structures.horn_formula import HornFormula
from core.structures.circuit import GATE_INPUT, GATE_AND, GATE_OR


def reduce_monotone_to_horn(circuit):
    """
    Возвращает словарь:
      formula          - хорновская формула (с целью out → 0),
      output_variable  - переменная выходного гейта,
      log              - описание дизъюнктов для каждого гейта.
    """
    if not circuit.is_monotone():
        raise ValueError("Сведение к HORN-SAT применяется к монотонной схеме (только AND и OR)")

    formula = HornFormula()
    log = []
    for gate in circuit.gates:
        if gate.gate_type == GATE_INPUT:
            if gate.value == 1:
                clause = formula.add_clause([], gate.name)
                log.append(gate.name + " = 1  ⇒  факт  " + clause.to_implication_text())
            else:
                log.append(gate.name + " = 0  ⇒  дизъюнктов нет")
        elif gate.gate_type == GATE_AND:
            a = circuit.gates[gate.inputs[0]].name
            b = circuit.gates[gate.inputs[1]].name
            clause = formula.add_clause([a, b], gate.name)
            log.append(gate.name + " = " + a + " ∧ " + b + "  ⇒  " + clause.to_implication_text())
        elif gate.gate_type == GATE_OR:
            a = circuit.gates[gate.inputs[0]].name
            b = circuit.gates[gate.inputs[1]].name
            first = formula.add_clause([a], gate.name)
            second = formula.add_clause([b], gate.name)
            log.append(gate.name + " = " + a + " ∨ " + b + "  ⇒  " + first.to_implication_text() + ",  " + second.to_implication_text())
        else:
            raise ValueError("Неожиданный тип гейта: " + gate.gate_type)
        formula.add_variable(gate.name)

    output_variable = circuit.gates[circuit.output].name
    goal = formula.add_clause([output_variable], None)
    log.append("Цель  " + goal.to_implication_text() + "  (формула невыполнима ⇔ выход = 1)")
    return {"formula": formula, "output_variable": output_variable, "log": log}
