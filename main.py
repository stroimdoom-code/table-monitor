#!/usr/bin/env python3
"""Точка входа для скрипта обработки CSV с отчётами по кофе."""

import argparse
import glob
import sys

from data_loader import load_data
from report_generator import get_report


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""
    from report_generator import get_available_reports

    parser = argparse.ArgumentParser(description="Обработка CSV с отчётами по кофе")
    parser.add_argument(
        "--files",
        nargs="+",
        required=True,
        help="Путь к CSV файлам (поддерживает glob-паттерны)",
    )
    parser.add_argument(
        "--report",
        required=True,
        choices=get_available_reports(),
        help="Тип отчёта",
    )
    return parser.parse_args()


def validate_files(file_patterns: list[str]) -> list[str]:
    """
    Валидация и раскрытие glob-паттернов файлов.

    Args:
        file_patterns: Список паттернов или путей к файлам.

    Returns:
        Список существующих файлов.

    Raises:
        SystemExit: Если файл не найден.
    """
    csv_files = []
    for pattern in file_patterns:
        matched = glob.glob(pattern)
        if not matched:
            print(f"Ошибка: файл не найден: {pattern}", file=sys.stderr)
            sys.exit(1)
        csv_files.extend(matched)
    return csv_files


def main() -> int:
    """Основная функция."""
    args = parse_args()

    # Валидация файлов
    csv_files = validate_files(args.files)

    # Загрузка данных
    try:
        data = load_data(csv_files)
    except FileNotFoundError as e:
        print(f"Ошибка чтения файла: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Ошибка при загрузке данных: {e}", file=sys.stderr)
        return 1

    # Проверка на пустые данные
    if not data:
        print("Ошибка: нет данных для обработки", file=sys.stderr)
        return 1

    # Получение и генерация отчёта
    try:
        report = get_report(args.report)
        result = report.generate(data)
        print(result)
        return 0
    except KeyError:
        print(f"Ошибка: неизвестный тип отчёта '{args.report}'", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Ошибка при генерации отчёта: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
