# Matrix Spiral

Python-библиотека для получения квадратной матрицы с удалённого сервера и обхода её по спирали против часовой стрелки.

## Установка

```bash
pip install -r requirements.txt
```

или с использованием виртуального окружения:

```bash
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt
```

## Использование

```python
import asyncio
from matrix_spiral import get_matrix

async def main():
    result = await get_matrix("http://example.com/matrix")
    print(result)

asyncio.run(main())
```

## Пример

Для матрицы:
```
1 2 3
4 5 6
7 8 9
```

Результат: `[1, 2, 3, 6, 9, 8, 7, 4, 5]`

## Тесты

```bash
python -m pytest test_matrix_spiral.py -v
```

или в виртуальном окружении:

```bash
.venv\Scripts\python.exe -m pytest test_matrix_spiral.py -v
```

## Требования

- Python 3.8+
- aiohttp
- pytest
- pytest-asyncio
