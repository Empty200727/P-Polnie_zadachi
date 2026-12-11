"""
Моделирование параллельного вычисления булевой схемы на p процессорах.

Гейты одного уровня не зависят друг от друга и вычисляются одновременно.
Если на уровне k гейтов, а процессоров p, уровень занимает ⌈k / p⌉ тактов.

Обозначения:
    W   - работа (число гейтов, кроме входов) = время на 1 процессоре;
    D   - глубина схемы (число уровней);
    T_p - время на p процессорах;
    S_p = W / T_p - ускорение;
    E_p = S_p / p - эффективность.

Теорема Брента: T_p ≤ W / p + D. При любом p верно T_p ≥ D,
поэтому глубокая («последовательная») схема не ускоряется.
"""


def get_level_widths(circuit):
    """Число вычисляемых гейтов на каждом уровне 1..D (входы не считаются)."""
    levels = circuit.get_levels()
    depth = 0
    for level in levels:
        if level > depth:
            depth = level
    widths = []
    for i in range(depth + 1):
        widths.append(0)
    for i in range(len(levels)):
        if not circuit.gates[i].is_input():
            widths[levels[i]] = widths[levels[i]] + 1
    # Нулевой уровень (входы) вычислять не нужно
    return widths[1:]


def ceil_div(a, b):
    """Деление с округлением вверх."""
    result = a // b
    if a % b != 0:
        result = result + 1
    return result


def simulate(circuit, processors):
    """Возвращает словарь с характеристиками вычисления на processors процессорах."""
    if processors < 1:
        raise ValueError("Число процессоров должно быть не меньше 1")
    widths = get_level_widths(circuit)
    work = 0
    time = 0
    for width in widths:
        work = work + width
        time = time + ceil_div(width, processors)
    depth = len(widths)

    speedup = 1.0
    if time > 0:
        speedup = work / time
    return {
        "processors": processors,
        "work": work,
        "depth": depth,
        "time": time,
        "speedup": speedup,
        "efficiency": speedup / processors,
        "brent_bound": work / processors + depth,
        "widths": widths,
    }


def build_schedule(circuit, processors):
    """
    Расписание вычислений по тактам. Возвращает список тактов, каждый такт -
    список номеров гейтов, которые вычисляются одновременно.
    """
    levels = circuit.get_levels()
    depth = circuit.get_depth()
    gates_by_level = []
    for i in range(depth + 1):
        gates_by_level.append([])
    for gate in circuit.gates:
        if not gate.is_input():
            gates_by_level[levels[gate.index]].append(gate.index)

    schedule = []
    for level in range(1, depth + 1):
        gates = gates_by_level[level]
        position = 0
        while position < len(gates):
            schedule.append(gates[position:position + processors])
            position = position + processors
    return schedule


def speedup_table(circuit, processor_counts):
    """Результаты моделирования для нескольких значений p."""
    rows = []
    for p in processor_counts:
        rows.append(simulate(circuit, p))
    return rows
