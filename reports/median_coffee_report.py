"""Отчёт median-coffee: медианные значения по кофе."""

from statistics import median

from tabulate import tabulate

from report_generator import Report


class MedianCoffeeReport(Report):
    """Отчёт с медианными значениями по кофе."""

    def generate(self, data: list[dict]) -> str:
        """
        Генерация отчёта с медианными значениями.

        Группирует записи по полю student, для каждого студента собирает
        список всех coffee_spent, вычисляет медиану и сортирует студентов
        по убыванию медианы.

        Args:
            data: Список словарей с данными (ключи: student, coffee_spent).

        Returns:
            Строка с отформатированной таблицей.
        """
        # Группируем значения по студенту
        student_data: dict[str, list[int]] = {}
        for row in data:
            student_name = row.get("student", "").strip()
            coffee_spent = row.get("coffee_spent")

            if not student_name or coffee_spent is None:
                continue

            if student_name not in student_data:
                student_data[student_name] = []
            student_data[student_name].append(coffee_spent)

        if not student_data:
            return "Нет данных для обработки"

        # Вычисляем медианы и сортируем по убыванию
        medians = []
        for student_name, values in student_data.items():
            med_value = int(median(values))
            medians.append((student_name, med_value))

        # Сортировка по убыванию медианы
        medians.sort(key=lambda x: (-x[1], x[0]))

        # Формируем таблицу
        table_data = [[name, med] for name, med in medians]

        return tabulate(
            table_data, headers=["student", "median_coffee"], tablefmt="grid"
        )
