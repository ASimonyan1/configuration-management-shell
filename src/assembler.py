"""Ассемблер CSV для учебной машины."""

import argparse
import csv
import sys
from pathlib import Path

from .isa import FORMATS

SIZES = {opcode: size for opcode, _, size in FORMATS.values()}


def encode(program):
    """Записать A в младший байт, B в следующие биты."""
    for opcode, value in program:
        yield bytes([opcode]) + value.to_bytes(SIZES[opcode] - 1, "little")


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
    """Сохранить машинный код и показать размер файла."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--test", action="store_true")
    args = cli.parse_args()
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            program = list(parse(stream))
        encoded = list(encode(program))
        binary = b"".join(encoded)
        args.output.write_bytes(binary)
        print(f"Размер: {len(binary)} байт")
        if args.test:
            for command in encoded:
                print(", ".join(f"0x{byte:02X}" for byte in command))
    except (OSError, ValueError, csv.Error) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
