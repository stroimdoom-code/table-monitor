"""Тесты для main.py."""

import sys
from unittest.mock import MagicMock, patch

import pytest

from main import main, parse_args, validate_files


class TestParseArgs:
    """Тесты для функции parse_args."""

    def test_parse_args_valid(self):
        """Тест парсинга корректных аргументов."""
        # Сбрасываем обнаружение для чистоты теста
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "median-coffee"],
        ):
            args = parse_args()
            assert args.files == ["data/test.csv"]
            assert args.report == "median-coffee"

    def test_parse_args_multiple_files(self):
        """Тест парсинга нескольких файлов."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        with patch.object(
            sys,
            "argv",
            [
                "main.py",
                "--files",
                "data/a.csv",
                "data/b.csv",
                "--report",
                "median-coffee",
            ],
        ):
            args = parse_args()
            assert args.files == ["data/a.csv", "data/b.csv"]
            assert args.report == "median-coffee"

    def test_parse_args_missing_report(self):
        """Тест отсутствия обязательного аргумента --report."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        with patch.object(sys, "argv", ["main.py", "--files", "data/test.csv"]):
            with pytest.raises(SystemExit):
                parse_args()

    def test_parse_args_invalid_report(self):
        """Тест неверного значения --report."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "invalid-report"],
        ):
            with pytest.raises(SystemExit):
                parse_args()

    def test_parse_args_dummy_report(self):
        """Тест парсинга с dummy-отчётом."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "dummy-report"],
        ):
            args = parse_args()
            assert args.files == ["data/test.csv"]
            assert args.report == "dummy-report"


