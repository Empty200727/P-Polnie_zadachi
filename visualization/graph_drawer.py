"""
Рисование графа на осях matplotlib.

Вершины рисуются кругами, рёбра - линиями (дуги - стрелками).
Цвета и подписи передаются списками, поэтому одна функция подходит
для всех алгоритмов на графах.
"""

import math

from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.lines import Line2D

from visualization.axes_tools import set_equal_limits


class GraphPicture:
    """
    Описание картинки графа. Сначала заполняются поля, затем
    вызывается draw_graph_picture(axes, picture, palette).
    """

    def __init__(self, positions, edges, directed):
        self.positions = positions      # координаты вершин
        self.edges = edges              # список пар (u, v)
        self.directed = directed
        count = len(positions)
        self.node_colors = [None] * count       # цвет заливки вершин (None - цвет по умолчанию)
        self.node_border_colors = [None] * count
        self.node_labels = []                   # подписи внутри вершин
        for i in range(count):
            self.node_labels.append(str(i))
        self.node_sublabels = [None] * count    # подписи под вершинами
        self.node_text_colors = [None] * count
        edge_count = len(edges)
        self.edge_colors = [None] * edge_count
        self.edge_widths = [None] * edge_count
        self.edge_styles = [None] * edge_count  # "solid" или "dashed"
        self.edge_labels = [None] * edge_count
        self.node_radius = None                 # радиус вершин (None - подбирается по числу вершин)


def get_node_radius(count):
    """Радиус вершины в координатах осей зависит от числа вершин."""
    if count <= 1:
        return 0.12
    return min(0.11, 0.55 / math.sqrt(count))


def has_reverse_edge(edges, u, v):
    for edge in edges:
        if edge[0] == v and edge[1] == u:
            return True
    return False


def draw_graph_picture(axes, picture, palette):
    count = len(picture.positions)
    radius = picture.node_radius
    if radius is None:
        radius = get_node_radius(count)
    if count <= 12:
        font_size = 10
    elif count <= 30:
        font_size = 8
    else:
        font_size = 6

    # Рёбра
    for i in range(len(picture.edges)):
        u = picture.edges[i][0]
        v = picture.edges[i][1]
        color = picture.edge_colors[i]
        if color is None:
            color = palette["edge"]
        width = picture.edge_widths[i]
        if width is None:
            width = 1.4
        style = picture.edge_styles[i]
        if style is None:
            style = "solid"
        curvature = 0.0
        if picture.directed and has_reverse_edge(picture.edges, u, v):
            curvature = 0.18
        if u == v:
            draw_loop(axes, picture.positions[u], radius, color, width)
            continue
        draw_edge(axes, picture.positions[u], picture.positions[v], radius, color, width, style,
                  picture.directed, curvature)
        label = picture.edge_labels[i]
        if label is not None:
            draw_edge_label(axes, picture.positions[u], picture.positions[v], curvature, label, palette, font_size)

    # Вершины
    for vertex in range(count):
        x = picture.positions[vertex][0]
        y = picture.positions[vertex][1]
        fill = picture.node_colors[vertex]
        if fill is None:
            fill = palette["node"]
        border = picture.node_border_colors[vertex]
        if border is None:
            border = palette["node_border"]
        border_width = 1.6
        if picture.node_border_colors[vertex] is not None:
            border_width = 3.0
        circle = Circle((x, y), radius, facecolor=fill, edgecolor=border, linewidth=border_width, zorder=3)
        axes.add_patch(circle)
        text_color = picture.node_text_colors[vertex]
        if text_color is None:
            text_color = palette["node_text"]
        axes.text(x, y, picture.node_labels[vertex], ha="center", va="center", fontsize=font_size,
                  color=text_color, fontweight="bold", zorder=4)
        sublabel = picture.node_sublabels[vertex]
        if sublabel is not None:
            axes.text(x, y - radius * 1.55, sublabel, ha="center", va="top", fontsize=max(6, font_size - 1),
                      color=palette["text"], zorder=4,
                      bbox=dict(boxstyle="round,pad=0.15", facecolor=palette["panel"], edgecolor="none", alpha=0.85))

    finish_axes(axes, picture.positions, radius)


