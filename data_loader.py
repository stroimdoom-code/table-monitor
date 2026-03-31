"""Модуль для чтения и объединения CSV-файлов."""

import csv


def load_data(files: list[str]) -> list[dict]:
    """
    Чтение и объединение данных из CSV-файлов.

    Args:
        files: Список путей к CSV-файлам.

    Returns:
        Список словарей с данными из всех файлов.

    Note:
        - Пустые строки пропускаются
        - Некорректные числовые значения в поле coffee_spent приводят к пропуску строки
        - Поле coffee_spent преобразуется в int
    """
    data: list[dict] = []

    for file_path in files:
        with open(file_path, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Пропускаем пустые строки
                if not row or all(v == "" for v in row.values()):
                    continue

                # Пропускаем строки с некорректным coffee_spent
                coffee_spent = row.get("coffee_spent", "").strip()
                if not coffee_spent:
                    continue

                try:
                    row["coffee_spent"] = int(coffee_spent)
                except ValueError:
                    # Пропускаем строку с некорректным числом
                    continue

                data.append(row)

    return data
