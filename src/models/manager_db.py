from typing import Any

from psycopg2.extensions import cursor

from models.connector_sql import SQLConnector


class DBManager(SQLConnector):
    """Клиентские операции с базой данных"""

    def __init__(self, db_name: str) -> None:
        super().__init__()
        self.target_db = db_name

    @SQLConnector.connection_handler()
    def create_table1(self, cur: cursor) -> None:
        """Создание таблицы 'Компании'"""
        CREATE_TABLE_QUERY = """CREATE TABLE IF NOT EXISTS companies (company_id SERIAL PRIMARY KEY,
                                                                      company_name VARCHAR(100) NOT NULL UNIQUE,
            vacancies_count INTEGER DEFAULT 0 CHECK (vacancies_count >= 0));"""
        cur.execute(CREATE_TABLE_QUERY)
        print("Таблица 'Компании' успешно создана.")

    @SQLConnector.connection_handler()
    def create_table2(self, cur: cursor) -> None:
        """Создание таблицы 'Вакансии'"""
        CREATE_TABLE_QUERY = """CREATE TABLE IF NOT EXISTS vacancies (vacancies_id SERIAL PRIMARY KEY,
            company_id integer NOT NULL REFERENCES companies(company_id),
                                                                      vacancies_name VARCHAR(100) NOT NULL,
            salary_from INTEGER NOT NULL, salary_to INTEGER NOT NULL, alternate_url VARCHAR(100) NOT NULL);"""
        cur.execute(CREATE_TABLE_QUERY)
        print("Таблица 'Вакансии' успешно создана.")

    @SQLConnector.connection_handler()
    def convert_json_to_sql(self, cur: cursor, data: dict[str, Any]) -> None:
        items = data.get("items", [])
        companies_data = {}
        for item in items:
            emp = item["employer"]
            emp_id = emp["id"]
            if emp_id not in companies_data:
                companies_data[emp_id] = {"name": emp["name"], "count": 0}
            companies_data[emp_id]["count"] += 1
        hh_to_db_id = {}
        for hh_id, info in companies_data.items():
            cur.execute(
                """INSERT INTO companies (company_name, vacancies_count)
                   VALUES (%s, %s) ON CONFLICT (company_name) DO
                UPDATE SET vacancies_count = companies.vacancies_count + EXCLUDED.vacancies_count
                    RETURNING company_id""",
                (info["name"], info["count"]),
            )
            hh_to_db_id[hh_id] = cur.fetchone()[0]
        for item in items:
            salary = item.get("salary") or {}
            cur.execute(
                """INSERT INTO vacancies (company_id, vacancies_name, salary_from, salary_to, alternate_url)
                   VALUES (%s, %s, %s, %s, %s)""",
                (
                    hh_to_db_id[item["employer"]["id"]],
                    item["name"],
                    salary.get("from") or 0,
                    salary.get("to") or 0,
                    item["alternate_url"],
                ),
            )
        print(f"Загружено вакансий: {len(items)}. Компаний обработано: {len(companies_data)}")

    @SQLConnector.connection_handler()
    def get_companies_and_vacancies_count(self, cur: cursor) -> None:
        """получает список всех компаний и количество вакансий у каждой компании."""
        try:
            query = "SELECT company_name, vacancies_count FROM public.companies ORDER BY company_name ASC"
            cur.execute(query)
            rows = cur.fetchall()
            for row in rows:
                name, count = row
                print(f"Компания: {name} | Вакансий: {count}")
        except Exception as e:
            print(f"Ошибка при работе с базой данных: {e}")

    @SQLConnector.connection_handler()
    def get_all_vacancies(self, cur: cursor) -> None:
        """получает список всех вакансий с указанием названия компании,
        названия вакансии и зарплаты и ссылки на вакансию."""
        try:
            query = (
                "SELECT company_name, vacancies_name, salary_from, salary_to, alternate_url "
                "FROM public.companies "
                "JOIN public.vacancies ON public.companies.company_id = public.vacancies.company_id "
                "ORDER BY vacancies_name, company_name"
            )
            cur.execute(query)
            rows = cur.fetchall()
            print(f"Найдено вакансий: {len(rows)}")
            for row in rows:
                company, vacancies, salary_from, salary_to, alternate_url = row
                print(
                    f"Компания: {company} | Вакансия: {vacancies} | Зарплата_мин: {salary_from}"
                    f" | Зарплата_макс: {salary_to} | Ссылка: {alternate_url}"
                )
        except Exception as e:
            print(f"Ошибка при работе с базой данных: {e}")

    @SQLConnector.connection_handler()
    def get_avg_salary(self, cur: cursor) -> None:
        """получает среднюю зарплату по вакансиям."""
        try:
            query = "SELECT AVG(salary_from), AVG(salary_to) FROM public.vacancies"
            cur.execute(query)
            rows = cur.fetchall()
            print("Среднее значение зарплат:")
            for row in rows:
                salary_from_avg, salary_to_avg = row
                print(f"Зарплата_мин: {salary_from_avg} | Зарплата_макс: {salary_to_avg}")
        except Exception as e:
            print(f"Ошибка при работе с базой данных: {e}")

    @SQLConnector.connection_handler()
    def get_vacancies_with_higher_salary(self, cur: cursor) -> None:
        """получает список всех вакансий, у которых зарплата выше средней по всем вакансиям."""
        try:
            query = (
                "SELECT company_name, vacancies_name, salary_from, salary_to, alternate_url "
                "FROM public.companies "
                "JOIN public.vacancies ON public.companies.company_id = public.vacancies.company_id "
                "WHERE salary_from > (SELECT AVG(salary_from) FROM public.vacancies) "
                "AND salary_to > (SELECT AVG(salary_to) FROM public.vacancies) "
                "ORDER BY vacancies_name, company_name"
            )
            cur.execute(query)
            rows = cur.fetchall()
            print(f"Найдено вакансий: {len(rows)}")
            for row in rows:
                company, vacancies, salary_from, salary_to, alternate_url = row
                print(
                    f"Компания: {company} | Вакансия: {vacancies} | Зарплата_мин: {salary_from}"
                    f" | Зарплата_макс: {salary_to} | Ссылка: {alternate_url}"
                )
        except Exception as e:
            print(f"Ошибка при работе с базой данных: {e}")

    @SQLConnector.connection_handler()
    def get_vacancies_with_keyword(self, cur: cursor, word: str) -> None:
        """получает список всех вакансий, в названии которых содержатся переданные в метод слова, например python."""
        try:
            query = (
                "SELECT company_name, vacancies_name, salary_from, salary_to, alternate_url "
                "FROM public.companies "
                "JOIN public.vacancies ON public.companies.company_id = public.vacancies.company_id "
                "WHERE vacancies_name ILIKE %s "
                "ORDER BY vacancies_name, company_name, salary_from"
            )
            cur.execute(query, (f"%{word}%",))
            rows = cur.fetchall()
            if not rows:
                print(f"По запросу '{word}' ничего не найдено.")
            else:
                print(f"Найдено вакансий: {len(rows)}")
                for row in rows:
                    company, vacancies, salary_from, salary_to, alternate_url = row
                    print(
                        f"Компания: {company} | Вакансия: {vacancies} | Зарплата_мин: {salary_from}"
                        f" | Зарплата_макс: {salary_to} | Ссылка: {alternate_url}"
                    )
        except Exception as e:
            print(f"Ошибка при работе с базой данных: {e}")
