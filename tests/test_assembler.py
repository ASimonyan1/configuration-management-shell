"""Проверки разбора команд."""

import io
import unittest
from pathlib import Path

from src.assembler import encode, parse


class AssemblerTest(unittest.TestCase):
    """Проверить поля и ошибки входа."""

    def test_spec(self):
        """Совпадают все четыре пары из методички."""
        with Path("examples/spec.csv").open() as stream:
            self.assertEqual(list(parse(stream)), [
                (166, 149), (190, 937), (110, 206), (141, 791),
            ])

    def test_reject(self):
        """Недопустимы неизвестные команды и операнды вне поля."""
        for line in ("oops,1", "push,-1", "load,16384", "push"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                list(parse(io.StringIO(line)))

    def test_bytes(self):
        """Совпадают все байты из спецификации."""
        with Path("examples/spec.csv").open() as stream:
            actual = b"".join(encode(parse(stream)))
        self.assertEqual(actual, bytes.fromhex(
            "A6 95 00 00 00 BE A9 03 6E CE 00 00 00 8D 17 03 00 00",
        ))
