"""Последовательное выполнение машинных команд виртуальной машиной."""

from src.constants import REGISTER_COUNT
from src.decoder import decode_instruction, instruction_size
from src.errors import ExecutionError
from src.ir import Instruction
from src.memory import Memory


class CPU:
    """Содержит регистры, счётчик команд и общую память УВМ."""

    def __init__(self, program: bytes) -> None:
        """Инициализирует регистры, память и счётчик команд."""
        if not program:
            raise ExecutionError("Бинарная программа пуста")
        self.program_size = len(program)
        self.memory = Memory(program)
        self.registers = [0] * REGISTER_COUNT
        self.pc = 0
        self.steps = 0

    def run(self) -> int:
        """Выполняет команды по порядку до конца бинарной программы."""
        while self.pc < self.program_size:
            instruction, size = self._fetch()
            self.pc += size
            self._execute(instruction)
            self.steps += 1
        return self.steps

    def _fetch(self) -> tuple[Instruction, int]:
        """Читает и декодирует команду по текущему счётчику PC."""
        first_byte = self.memory.read_bytes(self.pc, 1)[0]
        size = instruction_size(first_byte)
        if self.pc + size > self.program_size:
            message = "Бинарная программа содержит обрезанную команду"
            raise ExecutionError(message)
        data = self.memory.read_bytes(self.pc, size)
        return decode_instruction(data), size

    def _execute(self, instruction: Instruction) -> None:
        """Передаёт декодированную команду соответствующей операции."""
        actions = {
            "load_const": self._load_const,
            "read": self._read,
            "write": self._write,
            "max": self._max,
        }
        action = actions.get(instruction.command)
        if action is None:
            raise ExecutionError(f"Неизвестная команда {instruction.command}")
        action(instruction)

    def _load_const(self, instruction: Instruction) -> None:
        """Записывает знаковую константу в выбранный регистр."""
        self.registers[instruction.b] = instruction.c

    def _read(self, instruction: Instruction) -> None:
        """Читает значение из памяти в регистр назначения."""
        address = self.registers[instruction.b] + instruction.c
        self.registers[instruction.d] = self.memory.read_int32(address)

    def _write(self, instruction: Instruction) -> None:
        """Записывает значение регистра в вычисленный адрес памяти."""
        address = self.registers[instruction.d] + instruction.c
        self.memory.write_int32(address, self.registers[instruction.b])

    def _max(self, instruction: Instruction) -> None:
        """Сохраняет в регистре B максимум регистра и значения из памяти."""
        address = self.registers[instruction.c]
        memory_value = self.memory.read_int32(address)
        self.registers[instruction.b] = max(
            self.registers[instruction.b], memory_value
        )
