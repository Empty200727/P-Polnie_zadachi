"""
Общий формат результата работы алгоритма.

Каждый алгоритм проекта возвращает объект AlgorithmResult:
  - answer      - главный ответ (например, значение схемы или величина потока);
  - details     - словарь с дополнительными данными (расстояния, модель и т.д.);
  - steps       - список шагов для пошаговой визуализации;
  - operations  - число элементарных операций (для анализа сложности).
"""


class Step:
    """Один шаг работы алгоритма."""

    def __init__(self, description, state):
        # Текстовое описание шага, которое показывается в журнале
        self.description = description
        # Словарь с данными, по которым рисуется картинка шага
        self.state = state


class AlgorithmResult:
    """Результат работы алгоритма."""

    def __init__(self, algorithm_name):
        self.algorithm_name = algorithm_name
        self.answer = None
        self.details = {}
        self.steps = []
        self.operations = 0

    def add_step(self, description, state):
        """Добавляет шаг в список шагов."""
        self.steps.append(Step(description, state))

    def add_operations(self, count):
        """Увеличивает счётчик элементарных операций."""
        self.operations = self.operations + count

    def get_step_count(self):
        return len(self.steps)

    def get_descriptions(self):
        """Возвращает список описаний всех шагов."""
        descriptions = []
        for step in self.steps:
            descriptions.append(step.description)
        return descriptions
