"""Рисунки для страницы «Параллелизм»: схема, вычисляемая по тактам."""

from visualization.circuit_drawer import CircuitPicture, draw_circuit_picture
from visualization.graph_drawer import draw_legend
from visualization.charts import draw_level_profile
from core.parallel.parallel_simulator import get_level_widths


def draw_parallel_tact(axes, circuit, values, schedule, tact, processors, palette):
    """
    Состояние после такта tact (0 - ни один гейт ещё не вычислен).
    Гейты текущего такта выделены рамкой.
    """
    if circuit.get_size() > 70:
        draw_level_profile(axes, get_level_widths(circuit), processors, palette,
                           "Профиль уровней схемы (схема слишком велика для рисунка)")
        return

    computed = []
    for gate in circuit.gates:
        computed.append(gate.is_input())
    for i in range(tact):
        for gate_index in schedule[i]:
            computed[gate_index] = True

    picture = CircuitPicture(circuit)
    for gate in circuit.gates:
        if computed[gate.index]:
            picture.values[gate.index] = values[gate.index]
    if tact > 0:
        picture.highlighted = schedule[tact - 1]
        picture.title = "Такт " + str(tact) + " из " + str(len(schedule)) + ": одновременно вычислено гейтов - " + str(len(schedule[tact - 1]))
    else:
        picture.title = "Такт 0: известны только входы"
    picture.show_names = circuit.get_size() <= 20
    draw_circuit_picture(axes, picture, palette)
    draw_legend(axes, [(palette["warning"], "вычисляется в этом такте"), (palette["true"], "значение 1"),
                       (palette["false"], "значение 0"), (palette["node"], "ещё не вычислен")], palette)

