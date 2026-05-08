from models.app_exe import AppExe


def main() -> None:
    """Запуск программы"""
    app = AppExe()
    app.execute()


if __name__ == "__main__":
    main()