def draw_edge(axes, start, end, radius, color, width, style, directed, curvature):
    """Рисует ребро, укороченное на радиус вершин с обеих сторон."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.sqrt(dx * dx + dy * dy)
    if length < 0.000001:
        return
    ux = dx / length
    uy = dy / length
    x1 = start[0] + ux * radius
    y1 = start[1] + uy * radius
    x2 = end[0] - ux * radius
    y2 = end[1] - uy * radius
    if directed:
        arrow_style = "-|>"
    else:
        arrow_style = "-"
    linestyle = "-"
    if style == "dashed":
        linestyle = (0, (4, 3))
    arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=arrow_style, mutation_scale=14,
                            color=color, linewidth=width, linestyle=linestyle,
                            connectionstyle="arc3,rad=" + str(curvature), zorder=2)
    axes.add_patch(arrow)


def draw_loop(axes, position, radius, color, width):
    """Петля - небольшая окружность над вершиной."""
    loop = Circle((position[0], position[1] + radius * 1.3), radius * 0.6, facecolor="none",
                  edgecolor=color, linewidth=width, zorder=2)
    axes.add_patch(loop)


def draw_edge_label(axes, start, end, curvature, label, palette, font_size):
    """Подпись ребра в его середине (для изогнутых рёбер - со смещением)."""
    mid_x = (start[0] + end[0]) / 2
    mid_y = (start[1] + end[1]) / 2
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    # Для дуги arc3 середина смещена перпендикулярно на rad * длину / 2
    mid_x = mid_x + dy * curvature / 2
    mid_y = mid_y - dx * curvature / 2
    axes.text(mid_x, mid_y, label, ha="center", va="center", fontsize=max(6, font_size - 1),
              color=palette["text"], zorder=5,
              bbox=dict(boxstyle="round,pad=0.2", facecolor=palette["panel"], edgecolor=palette["grid"], alpha=0.95))


def finish_axes(axes, positions, radius):
    """Убирает оси и задаёт поля вокруг картинки."""
    axes.axis("off")
    min_x = positions[0][0]
    max_x = positions[0][0]
    min_y = positions[0][1]
    max_y = positions[0][1]
    for point in positions:
        min_x = min(min_x, point[0])
        max_x = max(max_x, point[0])
        min_y = min(min_y, point[1])
        max_y = max(max_y, point[1])
    margin = radius * 2.6
    set_equal_limits(axes, min_x - margin, max_x + margin, min_y - margin * 1.3, max_y + margin)


def draw_message(axes, text, palette):
    """Пустая картинка с текстом по центру (например, «Нажмите Запустить»)."""
    axes.axis("off")
    axes.text(0.5, 0.5, text, ha="center", va="center", fontsize=12, color=palette["muted"],
              transform=axes.transAxes, wrap=True)


def draw_legend(axes, items, palette):
    """Легенда: список пар (цвет, подпись), рисуется кружками в углу рисунка."""
    handles = []
    for item in items:
        handle = Line2D([0], [0], marker="o", color="none", markerfacecolor=item[0],
                        markeredgecolor=palette["node_border"], markersize=9, label=item[1])
        handles.append(handle)
    legend = axes.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=len(items),
                         fontsize=8, frameon=False, handletextpad=0.3, columnspacing=1.6)
    for text in legend.get_texts():
        text.set_color(palette["text"])


def find_edge_index(edges, u, v, directed):
    """Номер ребра (u, v) в списке рёбер или -1."""
    for i in range(len(edges)):
        if edges[i][0] == u and edges[i][1] == v:
            return i
        if not directed and edges[i][0] == v and edges[i][1] == u:
            return i
    return -1


def get_edge_pairs(graph):
    """Список пар (u, v) для рёбер графа (без весов)."""
    pairs = []
    for edge in graph.edges:
        pairs.append((edge[0], edge[1]))
    return pairs
