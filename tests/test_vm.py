"""Проверки исполнения и общей памяти."""

import unittest
from pathlib import Path

from src.assembler import encode, parse
from src.vm import run


def run_example(name):
    """Ассемблировать и исполнить пример."""
    with Path("examples", name + ".csv").open() as stream:
        return run(b"".join(encode(parse(stream))))


class VMTest(unittest.TestCase):
    """Проверить копирование, декодирование и стек."""

    def test_copy(self):
        """Скопировать три значения с ненулевыми смещениями."""
        memory = run_example("copy")
        self.assertEqual([memory[i] for i in range(1100, 1103)], [10, 20, 30])

    def test_shared_memory(self):
        """Запись изменяет байт будущей команды."""
        binary = b"".join(encode([(166, 42), (110, 11),
                                  (166, 0), (110, 1000)]))
        self.assertEqual(run(binary)[1000], 42)

    def test_compare(self):
        """Проверить случаи меньше, равно и больше."""
        memory = run_example("compare")
        self.assertEqual([memory[i] for i in range(1200, 1203)], [1, 1, 0])

    def test_errors(self):
        """Требовать корректную команду и непустой стек."""
        for code in ("A6", "00", "6E 00 00 00 00"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                run(bytes.fromhex(code))

    def test_vectors(self):
        """Проверить все шесть результатов в трёх программах."""
        expected = ([1, 1, 1, 0, 0, 1], [1, 1, 1, 1, 1, 1],
                    [0, 0, 0, 0, 0, 0])
        for index, result in enumerate(expected, start=1):
            with self.subTest(example=index):
                memory = run_example(f"vector-{index}")
                actual = [memory[i] for i in range(1100, 1106)]
                self.assertEqual(actual, result)
