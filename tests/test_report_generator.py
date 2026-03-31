"""Тесты для report_generator.py."""

import pytest

from report_generator import Report, ReportFactory, get_available_reports, get_report
from reports.dummy_report import DummyReport
from reports.median_coffee_report import MedianCoffeeReport


class TestReportAbstract:
    """Тесты для абстрактного класса Report."""

    def test_report_is_abstract(self):
        """Тест, что Report — абстрактный класс."""
        assert issubclass(Report, object)
        # Нельзя создать экземпляр абстрактного класса
        with pytest.raises(TypeError):
            Report()


class TestGetReport:
    """Тесты для функции get_report."""

    def test_get_report_median_coffee(self):
        """Тест получения отчёта median-coffee."""
        report = get_report("median-coffee")
        # get_report возвращает реализацию из reports.median_coffee_report
        assert isinstance(report, MedianCoffeeReport)

    def test_get_report_unknown(self):
        """Тест получения неизвестного отчёта."""
        with pytest.raises(KeyError):
            get_report("unknown-report")

    def test_get_report_dummy(self):
        """Тест получения dummy-отчёта."""
        report = get_report("dummy-report")
        assert isinstance(report, DummyReport)


class TestGetAvailableReports:
    """Тесты для функции get_available_reports."""

    def test_discover_reports(self):
        """Тест обнаружения отчётов."""
        reports = get_available_reports()
        assert "median-coffee" in reports
        assert "dummy-report" in reports

    def test_report_factory_get_available_reports(self):
        """Тест получения списка отчётов через фабрику."""
        reports = ReportFactory.get_available_reports()
        assert len(reports) >= 2
        assert "median-coffee" in reports
        assert "dummy-report" in reports


class TestMedianCoffeeReport:
    """Тесты для класса MedianCoffeeReport."""

    def test_median_coffee_report_empty_data(self):
        """Тест отчёта с пустыми данными."""
        report = MedianCoffeeReport()
        result = report.generate([])
        assert result == "Нет данных для обработки"

    def test_median_coffee_report_with_data(self):
        """Тест отчёта с данными."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": 100},
            {"student": "Alice", "coffee_spent": 120},
            {"student": "Bob", "coffee_spent": 150},
        ]
        result = report.generate(data)
        assert "Alice" in result
        assert "Bob" in result
        assert "110" in result  # медиана Alice
        assert "150" in result  # медиана Bob

    def test_median_coffee_report_invalid_value(self):
        """Тест отчёта с некорректными значениями."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": None},
            {"student": "Bob", "coffee_spent": 150},
        ]
        result = report.generate(data)
        assert "Bob" in result
        assert "Alice" not in result  # некорректное значение пропущено

    def test_median_coffee_report_single_student_single_record(self):
        """Тест с одним студентом и одной записью."""
        report = MedianCoffeeReport()
        data = [{"student": "Alice", "coffee_spent": 100}]
        result = report.generate(data)
        assert "Alice" in result
        assert "100" in result

    def test_median_coffee_report_even_count(self):
        """Тест с чётным количеством записей у студента."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": 100},
            {"student": "Alice", "coffee_spent": 200},
        ]
        result = report.generate(data)
        assert "Alice" in result
        # Медиана [100, 200] = 150
        assert "150" in result

    def test_median_coffee_report_math_csv(self):
        """Тест на данных из math.csv."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Алексей Смирнов", "coffee_spent": 450},
            {"student": "Алексей Смирнов", "coffee_spent": 500},
            {"student": "Алексей Смирнов", "coffee_spent": 550},
            {"student": "Дарья Петрова", "coffee_spent": 200},
            {"student": "Дарья Петрова", "coffee_spent": 250},
            {"student": "Дарья Петрова", "coffee_spent": 300},
            {"student": "Иван Кузнецов", "coffee_spent": 600},
            {"student": "Иван Кузнецов", "coffee_spent": 650},
            {"student": "Иван Кузнецов", "coffee_spent": 700},
            {"student": "Мария Соколова", "coffee_spent": 100},
            {"student": "Мария Соколова", "coffee_spent": 120},
            {"student": "Мария Соколова", "coffee_spent": 150},
        ]
        result = report.generate(data)

        # Ожидаемая сортировка по убыванию медианы:
        # Иван Кузнецов: 650
        # Алексей Смирнов: 500
        # Дарья Петрова: 250
        # Мария Соколова: 120
        assert "Иван Кузнецов" in result
        assert "Алексей Смирнов" in result
        assert "Дарья Петрова" in result
        assert "Мария Соколова" in result
        # Проверка порядка: Иван должен быть первым (медиана 650)
        lines = result.split("\n")
        ivan_pos = next(i for i, line in enumerate(lines) if "Иван Кузнецов" in line)
        alexey_pos = next(
            i for i, line in enumerate(lines) if "Алексей Смирнов" in line
        )
        darya_pos = next(i for i, line in enumerate(lines) if "Дарья Петрова" in line)
        maria_pos = next(i for i, line in enumerate(lines) if "Мария Соколова" in line)
        assert ivan_pos < alexey_pos < darya_pos < maria_pos


