"""
Рисунки шагов алгоритмов для задач класса P:
Дейкстра, Краскал и 2-SAT.
"""

from core.p_class.dijkstra import distance_to_text
from core.p_class.two_sat import node_label
from visualization.graph_drawer import GraphPicture, draw_graph_picture, draw_legend, find_edge_index, get_edge_pairs
from visualization.layouts import circle_layout


def draw_dijkstra_step(axes, graph, positions, state, palette):
    edges = get_edge_pairs(graph)
    picture = GraphPicture(positions, edges, graph.directed)
    for i in range(len(graph.edges)):
        picture.edge_labels[i] = str(graph.edges[i][2])

    for vertex in range(graph.vertex_count):
        picture.node_sublabels[vertex] = "d=" + distance_to_text(state["distances"][vertex])
        if state["visited"][vertex]:
            picture.node_colors[vertex] = palette["visited"]
            picture.node_text_colors[vertex] = "#FFFFFF"
        if vertex == state["current"]:
            picture.node_colors[vertex] = palette["warning"]
            picture.node_text_colors[vertex] = "#1B1E33"

    # Рёбра дерева кратчайших путей
    previous = state["previous"]
    for vertex in range(graph.vertex_count):
        if previous[vertex] != -1:
            index = find_edge_index(edges, previous[vertex], vertex, graph.directed)
            if index >= 0:
                picture.edge_colors[index] = palette["accent"]
                picture.edge_widths[index] = 3.0
    # Рёбра, по которым только что улучшилось расстояние
    for vertex in state["relaxed"]:
        index = find_edge_index(edges, state["current"], vertex, graph.directed)
        if index >= 0:
            picture.edge_colors[index] = palette["warning"]
            picture.edge_widths[index] = 3.4

    draw_graph_picture(axes, picture, palette)
    draw_legend(axes, [(palette["warning"], "текущая вершина"), (palette["visited"], "расстояние найдено"),
                       (palette["node"], "ещё не обработана")], palette)


def draw_kruskal_step(axes, graph, positions, state, palette):
    edges = get_edge_pairs(graph)
    picture = GraphPicture(positions, edges, False)
    for i in range(len(graph.edges)):
        picture.edge_labels[i] = str(graph.edges[i][2])
        picture.edge_colors[i] = palette["edge"]

    in_tree = [False] * graph.vertex_count
    for edge in state["tree"]:
        index = find_edge_index(edges, edge[0], edge[1], False)
        picture.edge_colors[index] = palette["true"]
        picture.edge_widths[index] = 3.4
        in_tree[edge[0]] = True
        in_tree[edge[1]] = True
    for edge in state["rejected"]:
        index = find_edge_index(edges, edge[0], edge[1], False)
        picture.edge_colors[index] = palette["false"]
        picture.edge_styles[index] = "dashed"
    if state["current"] is not None:
        edge = state["current"]
        index = find_edge_index(edges, edge[0], edge[1], False)
        picture.edge_widths[index] = 4.2
        picture.node_border_colors[edge[0]] = palette["warning"]
        picture.node_border_colors[edge[1]] = palette["warning"]

    for vertex in range(graph.vertex_count):
        if in_tree[vertex]:
            picture.node_colors[vertex] = palette["true"]
            picture.node_text_colors[vertex] = "#FFFFFF"

    draw_graph_picture(axes, picture, palette)
    draw_legend(axes, [(palette["true"], "ребро в дереве"), (palette["false"], "отброшено (цикл)"),
                       (palette["warning"], "текущее ребро")], palette)


def get_two_sat_positions(variable_count):
    """Литералы x₁..xₙ на одной половине окружности, ¬x₁..¬xₙ - напротив."""
    circle = circle_layout(2 * variable_count)
    positions = []
    for node in range(2 * variable_count):
        variable = node // 2
        if node % 2 == 0:
            positions.append(circle[variable])
        else:
            positions.append(circle[variable + variable_count])
    return positions


def draw_two_sat_step(axes, formula, state, palette):
    variable_count = formula.get_variable_count()
    node_count = 2 * variable_count
    positions = get_two_sat_positions(variable_count)
    picture = GraphPicture(positions, state["arcs"], True)
    for node in range(node_count):
        picture.node_labels[node] = node_label(formula, node)

    component = state["component"]
    colors = palette["components"]
    if component is not None:
        for node in range(node_count):
            picture.node_colors[node] = colors[component[node] % len(colors)]
            picture.node_text_colors[node] = "#FFFFFF"
            picture.node_sublabels[node] = "К" + str(component[node])

    legend = [(palette["node"], "литерал")]
    if state["phase"] == "components":
        legend = [(colors[0], "цвет = компонента сильной связности")]
    if state["phase"] == "answer":
        if state["conflict"] == -1:
            assignment = state["assignment"]
            for node in range(node_count):
                variable = node // 2
                literal_true = (assignment[variable] == 1 and node % 2 == 0) or (assignment[variable] == 0 and node % 2 == 1)
                if literal_true:
                    picture.node_colors[node] = palette["true"]
                else:
                    picture.node_colors[node] = palette["false"]
            legend = [(palette["true"], "литерал истинен"), (palette["false"], "литерал ложен")]
        else:
            positive = 2 * (state["conflict"] - 1)
            picture.node_border_colors[positive] = palette["warning"]
            picture.node_border_colors[positive + 1] = palette["warning"]
            legend = [(palette["warning"], "x и ¬x в одной компоненте")]

    draw_graph_picture(axes, picture, palette)
    draw_legend(axes, legend, palette)
