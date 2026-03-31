"""Dummy-отчёт для тестирования обнаружения."""

from report_generator import Report


class DummyReport(Report):
    """Тестовый отчёт для проверки обнаружения."""

    def generate(self, data: list[dict]) -> str:
        """
        Генерация dummy-отчёта.

        Args:
            data: Список словарей с данными.

        Returns:
            Строка с результатом.
        """
        return f"DummyReport: {len(data)} записей"
