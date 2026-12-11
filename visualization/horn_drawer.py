"""
Рисование хорновской формулы: список дизъюнктов-импликаций и переменные.

Цвет дизъюнкта: зелёный - сработал, жёлтая рамка - текущий,
красный - противоречие (сработала цель), серый - ещё не сработал.
"""

from matplotlib.patches import FancyBboxPatch

from visualization.graph_drawer import draw_legend


def draw_horn_picture(axes, formula, true_variables, fired, current, conflict, palette, title):
    axes.axis("off")
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1)

    clauses = formula.clauses
    count = len(clauses)
    # Не больше 2 столбцов по max_rows строк
    max_rows = 16
    if count <= max_rows:
        columns = 1
    else:
        columns = 2
    shown = min(count, max_rows * columns)
    rows = (shown + columns - 1) // columns
    if rows < 6:
        rows = 6

    top = 0.86
    if title is not None:
        axes.text(0.0, 1.0, title, ha="left", va="top", fontsize=11, fontweight="bold",
                  color=palette["text"], transform=axes.transAxes)
    axes.text(0.0, 0.925, "Дизъюнкты (импликации)", ha="left", va="center", fontsize=10, fontweight="bold",
              color=palette["muted"], transform=axes.transAxes)
    row_height = top / rows
    if rows <= 10:
        font_size = 10
    elif rows <= 14:
        font_size = 8
    else:
        font_size = 7
    column_width = 0.66 / columns

    for i in range(shown):
        column = i // rows
        row = i % rows
        x = 0.0 + column * column_width
        y = top - (row + 1) * row_height
        clause = clauses[i]
        if i == conflict:
            fill = palette["false"]
            text_color = "#FFFFFF"
        elif i in fired:
            fill = palette["true"]
            text_color = "#FFFFFF"
        else:
            fill = palette["node"]
            text_color = palette["node_text"]
        border = palette["node_border"]
        border_width = 0.8
        if i == current:
            border = palette["warning"]
            border_width = 2.6
        box = FancyBboxPatch((x + 0.005, y + row_height * 0.12), column_width - 0.02, row_height * 0.76,
                             boxstyle="round,pad=0.003,rounding_size=0.01", facecolor=fill,
                             edgecolor=border, linewidth=border_width, transform=axes.transAxes)
        axes.add_patch(box)
        axes.text(x + 0.018, y + row_height * 0.5, str(i + 1) + ".  " + clause.to_implication_text(),
                  ha="left", va="center", fontsize=font_size, color=text_color, transform=axes.transAxes)

    if shown < count:
        axes.text(0.0, 0.0, "… и ещё " + str(count - shown) + " дизъюнктов", ha="left", va="bottom",
                  fontsize=8, color=palette["muted"], transform=axes.transAxes)

    # Переменные справа: истинные - зелёные
    axes.text(0.70, 0.925, "Переменные", ha="left", va="center", fontsize=10, fontweight="bold",
              color=palette["muted"], transform=axes.transAxes)
    variables = formula.variables
    per_column = rows
    chip_width = 0.135
    shown_variables = min(len(variables), per_column * 2)
    for i in range(shown_variables):
        column = i // per_column
        row = i % per_column
        x = 0.70 + column * (chip_width + 0.015)
        y = top - (row + 1) * row_height
        name = variables[i]
        if name in true_variables:
            fill = palette["true"]
            text_color = "#FFFFFF"
            value_text = " = 1"
        else:
            fill = palette["node"]
            text_color = palette["node_text"]
            value_text = " = 0"
        box = FancyBboxPatch((x, y + row_height * 0.12), chip_width, row_height * 0.76,
                             boxstyle="round,pad=0.003,rounding_size=0.01", facecolor=fill,
                             edgecolor=palette["node_border"], linewidth=0.8, transform=axes.transAxes)
        axes.add_patch(box)
        axes.text(x + chip_width / 2, y + row_height * 0.5, name + value_text, ha="center", va="center",
                  fontsize=font_size, color=text_color, transform=axes.transAxes)
    if len(variables) > shown_variables:
        axes.text(0.70, 0.0, "… и ещё " + str(len(variables) - shown_variables), ha="left", va="bottom",
                  fontsize=8, color=palette["muted"], transform=axes.transAxes)

    draw_legend(axes, [(palette["true"], "сработал / истинна"), (palette["false"], "противоречие"),
                       (palette["node"], "не сработал / ложна"), (palette["warning"], "текущий (рамка)")], palette)
