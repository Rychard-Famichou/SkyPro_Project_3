import json

import pandas as pd
from sqlalchemy import create_engine

from config import VACANCIES_JSON_FILE
from models.manager_api import HHManager
from models.manager_db import DBManager
from models.manager_sql import SQLManager


class Utils:
    def __init__(self) -> None:
        self.std_sql = SQLManager()
        self.cust_sql = DBManager("work_db")
        self.test_sql = DBManager("test_sql")
        self.api_hh = HHManager()

    def creation_database(self, db_name: str = "work_db") -> None:
        """Подготовка базы данных к работе."""
        if not self.std_sql.database_exists(db_name):
            self.std_sql.create_database(db_name)
            print(f"База данных '{db_name}' успешно создана.")
        else:
            self.std_sql.delete_database(db_name)
            print(f"База данных '{db_name}' успешно удалена.")
            self.std_sql.create_database(db_name)
            print(f"База данных '{db_name}' успешно создана.")

    @staticmethod
    def convert_json_to_sql_test() -> None:
        with open(VACANCIES_JSON_FILE, "r", encoding="utf-8") as f:
            json_data = json.load(f)
        df = pd.json_normalize(json_data["items"], sep="_")
        columns_to_keep_v = ["name", "salary_from", "salary_to", "employer_name", "alternate_url"]
        columns_to_keep_c = ["employer_name"]
        df_final_v = df[columns_to_keep_v]
        df_final_c = df[columns_to_keep_c]
        engine = create_engine("postgresql://postgres:admin@localhost:5432/work_db")
        df_final_v.to_sql("vacancies", con=engine, if_exists="replace", index=False)
        df_final_c.to_sql("companies", con=engine, if_exists="replace", index=False)
        print("Данные успешно загружены!")