class TestValidateFiles:
    """Тесты для функции validate_files."""

    def test_validate_files_exists(self, tmp_path):
        """Тест валидации существующих файлов."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\n")

        result = validate_files([str(csv_file)])
        assert result == [str(csv_file)]

    def test_validate_files_glob_pattern(self, tmp_path):
        """Тест валидации по glob-паттерну."""
        csv1 = tmp_path / "test1.csv"
        csv2 = tmp_path / "test2.csv"
        csv1.write_text("student,coffee_spent\nAlice,100\n")
        csv2.write_text("student,coffee_spent\nBob,150\n")

        result = validate_files([str(tmp_path / "*.csv")])
        assert len(result) == 2
        assert str(csv1) in result
        assert str(csv2) in result

    def test_validate_files_not_found(self, capsys):
        """Тест несуществующего файла."""
        with pytest.raises(SystemExit) as exc_info:
            validate_files(["nonexistent.csv"])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Ошибка: файл не найден: nonexistent.csv" in captured.err

    def test_validate_files_glob_no_matches(self, capsys):
        """Тест glob-паттерна без совпадений."""
        with pytest.raises(SystemExit) as exc_info:
            validate_files(["data/*.xyz"])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Ошибка: файл не найден: data/*.xyz" in captured.err


class TestMain:
    """Тесты для функции main."""

    @patch("main.get_report")
    @patch("main.validate_files")
    @patch("main.load_data")
    def test_main_success(self, mock_load_data, mock_validate, mock_get_report, capsys):
        """Тест успешного выполнения main."""
        # Сбрасываем обнаружение
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        mock_validate.return_value = ["data/test.csv"]
        mock_load_data.return_value = [{"student": "Alice", "coffee_spent": 100}]
        mock_report = MagicMock()
        mock_report.generate.return_value = "Таблица"
        mock_get_report.return_value = mock_report

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        mock_validate.assert_called_once_with(["data/test.csv"])
        mock_load_data.assert_called_once_with(["data/test.csv"])
        mock_get_report.assert_called_once_with("median-coffee")
        mock_report.generate.assert_called_once_with(
            [{"student": "Alice", "coffee_spent": 100}]
        )
        captured = capsys.readouterr()
        assert "Таблица" in captured.out

    @patch("main.get_report")
    @patch("main.validate_files")
    def test_main_file_not_found(self, mock_validate, mock_get_report, capsys):
        """Тест обработки несуществующих файлов."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        mock_validate.side_effect = SystemExit(1)

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "nonexistent.csv", "--report", "median-coffee"],
        ):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == 1
        mock_validate.assert_called_once_with(["nonexistent.csv"])

    @patch("main.get_report")
    @patch("main.validate_files")
    @patch("main.load_data")
    def test_main_report_generation_error(
        self, mock_load_data, mock_validate, mock_get_report, capsys
    ):
        """Тест ошибки при генерации отчёта."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        mock_validate.return_value = ["data/test.csv"]
        mock_load_data.return_value = [{"student": "Alice", "coffee_spent": 100}]
        mock_report = MagicMock()
        mock_report.generate.side_effect = Exception("Ошибка генерации")
        mock_get_report.return_value = mock_report

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "median-coffee"],
        ):
            result = main()

        assert result == 1
        captured = capsys.readouterr()
        assert "Ошибка при генерации отчёта: Ошибка генерации" in captured.err

    @patch("main.get_report")
    @patch("main.validate_files")
    @patch("main.load_data")
    def test_main_empty_data(
        self, mock_load_data, mock_validate, mock_get_report, capsys
    ):
        """Тест обработки пустых данных."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        mock_validate.return_value = ["data/test.csv"]
        mock_load_data.return_value = []

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "median-coffee"],
        ):
            result = main()

        assert result == 1
        captured = capsys.readouterr()
        assert "Ошибка: нет данных для обработки" in captured.err

    @patch("main.validate_files")
    @patch("main.load_data")
    def test_main_file_read_error(self, mock_load_data, mock_validate, capsys):
        """Тест ошибки чтения файла."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        mock_validate.return_value = ["data/test.csv"]
        mock_load_data.side_effect = FileNotFoundError("File not found")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", "data/test.csv", "--report", "median-coffee"],
        ):
            result = main()

        assert result == 1
        captured = capsys.readouterr()
        assert "Ошибка чтения файла: File not found" in captured.err


class TestMainIntegration:
    """Интеграционные тесты для main."""

    def test_main_integration_single_file(self, tmp_path, capsys):
        """Интеграционный тест с одним CSV файлом."""
        # Сбрасываем обнаружение
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\nAlice,200\nBob,150\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Alice" in captured.out
        assert "Bob" in captured.out
        assert "150" in captured.out  # медиана Alice

    def test_main_integration_multiple_files(self, tmp_path, capsys):
        """Интеграционный тест с несколькими CSV файлами."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv1 = tmp_path / "test1.csv"
        csv2 = tmp_path / "test2.csv"
        csv1.write_text("student,coffee_spent\nAlice,100\n")
        csv2.write_text("student,coffee_spent\nAlice,200\nBob,150\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv1), str(csv2), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Alice" in captured.out
        assert "Bob" in captured.out

    def test_main_integration_empty_file(self, tmp_path, capsys):
        """Интеграционный тест с пустым CSV файлом."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("student,coffee_spent\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 1
        captured = capsys.readouterr()
        assert "нет данных для обработки" in captured.err

    def test_main_integration_invalid_coffee_spent(self, tmp_path, capsys):
        """Интеграционный тест с некорректными данными."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,invalid\nBob,150\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Bob" in captured.out
        assert "Alice" not in captured.out  # пропущено некорректное значение

    def test_main_integration_dummy_report(self, tmp_path, capsys):
        """Интеграционный тест с dummy-отчётом."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\nBob,200\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "dummy-report"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "DummyReport: 2 записей" in captured.out


class TestMainEdgeCases:
    """Тесты граничных случаев для main."""

    def test_main_empty_file_list(self, capsys):
        """Тест с пустым списком файлов (argparse не пропустит)."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        # Пустой список файлов не пройдёт argparse
        with patch.object(
            sys,
            "argv",
            ["main.py", "--report", "median-coffee"],
        ):
            with pytest.raises(SystemExit):
                parse_args()

    def test_main_single_line_file(self, tmp_path, capsys):
        """Тест с файлом, содержащим одну строку данных."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "single.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Alice" in captured.out
        assert "100" in captured.out

    def test_main_student_no_valid_records(self, tmp_path, capsys):
        """Тест: студент есть, но нет валидных записей."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,invalid\nAlice,\n")

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        # Нет валидных данных
        assert result == 1
        captured = capsys.readouterr()
        assert "нет данных для обработки" in captured.err

    def test_main_all_invalid_coffee_spent(self, tmp_path, capsys):
        """Тест: все значения coffee_spent некорректны."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text(
            "student,coffee_spent\nAlice,abc\nBob,xyz\nCharlie,123abc\n"
        )

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        # Все значения некорректны, нет данных
        assert result == 1
        captured = capsys.readouterr()
        assert "нет данных для обработки" in captured.err

    def test_main_mixed_valid_invalid_coffee_spent(self, tmp_path, capsys):
        """Тест: смесь валидных и невалидных coffee_spent."""
        from report_generator import ReportFactory

        ReportFactory._discovered = False
        ReportFactory._reports = {}

        csv_file = tmp_path / "test.csv"
        csv_file.write_text(
            "student,coffee_spent\nAlice,100\nBob,invalid\nCharlie,200\n"
        )

        with patch.object(
            sys,
            "argv",
            ["main.py", "--files", str(csv_file), "--report", "median-coffee"],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        # Только валидные записи
        assert "Alice" in captured.out
        assert "Charlie" in captured.out
        assert "Bob" not in captured.out
