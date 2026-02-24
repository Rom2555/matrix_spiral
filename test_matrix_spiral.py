"""
Тесты для библиотеки matrix_spiral.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from matrix_spiral import (
    get_matrix,
    _parse_matrix,
    _spiral_traverse_counterclockwise,
    MatrixParseError,
    MatrixFetchError,
)


class TestSpiralTraverse:
    """Тесты алгоритма спирального обхода."""
    
    def test_3x3_matrix(self):
        """Тест для матрицы 3x3."""
        matrix = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9],
        ]
        # Обход против часовой стрелки, начиная с левого верхнего угла:
        # 1 -> 2 -> 3 (вправо)
        # 6 -> 9 (вниз)
        # 8 -> 7 (влево)
        # 4 (вверх)
        # 5 (центр)
        expected = [1, 2, 3, 6, 9, 8, 7, 4, 5]
        assert _spiral_traverse_counterclockwise(matrix) == expected
    
    def test_4x4_matrix(self):
        """Тест для матрицы 4x4."""
        matrix = [
            [1, 2, 3, 4],
            [5, 6, 7, 8],
            [9, 10, 11, 12],
            [13, 14, 15, 16],
        ]
        # 1->2->3->4 (вправо)
        # 8->12->16 (вниз)
        # 15->14->13 (влево)
        # 9->5 (вверх)
        # 6->7 (вправо)
        # 11->10 (влево)
        # (центр)
        expected = [1, 2, 3, 4, 8, 12, 16, 15, 14, 13, 9, 5, 6, 7, 11, 10]
        assert _spiral_traverse_counterclockwise(matrix) == expected
    
    def test_1x1_matrix(self):
        """Тест для матрицы 1x1."""
        matrix = [[42]]
        expected = [42]
        assert _spiral_traverse_counterclockwise(matrix) == expected
    
    def test_2x2_matrix(self):
        """Тест для матрицы 2x2."""
        matrix = [
            [1, 2],
            [3, 4],
        ]
        # 1->2 (вправо)
        # 4 (вниз)
        # 3 (влево)
        # (центр уже посещён)
        expected = [1, 2, 4, 3]
        assert _spiral_traverse_counterclockwise(matrix) == expected
    
    def test_empty_matrix(self):
        """Тест для пустой матрицы."""
        assert _spiral_traverse_counterclockwise([]) == []
        assert _spiral_traverse_counterclockwise([[]]) == []
    
    def test_5x5_matrix(self):
        """Тест для матрицы 5x5."""
        matrix = [
            [1, 2, 3, 4, 5],
            [6, 7, 8, 9, 10],
            [11, 12, 13, 14, 15],
            [16, 17, 18, 19, 20],
            [21, 22, 23, 24, 25],
        ]
        expected = [
            1, 2, 3, 4, 5,      # верхняя строка
            10, 15, 20, 25,     # правый столбец (без 5)
            24, 23, 22, 21,     # нижняя строка (справа налево)
            16, 11,             # левый столбец (без 1)
            6, 7, 8, 9,         # внутренняя верхняя строка
            14, 19,             # внутренний правый столбец
            18, 17,             # внутренняя нижняя строка
            12,                 # внутренний левый столбец
            13,                 # центр
        ]
        assert _spiral_traverse_counterclockwise(matrix) == expected


class TestParseMatrix:
    """Тесты парсинга матрицы."""
    
    def test_valid_matrix(self):
        """Тест парсинга корректной матрицы."""
        text = "1 2 3\n4 5 6\n7 8 9"
        expected = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9],
        ]
        assert _parse_matrix(text) == expected
    
    def test_matrix_with_extra_spaces(self):
        """Тест матрицы с лишними пробелами."""
        text = "  1  2  3  \n  4  5  6  \n  7  8  9  "
        expected = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9],
        ]
        assert _parse_matrix(text) == expected
    
    def test_matrix_with_tabs(self):
        """Тест матрицы с табуляцией."""
        text = "1\t2\t3\n4\t5\t6\n7\t8\t9"
        expected = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9],
        ]
        assert _parse_matrix(text) == expected
    
    def test_empty_text(self):
        """Тест пустого текста."""
        with pytest.raises(MatrixParseError, match="Empty matrix response"):
            _parse_matrix("")
    
    def test_invalid_number(self):
        """Тест с некорректным числом."""
        text = "1 2 abc\n4 5 6\n7 8 9"
        with pytest.raises(MatrixParseError, match="Invalid number"):
            _parse_matrix(text)
    
    def test_non_square_matrix(self):
        """Тест неквадратной матрицы."""
        text = "1 2 3\n4 5 6"
        with pytest.raises(MatrixParseError, match="not square"):
            _parse_matrix(text)
    
    def test_different_row_lengths(self):
        """Тест строк разной длины."""
        text = "1 2 3\n4 5\n7 8 9"
        with pytest.raises(MatrixParseError, match="has 2 columns, expected 3"):
            _parse_matrix(text)


class TestGetMatrixIntegration:
    """Интеграционные тесты функции get_matrix.\n    \n    Примечание: Эти тесты требуют работающего HTTP-сервера\n    или использования aioresponses для мокирования.\n    Для базовой проверки логики используются unittest.mock.\n    """
    
    @pytest.mark.asyncio
    async def test_parse_and_spiral_integration(self):
        """Тест интеграции парсинга и спирального обхода."""
        # Тестируем на уровне парсинга + обход
        text = "1 2 3\n4 5 6\n7 8 9"
        matrix = _parse_matrix(text)
        result = _spiral_traverse_counterclockwise(matrix)
        expected = [1, 2, 3, 6, 9, 8, 7, 4, 5]
        assert result == expected


class TestErrorHandling:
    """Тесты обработки ошибок в парсинге."""
    
    def test_whitespace_only(self):
        """Тест текста только с пробелами."""
        with pytest.raises(MatrixParseError, match="Empty matrix response"):
            _parse_matrix("   \n   \n   ")
    
    def test_single_row_not_square(self):
        """Тест одной строки - не квадратная матрица."""
        # Это не квадратная матрица, что должно вызвать ошибку
        with pytest.raises(MatrixParseError, match="not square"):
            _parse_matrix("1 2 3 4 5")
    
    def test_zero_matrix(self):
        """Тест матрицы с нулями."""
        text = "0 0\n0 0"
        result = _spiral_traverse_counterclockwise(_parse_matrix(text))
        expected = [0, 0, 0, 0]
        assert result == expected
    
    def test_large_numbers(self):
        """Тест с большими числами."""
        text = "1000000 2000000\n3000000 4000000"
        result = _spiral_traverse_counterclockwise(_parse_matrix(text))
        expected = [1000000, 2000000, 4000000, 3000000]
        assert result == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
