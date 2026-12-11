"""
Сведение NOR-CVP → LFMIS (идея С. Кука, 1985).

Строится граф:
    вершина 0      - специальная вершина «истина» (T);
    вершина i + 1  - гейт i схемы (порядок вершин совпадает с порядком гейтов);
    ребро T - x    для каждого входа x со значением 0;
    рёбра g - a, g - b  для каждого гейта g = NOR(a, b).

Утверждение: гейт g имеет значение 1 ⇔ его вершина входит в LFMIS.
Жадный алгоритм рассматривает вершины по возрастанию номеров:
    - T добавляется первой (у неё нет предыдущих соседей);
    - вход со значением 0 соединён с T и не добавляется, вход 1 - добавляется;
    - гейт g добавляется ⇔ ни один из его входов не добавлен,
      т.е. ⇔ NOR(a, b) = 1, потому что все предыдущие соседи g - его входы.
"""

from core.structures.graph import Graph
from core.structures.circuit import GATE_INPUT, GATE_NOR


def reduce_nor_to_lfmis(circuit):
    """
    Возвращает словарь:
      graph          - неориентированный граф,
      labels         - подписи вершин (T и имена гейтов),
      output_vertex  - вершина выходного гейта,
      log            - описание добавленных рёбер.
    """
    if not circuit.uses_only_nor():
        raise ValueError("Сведение к LFMIS применяется к схеме только из гейтов NOR")

    graph = Graph(circuit.get_size() + 1, False)
    labels = ["T"]
    log = ["Вершина 0 = T (истина) - всегда входит в LFMIS"]
    for gate in circuit.gates:
        vertex = gate.index + 1
        labels.append(gate.name)
        if gate.gate_type == GATE_INPUT:
            if gate.value == 0:
                graph.add_edge(0, vertex)
                log.append("Вершина " + str(vertex) + " = " + gate.name + " (вход 0): ребро T - " + gate.name)
            else:
                log.append("Вершина " + str(vertex) + " = " + gate.name + " (вход 1): рёбер к предыдущим вершинам нет")
        elif gate.gate_type == GATE_NOR:
            first = gate.inputs[0] + 1
            second = gate.inputs[1] + 1
            graph.add_edge(vertex, first)
            text = "Вершина " + str(vertex) + " = " + gate.name + ": ребро к " + labels[first]
            if second != first:
                graph.add_edge(vertex, second)
                text = text + " и к " + labels[second]
            log.append(text)
    return {"graph": graph, "labels": labels, "output_vertex": circuit.output + 1, "log": log}
