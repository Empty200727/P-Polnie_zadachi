"""
Рисование булевой схемы.

Гейты располагаются по уровням слева направо: входы - в первом столбце,
выход - в последнем. Цвет гейта показывает его значение:
зелёный - 1, красный - 0, серый - ещё не вычислен.
"""

from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from core.structures.circuit import GATE_SYMBOLS
from visualization.layouts import layered_layout
from visualization.axes_tools import set_equal_limits


class CircuitPicture:
    """Описание картинки схемы."""

    def __init__(self, circuit):
        self.circuit = circuit
        count = circuit.get_size()
        self.values = [None] * count          # значения гейтов (None - неизвестно)
        self.highlighted = []                 # гейты, выделенные рамкой
        self.highlight_color = None
        self.title = None
        self.show_names = True


def get_drawing_levels(circuit):
    """
    Столбцы (уровни) для рисования. Если входов много, каждый вход ставится
    рядом с первым гейтом, который его использует, - так провода короче.
    """
    levels = circuit.get_levels()
    input_count = 0
    for gate in circuit.gates:
        if gate.is_input():
            input_count = input_count + 1
    if input_count <= 6:
        return levels

    drawing_levels = list(levels)
    for gate in circuit.gates:
        if not gate.is_input():
            continue
        first_use = -1
        for other in circuit.gates:
            if gate.index in other.inputs:
                if first_use == -1 or levels[other.index] < first_use:
                    first_use = levels[other.index]
        if first_use > 1:
            drawing_levels[gate.index] = first_use - 1
    return drawing_levels


def is_vertical(circuit, levels):
    """Широкую и неглубокую схему (например, дерево) удобнее рисовать сверху вниз."""
    layer_count = 0
    for level in levels:
        if level + 1 > layer_count:
            layer_count = level + 1
    widths = [0] * layer_count
    for level in levels:
        widths[level] = widths[level] + 1
    max_width = 0
    for width in widths:
        if width > max_width:
            max_width = width
    return max_width > 2 * layer_count


def compute_circuit_positions(circuit, vertical):
    """Координаты гейтов: по горизонтали (слева направо) или по вертикали (сверху вниз)."""
    levels = get_drawing_levels(circuit)
    edges = []
    for gate in circuit.gates:
        for input_index in gate.inputs:
            edges.append((input_index, gate.index))
    positions = layered_layout(levels, edges, circuit.get_size())
    result = []
    for point in positions:
        if vertical:
            result.append((-point[1] * 1.25, -point[0] * 1.3))
        else:
            result.append((point[0] * 1.7, point[1] * 1.0))
    return result


def get_gate_fill(value, palette):
    if value == 1:
        return palette["true"]
    if value == 0:
        return palette["false"]
    return palette["node"]


def draw_circuit_picture(axes, picture, palette):
    circuit = picture.circuit
    vertical = is_vertical(circuit, get_drawing_levels(circuit))
    positions = compute_circuit_positions(circuit, vertical)
    count = circuit.get_size()
    if count <= 16:
        font_size = 9
        box_width = 0.95
        box_height = 0.62
    elif count <= 40:
        font_size = 7
        box_width = 0.9
        box_height = 0.55
    else:
        font_size = 5
        box_width = 0.8
        box_height = 0.5

    highlight_color = picture.highlight_color
    if highlight_color is None:
        highlight_color = palette["warning"]

    # Провода: от правого края входа к левому краю гейта
    # (при рисовании сверху вниз - от нижнего края к верхнему)
    for gate in circuit.gates:
        for input_index in gate.inputs:
            start = positions[input_index]
            end = positions[gate.index]
            if vertical:
                wire_start = (start[0], start[1] - box_height / 2)
                wire_end = (end[0], end[1] + box_height / 2)
            else:
                wire_start = (start[0] + box_width / 2, start[1])
                wire_end = (end[0] - box_width / 2, end[1])
            value = picture.values[input_index]
            if value == 1:
                color = palette["true"]
            elif value == 0:
                color = palette["false"]
            else:
                color = palette["edge"]
            arrow = FancyArrowPatch(wire_start, wire_end, arrowstyle="-|>", mutation_scale=10, color=color,
                                    linewidth=1.3, alpha=0.9, zorder=1)
            axes.add_patch(arrow)

    # Гейты
    for gate in circuit.gates:
        x = positions[gate.index][0]
        y = positions[gate.index][1]
        value = picture.values[gate.index]
        fill = get_gate_fill(value, palette)
        border = palette["node_border"]
        border_width = 1.2
        if gate.index in picture.highlighted:
            border = highlight_color
            border_width = 3.2
        if gate.index == circuit.output:
            border_width = max(border_width, 2.4)
            if gate.index not in picture.highlighted:
                border = palette["accent"]
        if gate.is_input():
            box_style = "round,pad=0.02,rounding_size=0.25"
        else:
            box_style = "round,pad=0.02,rounding_size=0.08"
        box = FancyBboxPatch((x - box_width / 2, y - box_height / 2), box_width, box_height,
                             boxstyle=box_style, facecolor=fill, edgecolor=border,
                             linewidth=border_width, zorder=3)
        axes.add_patch(box)

        if value is None:
            text_color = palette["node_text"]
        else:
            text_color = "#FFFFFF"
        if gate.is_input():
            main_text = gate.name
            sub_text = "= " + str(gate.value)
        else:
            main_text = GATE_SYMBOLS[gate.gate_type] + " " + gate.gate_type
            sub_text = gate.name
        if value is not None and not gate.is_input():
            sub_text = sub_text + " = " + str(value)
        if picture.show_names:
            axes.text(x, y + box_height * 0.13, main_text, ha="center", va="center", fontsize=font_size,
                      color=text_color, fontweight="bold", zorder=4)
            axes.text(x, y - box_height * 0.24, sub_text, ha="center", va="center",
                      fontsize=max(5, font_size - 2), color=text_color, zorder=4)
        else:
            axes.text(x, y, GATE_SYMBOLS[gate.gate_type], ha="center", va="center", fontsize=font_size,
                      color=text_color, fontweight="bold", zorder=4)

        if gate.index == circuit.output:
            if vertical:
                axes.text(x, y - box_height / 2 - 0.12, "выход", ha="center", va="top",
                          fontsize=max(6, font_size - 1), color=palette["accent"], fontweight="bold", zorder=4)
            else:
                axes.text(x + box_width / 2 + 0.12, y, "выход", ha="left", va="center",
                          fontsize=max(6, font_size - 1), color=palette["accent"], fontweight="bold", zorder=4)

    # Границы картинки
    min_x = 0.0
    max_x = 0.0
    min_y = 0.0
    max_y = 0.0
    for point in positions:
        min_x = min(min_x, point[0])
        max_x = max(max_x, point[0])
        min_y = min(min_y, point[1])
        max_y = max(max_y, point[1])
    axes.axis("off")
    if vertical:
        set_equal_limits(axes, min_x - box_width, max_x + box_width,
                         min_y - box_height * 1.6, max_y + box_height)
    else:
        set_equal_limits(axes, min_x - box_width, max_x + box_width + 0.7,
                         min_y - box_height * 1.4, max_y + box_height * 1.4)
    if picture.title is not None:
        axes.set_title(picture.title, color=palette["text"], fontsize=11, fontweight="bold", pad=8)
