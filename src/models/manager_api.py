from typing import Any

import requests


class HHManager:
    @staticmethod
    def get_hh_data(employer_ids: list[str]) -> Any:
        """Получение данных о компаниях и их вакансиях с помощью API hh.ru."""
        url = "https://api.hh.ru"
        # Параметры запроса
        params = {
            "employer_id": "1740",  # Передаем строкой, а не списком
            "per_page": 10,  # Берем поменьше для теста
        }
        headers = {
            # Иногда HH блокирует "TestApp", попробуйте этот заголовок:
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Accept": "application/json",
        }
        response = requests.get(url, params=params, headers=headers)
        data = response.json()
        return data
