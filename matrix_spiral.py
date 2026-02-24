"""
Библиотека для получения матрицы с удалённого сервера 
и обхода её по спирали против часовой стрелки.

Пример использования:
    result = await get_matrix("http://example.com/matrix")
"""

import aiohttp
import asyncio
from typing import List, Optional
import re


class MatrixParseError(Exception):
    """Исключение при ошибке парсинга матрицы."""
    pass


class MatrixFetchError(Exception):
    """Исключение при ошибке получения матрицы с сервера."""
    pass


async def get_matrix(url: str) -> List[int]:
    """
    Получает квадратную матрицу с удалённого сервера и возвращает
    список, содержащий результат обхода матрицы по спирали
    против часовой стрелки, начиная с левого верхнего угла.
    
    Args:
        URL для загрузки матрицы с сервера по протоколу HTTP(S)
        
    Returns:
        Список целых чисел - результат обхода матрицы по спирали
        
    Raises:
        MatrixFetchError: При ошибке сервера или сети
        MatrixParseError: При ошибке парсинга матрицы
    """
    matrix = await _fetch_matrix(url)
    return _spiral_traverse_counterclockwise(matrix)


async def _fetch_matrix(url: str) -> List[List[int]]:
    """
    Выполняет асинхронный HTTP-запрос для получения матрицы.
    
    Args:
        url: URL для загрузки матрицы
        
    Returns:
        Матрица в виде двумерного списка
        
    Raises:
        MatrixFetchError: При ошибке сервера или сети
    """
    timeout = aiohttp.ClientTimeout(total=30)
    
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                # Проверяем статус код
                if response.status >= 500:
                    raise MatrixFetchError(f"Server error: HTTP {response.status}")
                elif response.status >= 400:
                    raise MatrixFetchError(f"Client error: HTTP {response.status}")
                
                # Получаем текст ответа
                text = await response.text()
                
    except aiohttp.ClientConnectorError as e:
        raise MatrixFetchError(f"Connection error: {e}") from e
    except asyncio.TimeoutError as e:
        raise MatrixFetchError("Connection timeout") from e
    except aiohttp.ClientError as e:
        raise MatrixFetchError(f"HTTP client error: {e}") from e
    
    # Парсим матрицу из текста
    return _parse_matrix(text)


def _parse_matrix(text: str) -> List[List[int]]:
    """
    Парсит текстовое представление матрицы.
    
    Ожидаемый формат: числа, разделённые пробелами, строки - переносами строк.
    Матрица должна быть квадратной (NxN).
    
    Args:
        text: Текстовое представление матрицы
        
    Returns:
        Матрица в виде двумерного списка
        
    Raises:
        MatrixParseError: При ошибке парсинга
    """
    lines = text.strip().split('\n')
    
    if not lines:
        raise MatrixParseError("Empty matrix response")
    
    matrix: List[List[int]] = []
    expected_cols: Optional[int] = None
    
    for i, line in enumerate(lines):
        # Удаляем лишние пробелы
        line = line.strip()
        if not line:
            continue
            
        # Разбиваем строку на числа
        parts = re.split(r'\s+', line)
        
        try:
            row = [int(x) for x in parts]
        except ValueError as e:
            raise MatrixParseError(f"Invalid number in row {i+1}: {e}") from e
        
        # Проверяем, что матрица квадратная
        if expected_cols is None:
            expected_cols = len(row)
        elif len(row) != expected_cols:
            raise MatrixParseError(
                f"Row {i+1} has {len(row)} columns, expected {expected_cols}"
            )
        
        matrix.append(row)
    
    if not matrix:
        raise MatrixParseError("Empty matrix response")
    
    # Проверяем, что матрица квадратная
    n = len(matrix)
    for i, row in enumerate(matrix):
        if len(row) != n:
            raise MatrixParseError(
                f"Matrix is not square: {n} rows, but row {i+1} has {len(row)} columns"
            )
    
    return matrix


def _spiral_traverse_counterclockwise(matrix: List[List[int]]) -> List[int]:
    """
    Выполняет обход матрицы по спирали против часовой стрелки,
    начиная с левого верхнего угла.
    
    Алгоритм:
    1. Начинаем с левого верхнего угла
    2. Идём вправо по верхней строке
    3. Идём вниз по правому столбцу
    4. Идём влево по нижней строке
    5. Идём вверх по левому столбцу
    6. Повторяем для внутренних слоёв
    
    Args:
        matrix: Квадратная матрица NxN
        
    Returns:
        Список элементов в порядке спирального обхода
    """
    if not matrix or not matrix[0]:
        return []
    
    n = len(matrix)
    result: List[int] = []
    
    # Границы обхода
    top = 0
    bottom = n - 1
    left = 0
    right = n - 1
    
    direction = 0  # 0: right, 1: down, 2: left, 3: up
    
    while top <= bottom and left <= right:
        if direction == 0:  # Идём вправо
            for col in range(left, right + 1):
                result.append(matrix[top][col])
            top += 1
            
        elif direction == 1:  # Идём вниз
            for row in range(top, bottom + 1):
                result.append(matrix[row][right])
            right -= 1
            
        elif direction == 2:  # Идём влево
            for col in range(right, left - 1, -1):
                result.append(matrix[bottom][col])
            bottom -= 1
            
        elif direction == 3:  # Идём вверх
            for row in range(bottom, top - 1, -1):
                result.append(matrix[row][left])
            left += 1
        
        direction = (direction + 1) % 4
    
    return result
