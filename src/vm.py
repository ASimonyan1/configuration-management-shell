"""Исполнение команд в общей адресной области."""

import argparse
import json
import sys
from pathlib import Path

from .isa import FORMATS

BY_OPCODE = {fields[0]: (name, *fields[1:])
             for name, fields in FORMATS.items()}


def decode(memory, pc, end):
    """Декодировать команду по адресу счётчика."""
    try:
        name, width, size = BY_OPCODE[memory.get(pc, 0)]
    except KeyError as error:
        raise ValueError(f"Неизвестный код по адресу {pc}") from error
    if pc + size > end:
        raise ValueError(f"Усечённая команда по адресу {pc}")
    operand = 0
    for shift, address in enumerate(range(pc + 1, pc + size)):
        operand |= (memory.get(address, 0) & 255) << (shift * 8)
    if operand not in range(1 << width):
        raise ValueError(f"Лишние биты операнда по адресу {pc}")
    return name, operand, pc + size


def execute(name, operand, stack, memory):
    """Выполнить команду стека, памяти или сравнения."""
    if name == "push":
        stack.append(operand)
    elif name == "load":
        stack.append(memory.get(stack.pop() + operand, 0))
    elif name == "store":
        memory[operand] = stack.pop()
    elif name == "le":
        first = stack.pop()
        second = stack.pop()
        memory[operand] = int(first <= second)


def run(binary):
    """Загрузить байты в общую память и выполнить программу."""
    memory = dict(enumerate(binary))
    stack = []
    pc = 0
    while pc < len(binary):
        address = pc
        name, operand, pc = decode(memory, pc, len(binary))
        try:
            execute(name, operand, stack, memory)
        except IndexError as error:
            raise ValueError(f"Пустой стек по адресу {address}") from error
    return memory


def main():
    """Выполнить бинарник и сохранить включительный диапазон в JSON."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("binary", type=Path)
    cli.add_argument("dump", type=Path)
    cli.add_argument("start", type=int)
    cli.add_argument("end", type=int)
    args = cli.parse_args()
    if not 0 <= args.start <= args.end:
        cli.error("Некорректный диапазон адресов")
    try:
        memory = run(args.binary.read_bytes())
        dump = {i: memory.get(i, 0) for i in range(args.start, args.end + 1)}
        args.dump.write_text(json.dumps(dump, indent=2) + "\n", "utf-8")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
