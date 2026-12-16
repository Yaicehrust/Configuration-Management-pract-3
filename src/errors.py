"""Ошибки ассемблера и виртуальной машины."""


class AssemblerError(Exception):
    """Базовая ошибка входных данных или обработки команды."""


class EncodeError(AssemblerError):
    """Ошибка кодирования или декодирования машинной команды."""


class ExecutionError(AssemblerError):
    """Ошибка выполнения команды или обращения к памяти."""
