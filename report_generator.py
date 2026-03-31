"""Модуль с базовым классом отчёта и фабрикой."""

import importlib
import pkgutil
from abc import ABC, abstractmethod
from pathlib import Path


class Report(ABC):
    """Абстрактный базовый класс для всех отчётов."""

    @abstractmethod
    def generate(self, data: list[dict]) -> str:
        """
        Генерация отчёта.

        Args:
            data: Список словарей с данными.

        Returns:
            Строка с отформатированной таблицей.
        """
        pass


class ReportFactory:
    """Фабрика для создания отчётов."""

    _reports: dict[str, type[Report]] = {}
    _discovered: bool = False

    @classmethod
    def register(cls, name: str, report_class: type[Report]) -> None:
        """
        Регистрация класса отчёта.

        Args:
            name: Имя отчёта.
            report_class: Класс отчёта.
        """
        cls._reports[name] = report_class

    @classmethod
    def discover_reports(cls) -> None:
        """
        Автоматическое обнаружение всех отчётов в папке reports/.

        Сканирует модули в папке reports/ и регистрирует все классы,
        наследующие Report (кроме самого Report).
        """
        if cls._discovered:
            return

        import reports

        reports_path = Path(reports.__path__[0])

        for module_info in pkgutil.iter_modules([str(reports_path)]):
            if module_info.name.startswith("_"):
                continue

            module = importlib.import_module(f"reports.{module_info.name}")

            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and issubclass(attr, Report)
                    and attr is not Report
                ):
                    # Имя отчёта: ClassName -> class-name (kebab-case)
                    # Special case: MedianCoffeeReport -> median-coffee
                    name = "".join(
                        f"-{c.lower()}" if c.isupper() else c for c in attr_name
                    ).lstrip("-")

                    # Special case для backward compatibility
                    if name == "median-coffee-report":
                        name = "median-coffee"

                    cls.register(name, attr)

        cls._discovered = True

    @classmethod
    def get_report(cls, name: str) -> Report:
        """
        Получение экземпляра отчёта по имени.

        Args:
            name: Имя отчёта.

        Returns:
            Экземпляр отчёта.

        Raises:
            KeyError: Если отчёт с таким именем не зарегистрирован.
        """
        cls.discover_reports()
        if name not in cls._reports:
            raise KeyError(f"Отчёт '{name}' не найден")
        return cls._reports[name]()

    @classmethod
    def get_available_reports(cls) -> list[str]:
        """
        Получение списка доступных отчётов.

        Returns:
            Список имён отчётов.
        """
        cls.discover_reports()
        return list(cls._reports.keys())


def get_report(report_name: str) -> Report:
    """
    Функция для получения отчёта по имени.

    Args:
        report_name: Имя отчёта.

    Returns:
        Экземпляр отчёта.

    Raises:
        KeyError: Если отчёт с таким именем не зарегистрирован.
    """
    return ReportFactory.get_report(report_name)


def get_available_reports() -> list[str]:
    """
    Функция для получения списка доступных отчётов.

    Returns:
        Список имён отчётов.
    """
    return ReportFactory.get_available_reports()
