"""Тесты для data_loader.py."""

from data_loader import load_data


class TestLoadData:
    """Тесты для функции load_data."""

    def test_load_data_single_file(self, tmp_path):
        """Тест загрузки одного файла."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\nBob,200\n")

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_multiple_files(self, tmp_path):
        """Тест объединения нескольких файлов."""
        csv1 = tmp_path / "test1.csv"
        csv2 = tmp_path / "test2.csv"
        csv1.write_text("student,coffee_spent\nAlice,100\n")
        csv2.write_text("student,coffee_spent\nBob,200\n")

        result = load_data([str(csv1), str(csv2)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_empty_file(self, tmp_path):
        """Тест загрузки пустого файла."""
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("student,coffee_spent\n")

        result = load_data([str(csv_file)])

        assert result == []

    def test_load_data_skip_empty_rows(self, tmp_path):
        """Тест пропуска пустых строк."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\n,\nBob,200\n")

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_invalid_coffee_spent(self, tmp_path):
        """Тест пропуска строк с некорректным coffee_spent (буквы)."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text(
            "student,coffee_spent\nAlice,100\nBob,invalid\nCharlie,200\n"
        )

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Charlie", "coffee_spent": 200}

    def test_load_data_empty_coffee_spent(self, tmp_path):
        """Тест пропуска строк с пустым coffee_spent."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\nBob,\nCharlie,200\n")

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Charlie", "coffee_spent": 200}

    def test_load_data_negative_values(self, tmp_path):
        """Тест загрузки с отрицательными значениями."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,-100\nBob,200\n")

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": -100}
        assert result[1] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_whitespace_in_values(self, tmp_path):
        """Тест обработки пробелов в значениях."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,  100  \nBob, 200\n")

        result = load_data([str(csv_file)])

        assert len(result) == 2
        assert result[0] == {"student": "Alice", "coffee_spent": 100}
        assert result[1] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_single_student_single_record(self, tmp_path):
        """Тест с одним студентом и одной записью."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\n")

        result = load_data([str(csv_file)])

        assert len(result) == 1
        assert result[0] == {"student": "Alice", "coffee_spent": 100}

    def test_load_data_student_no_records(self, tmp_path):
        """Тест: студент есть, но нет записей с данными (пустой coffee_spent)."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,\nBob,\n")

        result = load_data([str(csv_file)])

        assert result == []

    def test_load_data_float_coffee_spent(self, tmp_path):
        """Тест пропуска строк с float coffee_spent."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100.5\nBob,200\n")

        result = load_data([str(csv_file)])

        # 100.5 не преобразуется в int, строка пропускается
        assert len(result) == 1
        assert result[0] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_empty_file_list(self):
        """Тест загрузки с пустым списком файлов."""
        result = load_data([])
        assert result == []

    def test_load_data_single_line_file(self, tmp_path):
        """Тест загрузки файла с одной строкой данных."""
        csv_file = tmp_path / "single.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100\n")

        result = load_data([str(csv_file)])

        assert len(result) == 1
        assert result[0] == {"student": "Alice", "coffee_spent": 100}

    def test_load_data_coffee_spent_letters(self, tmp_path):
        """Тест пропуска строки с буквенным значением coffee_spent."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,abc\nBob,200\n")

        result = load_data([str(csv_file)])

        # Строка с буквами пропускается
        assert len(result) == 1
        assert result[0] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_coffee_spent_mixed(self, tmp_path):
        """Тест пропуска строки со смешанным значением coffee_spent."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,100abc\nBob,200\n")

        result = load_data([str(csv_file)])

        # Строка со смешанным значением пропускается
        assert len(result) == 1
        assert result[0] == {"student": "Bob", "coffee_spent": 200}

    def test_load_data_student_no_coffee_records(self, tmp_path):
        """Тест: студент есть в файле, но все записи некорректны."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("student,coffee_spent\nAlice,invalid\nAlice,\nAlice,abc\n")

        result = load_data([str(csv_file)])

        # Все записи Алисы некорректны, результат пустой
        assert result == []
