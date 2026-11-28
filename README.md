# Ассемблер и интерпретатор УВМ — вариант 6

Проект на Python реализует ассемблер и интерпретатор учебной виртуальной машины из практической работы №3, вариант 6.

## JSON-язык ассемблера

Исходная программа — JSON-массив объектов. Имена операций и именованные поля делают код читаемым. Поддерживаются четыре инструкции спецификации:

```json
[
  {"op": "load_const", "register": 6, "constant": 615},
  {"op": "read_mem", "offset": 244, "destination": 2, "base": 2},
  {"op": "store_mem", "source": 1, "address_register": 0},
  {"op": "xor", "base": 0, "destination": 7, "offset": 29}
]
```

Этап 1 валидирует параметры инструкций и преобразует JSON во внутреннее
представление. Этап 2 упаковывает поля и сохраняет машинный код в бинарный
файл. Форматы битовых полей:

| Команда | Opcode | Поля (ширина) | Размер |
|---|---:|---|---:|
| `load_const` | 20 | `register` (3), `constant` (15) | 3 байта |
| `read_mem` | 31 | `offset` (10), `destination` (3), `base` (3) | 3 байта |
| `store_mem` | 0 | `source` (3), `address_register` (3) | 2 байта |
| `xor` | 25 | `base` (3), `destination` (3), `offset` (10) | 3 байта |

Поля упаковываются снизу вверх, младший бит первым; байты выводятся в little-endian порядке.

## Интерпретатор

Интерпретатор принимает бинарную программу, путь CSV-дампа и включительный
диапазон адресов:

```sh
python3 .\src\assemble.py .\examples\copy.json .\copy.bin
python3 .\src\interpreter.py .\copy.bin .\memory.csv 100 102
```

Программа `examples/copy.json` демонстрирует копирование трёх значений из
адресов 50–52 в адреса 100–102. Полный набор тестов запускается командой:

Этап 4 реализует побитовое XOR. Пример `examples/xor.json` вычисляет
`85 XOR 170 = 255` и сохраняет результат по адресу 230.

```sh
py .\src\assemble.py .\examples\vector_xor.json .\vector_xor.bin
py .\src\interpreter.py .\vector_xor.bin .\vector_xor.csv 400 407
```

## Примеры и запуск

`examples/vector_xor.json` загружает два вектора по восемь элементов,
вычисляет XOR поэлементно и сохраняет ответ во второй вектор по адресам
400–407. Три демонстрационные программы: `copy.json`, `xor.json` и
`vector_xor.json`. Их CSV-дампы создаёт сценарий:

```sh
py .\src\assemble.py .\examples\xor.json .\xor.bin
py .\src\interpreter.py .\xor.bin .\xor.csv 230 230
```

Требуется Python 3.10+. Тесты запускаются командой:

```powershell
py -m unittest discover -s tests -v
```

CLI-интерфейс ассемблера: `python3 src/assemble.py SOURCE.json OUTPUT.bin`
(`--test` выводит байты). CLI интерпретатора:
`python3 src/interpreter.py PROGRAM.bin DUMP.csv START END`.
