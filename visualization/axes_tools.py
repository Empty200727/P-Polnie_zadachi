"""
Вспомогательные функции для осей matplotlib.
"""


def set_equal_limits(axes, min_x, max_x, min_y, max_y):
    """
    Задаёт границы осей так, чтобы масштаб по x и y был одинаковым
    (круги не превращались в эллипсы) и рисунок занимал всю область осей.
    Диапазон по одной из осей расширяется под пропорции области.
    """
    figure = axes.get_figure()
    size = figure.get_size_inches()
    position = axes.get_position()
    box_width = size[0] * position.width
    box_height = size[1] * position.height
    data_width = max(max_x - min_x, 0.000001)
    data_height = max(max_y - min_y, 0.000001)

    if box_width > 0 and box_height > 0:
        box_ratio = box_width / box_height
        data_ratio = data_width / data_height
        if data_ratio < box_ratio:
            # Рисунок «уже» области - расширяем по x
            new_width = data_height * box_ratio
            center = (min_x + max_x) / 2
            min_x = center - new_width / 2
            max_x = center + new_width / 2
        else:
            new_height = data_width / box_ratio
            center = (min_y + max_y) / 2
            min_y = center - new_height / 2
            max_y = center + new_height / 2

    axes.set_xlim(min_x, max_x)
    axes.set_ylim(min_y, max_y)
    axes.set_aspect("equal", adjustable="box")
