"""
Рисование треугольной таблицы алгоритма CYK.

Нижняя строка - подслова длины 1 (отдельные символы), верхняя ячейка -
всё слово. В ячейке перечислены нетерминалы, выводящие подслово.
"""

from matplotlib.patches import FancyBboxPatch

from visualization.axes_tools import set_equal_limits


def draw_cyk_table(axes, word, table, current, start_symbol, palette):
    axes.axis("off")
    n = len(word)
    if n <= 6:
        font_size = 10
    elif n <= 10:
        font_size = 8
    else:
        font_size = 6
    cell = 1.0

    for length_index in range(n):
        for start in range(n - length_index):
            # Строка length_index рисуется на высоте length_index, со сдвигом на полклетки
            x = start * cell + length_index * cell / 2
            y = length_index * cell
            symbols = sorted(table[length_index][start])
            is_current = current is not None and current[0] == length_index and current[1] == start
            is_top = length_index == n - 1
            if is_top and start_symbol in symbols:
                fill = palette["true"]
                text_color = "#FFFFFF"
            elif is_top and len(symbols) == 0 and current is not None and current[0] == n - 1:
                fill = palette["false"]
                text_color = "#FFFFFF"
            elif len(symbols) > 0:
                fill = palette["accent_soft"]
                text_color = palette["text"]
            else:
                fill = palette["node"]
                text_color = palette["muted"]
            border = palette["node_border"]
            border_width = 0.8
            if is_current:
                border = palette["warning"]
                border_width = 3.0
            box = FancyBboxPatch((x + 0.04, y + 0.04), cell - 0.08, cell - 0.08,
                                 boxstyle="round,pad=0,rounding_size=0.08", facecolor=fill,
                                 edgecolor=border, linewidth=border_width)
            axes.add_patch(box)
            if len(symbols) == 0:
                text = "∅"
            else:
                text = ", ".join(symbols)
            axes.text(x + cell / 2, y + cell / 2, text, ha="center", va="center", fontsize=font_size,
                      color=text_color, fontweight="bold")

    # Символы слова под таблицей
    for position in range(n):
        axes.text(position * cell + cell / 2, -0.35, word[position], ha="center", va="center",
                  fontsize=font_size + 3, color=palette["accent"], fontweight="bold")
        axes.text(position * cell + cell / 2, -0.75, str(position + 1), ha="center", va="center",
                  fontsize=max(6, font_size - 2), color=palette["muted"])

    set_equal_limits(axes, -0.3, n * cell + 0.3, -1.0, n * cell + 0.2)
