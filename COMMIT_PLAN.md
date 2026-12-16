# История из восьми коммитов

Первый коммит уже создан на этапе 1: YAML-программа переводится в IR.
После копирования файлов из этого архива запустите
`scripts/finish_history.ps1`. Он создаст ещё семь коммитов, чтобы всего
в истории было восемь.

| № | Сообщение коммита | Содержание |
|---:|---|---|
| 1 | `feat(assembler): add YAML to IR translation` | Уже создан: первый этап и исходная структура. |
| 2 | `feat(assembler): encode IR as machine code` | Упаковка полей IR в little-endian байты и бинарный файл. |
| 3 | `feat(decoder): decode binary instructions` | Декодирование байтов обратно в команды. |
| 4 | `feat(memory): add unified byte-addressable memory` | Общая память и CSV-дамп. |
| 5 | `feat(interpreter): execute virtual machine instructions` | Исполнение четырёх команд. |
| 6 | `feat(cli): add binary execution commands` | Командный интерфейс и сценарии запуска. |
| 7 | `test(vm): keep 12 focused project checks` | Небольшой набор тестов и проверка стиля. |
| 8 | `feat(examples): add vector task and documentation` | Итоговая задача, три варианта и документация. |

Скрипт рассчитан на Windows PowerShell и на репозиторий с одним уже
созданным коммитом. Перед запуском не должно быть чужих staged-изменений.
Если Git не знает автора коммитов, сначала выполните `git config user.name`
и `git config user.email`.
