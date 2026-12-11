"""
Оценка вида зависимости «размер входа → время работы».

Если T(n) ≈ c · n^k, то log T = log c + k · log n, то есть точки
(log n, log T) лежат на прямой с угловым коэффициентом k.
Коэффициент находится методом наименьших квадратов.

Если T(n) ≈ c · a^n, то log T = log c + n · log a, и основание
a = e^(угловой коэффициент прямой по точкам (n, log T)).
"""

import math


def least_squares_slope(xs, ys):
    """Угловой коэффициент прямой y = a + b·x, найденной методом наименьших квадратов."""
    count = len(xs)
    if count < 2:
        return 0.0
    sum_x = 0.0
    sum_y = 0.0
    for i in range(count):
        sum_x = sum_x + xs[i]
        sum_y = sum_y + ys[i]
    mean_x = sum_x / count
    mean_y = sum_y / count
    numerator = 0.0
    denominator = 0.0
    for i in range(count):
        numerator = numerator + (xs[i] - mean_x) * (ys[i] - mean_y)
        denominator = denominator + (xs[i] - mean_x) * (xs[i] - mean_x)
    if denominator == 0:
        return 0.0
    return numerator / denominator


def estimate_polynomial_degree(sizes, values):
    """Оценка степени k в зависимости T(n) ≈ c · n^k."""
    xs = []
    ys = []
    for i in range(len(sizes)):
        if sizes[i] > 0 and values[i] > 0:
            xs.append(math.log(sizes[i]))
            ys.append(math.log(values[i]))
    return least_squares_slope(xs, ys)


def estimate_exponential_base(sizes, values):
    """Оценка основания a в зависимости T(n) ≈ c · a^n."""
    xs = []
    ys = []
    for i in range(len(sizes)):
        if values[i] > 0:
            xs.append(sizes[i])
            ys.append(math.log(values[i]))
    return math.exp(least_squares_slope(xs, ys))


def scale_reference_curve(sizes, values, degree):
    """
    Опорная кривая c · n^degree, проходящая через последнюю точку замеров.
    Используется для сравнения на графике.
    """
    curve = []
    if len(sizes) == 0:
        return curve
    last_size = sizes[len(sizes) - 1]
    last_value = values[len(values) - 1]
    coefficient = last_value / (last_size ** degree)
    for size in sizes:
        curve.append(coefficient * (size ** degree))
    return curve
