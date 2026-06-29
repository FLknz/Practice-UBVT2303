import json
import logging
import shutil
from datetime import datetime
from pathlib import Path


CONFIG_FILE = "config.json"


def load_config():
    """Загрузка настроек из config.json."""
    config_path = Path(CONFIG_FILE)

    if not config_path.exists():
        raise FileNotFoundError("Файл config.json не найден.")

    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def setup_logger(log_file):
    """Настройка журнала операций."""
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8"
    )


def create_backup(source_dir, backup_dir):
    """Создание резервной копии файлов."""
    source_path = Path(source_dir)
    backup_root = Path(backup_dir)

    if not source_path.exists():
        raise FileNotFoundError(f"Исходный каталог не найден: {source_path}")

    if not source_path.is_dir():
        raise NotADirectoryError(f"Источник не является каталогом: {source_path}")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = backup_root / f"backup_{timestamp}"
    backup_path.mkdir(parents=True, exist_ok=True)

    copied_files = 0
    copied_size = 0

    for item in source_path.rglob("*"):
        if item.is_file():
            relative_path = item.relative_to(source_path)
            destination = backup_path / relative_path

            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, destination)

            copied_files += 1
            copied_size += item.stat().st_size

            logging.info(f"Скопирован файл: {relative_path}")

    return backup_path, copied_files, copied_size


def main():
    try:
        config = load_config()

        source_dir = config["source_dir"]
        backup_dir = config["backup_dir"]
        log_file = config["log_file"]

        setup_logger(log_file)

        logging.info("Начало резервного копирования")

        backup_path, copied_files, copied_size = create_backup(source_dir, backup_dir)

        logging.info(f"Резервное копирование завершено успешно")
        logging.info(f"Создан каталог резервной копии: {backup_path}")
        logging.info(f"Скопировано файлов: {copied_files}")
        logging.info(f"Общий объем скопированных данных: {copied_size} байт")

        print("Резервное копирование выполнено успешно.")
        print(f"Каталог резервной копии: {backup_path}")
        print(f"Скопировано файлов: {copied_files}")
        print(f"Общий объем: {copied_size} байт")

    except Exception as error:
        print(f"Ошибка: {error}")

        try:
            logging.error(f"Ошибка при выполнении резервного копирования: {error}")
        except Exception:
            pass


if __name__ == "__main__":
    main()