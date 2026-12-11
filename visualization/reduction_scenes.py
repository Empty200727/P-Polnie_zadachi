"""
Рисунки для страницы сведений: исходная схема, преобразованная схема
и итоговая задача (хорновская формула или граф LFMIS).
"""

from visualization.circuit_drawer import CircuitPicture, draw_circuit_picture
from visualization.horn_drawer import draw_horn_picture
from visualization.graph_drawer import GraphPicture, draw_graph_picture, draw_legend, get_edge_pairs
from visualization.layouts import layered_layout


def draw_evaluated_circuit(axes, circuit, values, highlighted, title, palette):
    """Схема с уже вычисленными значениями всех гейтов."""
    picture = CircuitPicture(circuit)
    picture.values = values
    picture.highlighted = highlighted
    picture.title = title
    draw_circuit_picture(axes, picture, palette)
    draw_legend(axes, [(palette["true"], "значение 1"), (palette["false"], "значение 0")], palette)


def draw_horn_result(axes, formula, horn_result, title, palette):
    """Хорновская формула после работы алгоритма пометок."""
    draw_horn_picture(axes, formula, horn_result.details["model"], horn_result.details["fired"], -1,
                      horn_result.details["conflict_clause"], palette, title)


def draw_lfmis_reduction(axes, nor_circuit, lfmis_data, lfmis_result, title, palette):
    """
    Граф, построенный по NOR-схеме. Вершины расположены как гейты схемы,
    поэтому видно соответствие «гейт = 1 ⇔ вершина в LFMIS».
    """
    graph = lfmis_data["graph"]
    levels = nor_circuit.get_levels()
    layer_of = [0]
    for level in levels:
        layer_of.append(level + 1)
    edges = get_edge_pairs(graph)
    layout = layered_layout(layer_of, edges, graph.vertex_count)
    positions = []
    for point in layout:
        positions.append((point[0] * 1.3, point[1] * 1.15))

    picture = GraphPicture(positions, edges, False)
    picture.node_radius = 0.34
    in_set = lfmis_result.details["in_set"]
    for vertex in range(graph.vertex_count):
        if in_set[vertex]:
            picture.node_colors[vertex] = palette["true"]
        else:
            picture.node_colors[vertex] = palette["false"]
        picture.node_text_colors[vertex] = "#FFFFFF"
        if graph.vertex_count <= 24:
            picture.node_sublabels[vertex] = lfmis_data["labels"][vertex]
    picture.node_border_colors[lfmis_data["output_vertex"]] = palette["warning"]
    draw_graph_picture(axes, picture, palette)
    axes.set_title(title, color=palette["text"], fontsize=11, fontweight="bold", pad=8)
    draw_legend(axes, [(palette["true"], "в LFMIS (гейт = 1)"), (palette["false"], "не в LFMIS (гейт = 0)"),
                       (palette["warning"], "вершина выхода (рамка)")], palette)
