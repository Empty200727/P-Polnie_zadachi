"""
Рисунки шагов алгоритмов для P-полных задач:
CVP, HORN-SAT, LFMIS, лексикографический DFS, максимальный поток, CYK.
"""

from visualization.graph_drawer import GraphPicture, draw_graph_picture, draw_legend, find_edge_index, get_edge_pairs
from visualization.circuit_drawer import CircuitPicture, draw_circuit_picture
from visualization.horn_drawer import draw_horn_picture
from visualization.cyk_drawer import draw_cyk_table


def draw_cvp_step(axes, circuit, state, palette):
    picture = CircuitPicture(circuit)
    picture.values = state["values"]
    picture.highlighted = [state["current"]]
    draw_circuit_picture(axes, picture, palette)
    draw_legend(axes, [(palette["true"], "значение 1"), (palette["false"], "значение 0"),
                       (palette["node"], "ещё не вычислен")], palette)


def draw_horn_step(axes, formula, state, conflict_clause, palette):
    conflict = -1
    if conflict_clause >= 0 and conflict_clause in state["fired"]:
        conflict = conflict_clause
    draw_horn_picture(axes, formula, state["true_variables"], state["fired"], state["current"],
                      conflict, palette, None)


def draw_lfmis_step(axes, graph, positions, state, palette):
    edges = get_edge_pairs(graph)
    picture = GraphPicture(positions, edges, False)
    current = state["current"]
    for vertex in range(graph.vertex_count):
        if state["in_set"][vertex]:
            picture.node_colors[vertex] = palette["true"]
            picture.node_text_colors[vertex] = "#FFFFFF"
        elif vertex <= current:
            picture.node_colors[vertex] = palette["false"]
            picture.node_text_colors[vertex] = "#FFFFFF"
    picture.node_border_colors[current] = palette["warning"]
    blocker = state["blocked_by"][current]
    if blocker != -1:
        index = find_edge_index(edges, current, blocker, False)
        if index >= 0:
            picture.edge_colors[index] = palette["warning"]
            picture.edge_widths[index] = 3.6
    draw_graph_picture(axes, picture, palette)
    draw_legend(axes, [(palette["true"], "в множестве"), (palette["false"], "пропущена (есть выбранный сосед)"),
                       (palette["node"], "ещё не рассмотрена")], palette)


def draw_dfs_step(axes, graph, positions, state, palette):
    edges = get_edge_pairs(graph)
    picture = GraphPicture(positions, edges, graph.directed)
    order = state["order"]
    for i in range(len(order)):
        vertex = order[i]
        picture.node_colors[vertex] = palette["visited"]
        picture.node_text_colors[vertex] = "#FFFFFF"
        picture.node_sublabels[vertex] = "№" + str(i + 1)
    for vertex in state["stack"]:
        picture.node_border_colors[vertex] = palette["accent"]
    if state["current"] >= 0:
        picture.node_colors[state["current"]] = palette["warning"]
        picture.node_text_colors[state["current"]] = "#1B1E33"
    for edge in state["tree_edges"]:
        index = find_edge_index(edges, edge[0], edge[1], graph.directed)
        if index >= 0:
            picture.edge_colors[index] = palette["accent"]
            picture.edge_widths[index] = 3.0
    if state["new_edge"] is not None:
        index = find_edge_index(edges, state["new_edge"][0], state["new_edge"][1], graph.directed)
        if index >= 0:
            picture.edge_colors[index] = palette["warning"]
            picture.edge_widths[index] = 3.6
    draw_graph_picture(axes, picture, palette)

    stack_text = "Стек: " + " → ".join(to_strings(state["stack"]))
    if len(state["stack"]) == 0:
        stack_text = "Стек пуст"
    axes.text(0.99, 0.02, stack_text, ha="right", va="bottom", fontsize=9, color=palette["text"],
              transform=axes.transAxes,
              bbox=dict(boxstyle="round,pad=0.4", facecolor=palette["panel"], edgecolor=palette["grid"]))
    draw_legend(axes, [(palette["warning"], "текущая вершина"), (palette["visited"], "посещена (№ - порядок)"),
                       (palette["node"], "не посещена")], palette)


def draw_flow_step(axes, graph, positions, state, source, sink, palette):
    edges = get_edge_pairs(graph)
    picture = GraphPicture(positions, edges, True)
    flow = state["flow"]
    path = state["path"]
    reachable = state["reachable"]

    for i in range(len(graph.edges)):
        u = graph.edges[i][0]
        v = graph.edges[i][1]
        capacity = graph.edges[i][2]
        amount = max(0, flow[u][v])
        if amount > capacity:
            amount = capacity
        picture.edge_labels[i] = str(amount) + "/" + str(capacity)
        if amount == capacity and capacity > 0:
            picture.edge_colors[i] = palette["accent"]
            picture.edge_widths[i] = 2.6
        elif amount > 0:
            picture.edge_colors[i] = palette["visited"]
            picture.edge_widths[i] = 2.0
        if reachable is not None and reachable[u] and not reachable[v]:
            picture.edge_colors[i] = palette["false"]
            picture.edge_styles[i] = "dashed"
            picture.edge_widths[i] = 2.8

    for i in range(len(path) - 1):
        index = find_edge_index(edges, path[i], path[i + 1], True)
        if index >= 0:
            picture.edge_colors[index] = palette["warning"]
            picture.edge_widths[index] = 3.8
        else:
            # Путь проходит по обратной дуге остаточной сети
            index = find_edge_index(edges, path[i + 1], path[i], True)
            if index >= 0:
                picture.edge_colors[index] = palette["warning"]
                picture.edge_styles[index] = "dashed"

    for vertex in range(graph.vertex_count):
        if reachable is not None and reachable[vertex]:
            picture.node_colors[vertex] = palette["accent_soft"]
    picture.node_labels[source] = "s"
    picture.node_colors[source] = palette["true"]
    picture.node_text_colors[source] = "#FFFFFF"
    picture.node_labels[sink] = "t"
    picture.node_colors[sink] = palette["false"]
    picture.node_text_colors[sink] = "#FFFFFF"
    for vertex in range(graph.vertex_count):
        if vertex != source and vertex != sink:
            picture.node_sublabels[vertex] = None

    draw_graph_picture(axes, picture, palette)
    axes.text(0.99, 0.02, "Поток = " + str(state["total"]), ha="right", va="bottom", fontsize=11,
              fontweight="bold", color=palette["accent"], transform=axes.transAxes,
              bbox=dict(boxstyle="round,pad=0.4", facecolor=palette["panel"], edgecolor=palette["grid"]))
    if reachable is None:
        legend = [(palette["warning"], "увеличивающий путь"), (palette["accent"], "дуга насыщена"),
                  (palette["visited"], "по дуге идёт поток")]
    else:
        legend = [(palette["accent_soft"], "достижимы из s"), (palette["false"], "дуги минимального разреза")]
    draw_legend(axes, legend, palette)


def draw_cyk_step(axes, grammar, word, state, palette):
    draw_cyk_table(axes, word, state["table"], state["current"], grammar.start_symbol, palette)


def to_strings(values):
    texts = []
    for value in values:
        texts.append(str(value))
    return texts
