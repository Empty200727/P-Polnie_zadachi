"""Проверка всех контрольных примеров со страницы «Тестирование»."""

import unittest

from core.control_examples import get_control_examples


class ControlExamplesTests(unittest.TestCase):

    def test_all_examples_pass(self):
        examples = get_control_examples()
        self.assertTrue(len(examples) > 0)
        for example in examples:
            example.run()
            message = "Пример №" + str(example.number) + " (" + example.problem + "): ожидалось '" + example.expected + "', получено '" + str(example.actual) + "'"
            self.assertTrue(example.passed, message)


if __name__ == "__main__":
    unittest.main()
