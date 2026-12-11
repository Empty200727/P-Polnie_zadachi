"""
Графики: замеры времени, ускорение при параллельном вычислении,
профиль уровней схемы и диаграмма классов сложности.
"""

import math

from matplotlib.patches import Ellipse

from visualization.axes_tools import set_equal_limits


def style_axes(axes, palette):
    """Оформляет оси графика в цветах текущей темы."""
    axes.set_facecolor(palette["panel"])
    for side in ["top", "right"]:
        axes.spines[side].set_visible(False)
    for side in ["left", "bottom"]:
        axes.spines[side].set_color(palette["grid"])
    axes.tick_params(colors=palette["muted"], labelsize=8)
    axes.xaxis.label.set_color(palette["text"])
    axes.yaxis.label.set_color(palette["text"])
    axes.title.set_color(palette["text"])
    axes.grid(True, color=palette["grid"], linewidth=0.6, alpha=0.7)


def style_legend(legend, palette):
    if legend is None:
        return
    legend.get_frame().set_facecolor(palette["panel"])
    legend.get_frame().set_edgecolor(palette["grid"])
    for text in legend.get_texts():
        text.set_color(palette["text"])


def draw_benchmark_chart(axes, series_list, palette, log_scale, x_label, y_label, title):
    """
    series_list - список словарей с ключами:
      name, sizes, values, color, reference (опорная кривая или None).
    """
    style_axes(axes, palette)
    for series in series_list:
        axes.plot(series["sizes"], series["values"], marker="o", markersize=4, linewidth=2,
                  color=series["color"], label=series["name"])
        if series["reference"] is not None:
            axes.plot(series["sizes"], series["reference"], linestyle="--", linewidth=1,
                      color=series["color"], alpha=0.55)
    if log_scale:
        axes.set_xscale("log")
        axes.set_yscale("log")
    axes.set_xlabel(x_label, fontsize=9)
    axes.set_ylabel(y_label, fontsize=9)
    axes.set_title(title, fontsize=11, fontweight="bold")
    if len(series_list) > 0:
        legend = axes.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0))
        style_legend(legend, palette)


def draw_parallel_time_chart(axes, processors, tree_times, chain_times, tree_depth, chain_depth, palette):
    """Время T_p в зависимости от числа процессоров для двух схем."""
    style_axes(axes, palette)
    axes.plot(processors, tree_times, marker="o", markersize=4, linewidth=2, color=palette["true"],
              label="Дерево (NC), глубина " + str(tree_depth))
    axes.plot(processors, chain_times, marker="s", markersize=4, linewidth=2, color=palette["false"],
              label="Цепочка, глубина " + str(chain_depth))
    axes.axhline(chain_depth, color=palette["false"], linestyle=":", linewidth=1)
    axes.axhline(tree_depth, color=palette["true"], linestyle=":", linewidth=1)
    axes.set_xscale("log", base=2)
    axes.set_yscale("log", base=2)
    axes.set_xlabel("Число процессоров p", fontsize=9)
    axes.set_ylabel("Время T_p (такты)", fontsize=9)
    axes.set_title("Время вычисления", fontsize=11, fontweight="bold")
    legend = axes.legend(fontsize=8, loc="center right")
    style_legend(legend, palette)


def draw_speedup_chart(axes, processors, tree_speedups, chain_speedups, palette):
    """Ускорение S_p = W / T_p и идеальное ускорение S_p = p."""
    style_axes(axes, palette)
    axes.plot(processors, processors, linestyle="--", linewidth=1, color=palette["muted"], label="Идеал S = p")
    axes.plot(processors, tree_speedups, marker="o", markersize=4, linewidth=2, color=palette["true"],
              label="Дерево (NC)")
    axes.plot(processors, chain_speedups, marker="s", markersize=4, linewidth=2, color=palette["false"],
              label="Цепочка")
    axes.set_xscale("log", base=2)
    axes.set_yscale("log", base=2)
    axes.set_xlabel("Число процессоров p", fontsize=9)
    axes.set_ylabel("Ускорение S_p", fontsize=9)
    axes.set_title("Ускорение", fontsize=11, fontweight="bold")
    legend = axes.legend(fontsize=8, loc="upper left")
    style_legend(legend, palette)


