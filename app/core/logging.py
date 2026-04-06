"""Настройка логирования (консоль + файл)"""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

from app.core.config import settings


def configure_logging() -> None:

    # Создаем директорию для логов, если она не существует
    # exist_ok=True - не вызывать ошибку, если директория уже есть
    os.makedirs(settings.log_dir, exist_ok=True)

    # Формируем полный путь к файлу лога (директория + имя файла)
    log_path = os.path.join(settings.log_dir, settings.log_file)

    # Получаем корневой логгер (корень иерархии всех логгеров)
    root = logging.getLogger()

    # Преобразуем строковой уровень логирования (например "INFO") в константу logging.INFO
    # Если уровень указан неверно, используем INFO по умолчанию
    level = getattr(logging, settings.log_level.upper(), logging.INFO)

    # Устанавливаем уровень логирования для корневого логгера
    root.setLevel(level)

    # Избегаем дублирования обработчиков при перезагрузке в режиме разработки
    # Если обработчики уже добавлены, выходим (не добавляем повторно)
    if root.handlers:
        return

    # Создаем форматтер для единообразного форматирования сообщений
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        # Пример: 2024-01-15 10:30:45 | INFO | app.services.user | User created
        datefmt="%Y-%m-%d %H:%M:%S",  # Формат даты и времени
    )

    # === Обработчик для вывода в консоль (stdout) ===
    console = logging.StreamHandler()
    console.setLevel(level)  # Уровень фильтрации сообщений
    console.setFormatter(formatter)  # Формат вывода

    # === Обработчик для записи в файл с ротацией ===
    # RotatingFileHandler автоматически создает новые файлы при достижении максимального размера
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=settings.log_max_bytes,  # Максимальный размер файла (по умолчанию 10 MB)
        backupCount=settings.log_backup_count,  # Количество сохраняемых архивных файлов (по умолчанию 5)
        encoding="utf-8",  # Кодировка для поддержки русских символов
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    # Добавляем оба обработчика к корневому логгеру
    root.addHandler(console)   # Логи будут выводиться в консоль
    root.addHandler(file_handler)  # Логи будут сохраняться в файл