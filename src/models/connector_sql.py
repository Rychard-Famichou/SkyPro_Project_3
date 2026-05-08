from functools import wraps
from typing import Callable

import psycopg2

from config import config


class SQLConnector:
    """Класс для подключения к базе данных SQL."""

    def __init__(self) -> None:
        self.params = config()

    @staticmethod
    def connection_handler(use_autocommit: bool = False) -> Callable:
        """
        Декоратор с поддержкой транзакций.
        use_autocommit=True — для системных команд (CREATE DATABASE).
        use_autocommit=False — для работы с данными (авто-COMMIT/ROLLBACK).
        """

        def decorator(method) -> Callable:
            @wraps(method)
            def wrapper(self, *args, **kwargs):
                conn = None
                db = getattr(self, "target_db", "postgres")
                try:
                    conn = psycopg2.connect(dbname=db, **self.params)

                    if use_autocommit:
                        conn.autocommit = True
                        with conn.cursor() as cur:
                            return method(self, cur, *args, **kwargs)
                    else:
                        # Контекстный менеджер соединения сделает COMMIT автоматически
                        # или ROLLBACK при ошибке
                        with conn:
                            with conn.cursor() as cur:
                                return method(self, cur, *args, **kwargs)

                except psycopg2.Error as e:
                    print(f"Ошибка в {method.__name__}: {e}")
                    return None
                finally:
                    if conn:
                        conn.close()

            return wrapper

        return decorator