def draw_level_profile(axes, widths, processors, palette, title):
    """Столбчатая диаграмма: сколько гейтов на каждом уровне схемы."""
    style_axes(axes, palette)
    levels = []
    for i in range(len(widths)):
        levels.append(i + 1)
    axes.bar(levels, widths, color=palette["accent"], alpha=0.85, width=0.8)
    axes.axhline(processors, color=palette["warning"], linestyle="--", linewidth=1.2,
                 label="p = " + str(processors))
    axes.set_xlabel("Уровень схемы", fontsize=9)
    axes.set_ylabel("Гейтов на уровне", fontsize=9)
    axes.set_title(title, fontsize=11, fontweight="bold")
    legend = axes.legend(fontsize=8, loc="upper right")
    style_legend(legend, palette)


def draw_growth_comparison(axes, palette):
    """Сравнение роста функций n, n log n, n², n³ и 2ⁿ."""
    style_axes(axes, palette)
    sizes = []
    for n in range(1, 31):
        sizes.append(n)
    linear = []
    n_log_n = []
    square = []
    cube = []
    exponent = []
    for n in sizes:
        linear.append(n)
        n_log_n.append(n * math.log2(n + 1))
        square.append(n * n)
        cube.append(n * n * n)
        exponent.append(2 ** n)
    colors = palette["series"]
    axes.plot(sizes, linear, linewidth=2, color=colors[0], label="n")
    axes.plot(sizes, n_log_n, linewidth=2, color=colors[1], label="n log n")
    axes.plot(sizes, square, linewidth=2, color=colors[2], label="n²")
    axes.plot(sizes, cube, linewidth=2, color=colors[3], label="n³")
    axes.plot(sizes, exponent, linewidth=2.5, color=palette["false"], label="2ⁿ")
    axes.set_yscale("log")
    axes.set_xlabel("Размер входа n", fontsize=9)
    axes.set_ylabel("Число операций (лог. шкала)", fontsize=9)
    axes.set_title("Рост функций n, n², n³ и 2ⁿ", fontsize=11, fontweight="bold")
    legend = axes.legend(fontsize=8, loc="upper left")
    style_legend(legend, palette)


def draw_complexity_classes(axes, palette):
    """Вложенные классы сложности: L ⊆ NL ⊆ NC ⊆ P ⊆ NP ⊆ PSPACE ⊆ EXPTIME."""
    axes.axis("off")
    names = ["EXPTIME", "PSPACE", "NP", "P", "NC", "NL", "L"]
    widths = [10.0, 8.8, 7.4, 5.8, 3.9, 2.6, 1.5]
    heights = [6.6, 5.7, 4.7, 3.6, 2.35, 1.5, 0.8]
    colors = palette["classes"]
    bottom = -3.3
    for i in range(len(names)):
        center_y = bottom + heights[i] / 2
        fill = colors[i]
        edge = palette["grid"]
        line_width = 1.0
        if names[i] == "P":
            edge = palette["accent"]
            line_width = 2.5
        ellipse = Ellipse((0, center_y), widths[i], heights[i], facecolor=fill, edgecolor=edge,
                          linewidth=line_width, zorder=i + 1)
        axes.add_patch(ellipse)
        text_y = bottom + heights[i] - 0.32
        if names[i] == "L":
            text_y = bottom + heights[i] / 2
        font_size = 10
        if names[i] == "P":
            font_size = 13
        axes.text(0, text_y, names[i], ha="center", va="center", fontsize=font_size, fontweight="bold",
                  color=palette["text"], zorder=20)

    # Подписи областей
    axes.text(0, bottom + 3.92, "NP-полные: SAT, 3-SAT", ha="center", va="center", fontsize=8,
              color=palette["false"], fontweight="bold", zorder=21)
    axes.text(0, bottom + 2.82, "P-полные: CVP, HORN-SAT,\nLFMIS, поток, CYK", ha="center", va="center",
              fontsize=8, color=palette["accent"], fontweight="bold", zorder=21)
    axes.text(0, bottom + 1.72, "сортировка, пути, MST, 2-SAT", ha="center", va="center", fontsize=7,
              color=palette["muted"], zorder=21)

    set_equal_limits(axes, -5.2, 5.2, -3.5, 3.5)