class TestDummyReport:
    """Тесты для класса DummyReport."""

    def test_dummy_report(self):
        """Тест dummy-отчёта."""
        report = DummyReport()
        data = [
            {"student": "Alice", "coffee_spent": 100},
            {"student": "Bob", "coffee_spent": 200},
        ]
        result = report.generate(data)
        assert result == "DummyReport: 2 записей"

    def test_dummy_report_empty(self):
        """Тест dummy-отчёта с пустыми данными."""
        report = DummyReport()
        result = report.generate([])
        assert result == "DummyReport: 0 записей"


class TestMedianCoffeeReportEdgeCases:
    """Тесты граничных случаев для MedianCoffeeReport."""

    def test_median_coffee_report_student_no_valid_records(self):
        """Тест: студент есть, но нет валидных записей (None coffee_spent)."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": None},
            {"student": "Alice", "coffee_spent": None},
        ]
        result = report.generate(data)
        assert result == "Нет данных для обработки"

    def test_median_coffee_report_odd_count(self):
        """Тест с нечётным количеством записей у студента."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": 100},
            {"student": "Alice", "coffee_spent": 200},
            {"student": "Alice", "coffee_spent": 300},
        ]
        result = report.generate(data)
        assert "Alice" in result
        # Медиана [100, 200, 300] = 200
        assert "200" in result

    def test_median_coffee_report_single_value(self):
        """Тест с единственным значением у студента."""
        report = MedianCoffeeReport()
        data = [{"student": "Alice", "coffee_spent": 500}]
        result = report.generate(data)
        assert "Alice" in result
        assert "500" in result

    def test_median_coffee_report_whitespace_in_name(self):
        """Тест с пробелами в имени студента."""
        report = MedianCoffeeReport()
        data = [
            {"student": "  Alice  ", "coffee_spent": 100},
            {"student": "Alice", "coffee_spent": 200},
        ]
        result = report.generate(data)
        # Имена с пробелами и без должны объединиться
        assert "Alice" in result

    def test_median_coffee_report_empty_student_name(self):
        """Тест с пустым именем студента."""
        report = MedianCoffeeReport()
        data = [
            {"student": "", "coffee_spent": 100},
            {"student": "Alice", "coffee_spent": 200},
        ]
        result = report.generate(data)
        assert "Alice" in result
        assert result.count("Alice") == 1  # Только одна запись

    def test_median_coffee_report_negative_values(self):
        """Тест с отрицательными значениями coffee_spent."""
        report = MedianCoffeeReport()
        data = [
            {"student": "Alice", "coffee_spent": -100},
            {"student": "Alice", "coffee_spent": 200},
            {"student": "Alice", "coffee_spent": 300},
        ]
        result = report.generate(data)
        assert "Alice" in result
        # Медиана [-100, 200, 300] = 200
        assert "200" in result

    def test_median_coffee_report_sorting_order(self):
        """Тест сортировки по убыванию медианы."""
        report = MedianCoffeeReport()
        data = [
            {"student": "A", "coffee_spent": 100},
            {"student": "B", "coffee_spent": 300},
            {"student": "C", "coffee_spent": 200},
        ]
        result = report.generate(data)
        lines = [
            line for line in result.split("\n") if "|" in line and "student" not in line
        ]
        # B (300) должен быть первым, затем C (200), затем A (100)
        assert "B" in lines[0]
        assert "C" in lines[1]
        assert "A" in lines[2]
