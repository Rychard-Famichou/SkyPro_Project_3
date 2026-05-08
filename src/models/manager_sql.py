from psycopg2 import sql
from psycopg2.extensions import cursor

from models.connector_sql import SQLConnector


class SQLManager(SQLConnector):
    """Базовые/системные операции с базой данных"""

    def __init__(self) -> None:
        super().__init__()
        self.target_db = "postgres"

    @SQLConnector.connection_handler(use_autocommit=True)
    def database_exists(self, cur: cursor, database_name: str) -> bool:
        """Проверяет, существует ли база данных"""
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database_name,))
        result = cur.fetchone()
        return result is not None

    @SQLConnector.connection_handler(use_autocommit=True)
    def create_database(self, cur: cursor, database_name: str) -> None:
        """Создание базы данных"""
        query = sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name))
        cur.execute(query)

    @SQLConnector.connection_handler(use_autocommit=True)
    def delete_database(self, cur: cursor, database_name: str) -> None:
        """Удаление базы данных"""
        query = sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(database_name))
        cur.execute(query)
