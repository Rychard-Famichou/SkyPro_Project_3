import json
from typing import Callable, Optional, TypeAlias

from config import VACANCIES_JSON_FILE
from models.utils import Utils

MenuAction: TypeAlias = Optional[Callable[[], "MenuAction"]]
MenuConfig: TypeAlias = list[tuple[str, MenuAction]]


class AppExe:

    def __init__(self) -> None:
        self.util = Utils()

    def execute(self) -> None:
        """Выполнение программы"""
        print()
        print("Добро пожаловать в программу о вакансиях (Beta)")
        current_step: MenuAction = self.menu_main
        while current_step:
            current_step = current_step()
        print()
        print("Конец программы")

    @staticmethod
    def _show_and_get_choice(
        menu_config: MenuConfig, back_action: MenuAction = None, back_label: str = "Завершить работу."
    ) -> MenuAction:
        """
        Универсальный вывод меню с автоматической нумерацией.
        back_action: что вернуть при нажатии "0" (по умолчанию None для выхода).
        """
        print("Список доступных операций:")
        actions_map: dict[str, MenuAction] = {}
        for i, (label, action) in enumerate(menu_config, start=1):
            print(f"{i}. {label}")
            actions_map[str(i)] = action
        print(f"0. {back_label}")
        actions_map["0"] = back_action
        while True:
            choice = input("Введите номер операции: ").strip()
            if choice in actions_map:
                return actions_map[choice]
            print(f"Ошибка: выберите число от 0 до {len(menu_config)}.")

    def menu_main(self) -> MenuAction:
        """Меню: главное"""
        print("\n--- Меню: главное ---")
        config: MenuConfig = [("Начать работу.", self.action_prepare_data)]
        return self._show_and_get_choice(config)

    def action_prepare_data(self) -> MenuAction:
        """Метод: Подготовка данных с резервным переключением на локальный файл."""
        print()
        # employer_ids = ["1740", "3529", "15478", "787", "2180", "845", "1057", "4649269", "2393", "64174"]
        # employer_ids = ["1740"]
        # try:
        #     api_json_data = self.util.api_hh.get_hh_data(employer_ids)
        #     if not api_json_data:
        #         raise ConnectionError("API вернул пустые данные")
        #     self.util.creation_database()
        #     self.util.cust_sql.create_table1()
        #     self.util.cust_sql.create_table2()
        #     self.util.cust_sql.convert_json_to_sql(api_json_data)
        #     print("Данные успешно загружены из API.")

        # print(f"Проблема с API. Подробности в логе. Переключаюсь на тест...")
        self.util.creation_database("test_sql")
        self.util.test_sql.create_table1()
        self.util.test_sql.create_table2()
        with open(VACANCIES_JSON_FILE, "r", encoding="utf-8") as f:
            json_data = json.load(f)
        self.util.test_sql.convert_json_to_sql(json_data)
        return self.menu_data

    def menu_data(self) -> MenuAction:
        """Меню: работа с данными"""
        print("\n--- Меню: работа с данными ---")
        config: MenuConfig = [
            ("Все компании.", self.action_get_all_companies_and_vacancies_count),
            ("Все вакансии.", self.action_get_all_vacancies),
            ("Средняя зарплата.", self.action_get_avg_salary),
            ("Вакансии с зарплатой выше среднего.", self.action_get_vacancies_with_higher_salary),
            ("Поиск вакансии с целевым словом.", self.action_get_vacancies_with_keyword),
        ]
        return self._show_and_get_choice(config, back_action=self.menu_main, back_label="Назад.")

    def action_get_all_companies_and_vacancies_count(self) -> MenuAction:
        """Метод: Все компании."""
        print()
        self.util.test_sql.get_companies_and_vacancies_count()
        return self.menu_data

    def action_get_all_vacancies(self) -> MenuAction:
        """Метод: Все вакансии."""
        print()
        self.util.test_sql.get_all_vacancies()
        return self.menu_data

    def action_get_avg_salary(self) -> MenuAction:
        """Метод: Средняя зарплата."""
        print()
        self.util.test_sql.get_avg_salary()
        return self.menu_data

    def action_get_vacancies_with_higher_salary(self) -> MenuAction:
        """Метод: Вакансии с зарплатой выше среднего."""
        print()
        self.util.test_sql.get_vacancies_with_higher_salary()
        return self.menu_data

    def action_get_vacancies_with_keyword(self) -> MenuAction:
        """Метод: Поиск вакансии с целевым словом."""
        print()
        word = input("Введите слово: ").strip()
        self.util.test_sql.get_vacancies_with_keyword(word)
        return self.menu_data
