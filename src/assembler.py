"""Ассемблер CSV для учебной машины."""

import argparse
import csv
import sys
from pathlib import Path

from .isa import FORMATS


def parse(stream):
    """Преобразовать строки CSV в пары (A, B)."""
    reader = csv.reader(stream, strict=True, skipinitialspace=True)
    for row in reader:
        if not row or all(not field.strip() for field in row):
            continue
        try:
            name, operand = (field.strip() for field in row)
            opcode, width, _ = FORMATS[name]
            value = int(operand, 10)
            if value not in range(1 << width):
                raise ValueError(f"B вне диапазона {width} бит")
        except (KeyError, ValueError) as error:
            raise ValueError(f"Строка {reader.line_num}: {error}") from error
        yield opcode, value


def main():
    """Принять пути и распечатать промежуточное представление."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--test", action="store_true")
    args = cli.parse_args()
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            program = list(parse(stream))
        if args.test:
            for opcode, value in program:
                print(f"A={opcode}, B={value}")
    except (OSError, ValueError, csv.Error) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
