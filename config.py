#!/usr/bin/env python3
"""Конфигурационный файл для системы мониторинга. Параметры могут быть переопределены через переменные окружения"""

import os

# Настройки приложения
APP_HOST = os.getenv('APP_HOST', 'localhost')
APP_PORT = int(os.getenv('APP_PORT', '8080'))
APP_URL = f"http://{APP_HOST}:{APP_PORT}"

# Настройки мониторинга
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '30'))  # Интервал проверки в секундах
TIMEOUT = int(os.getenv('TIMEOUT', '10'))  # Таймаут HTTP запроса в секундах
MAX_RESTART_ATTEMPTS = int(os.getenv('MAX_RESTART_ATTEMPTS', '3'))  # Максимальное количество попыток перезапуска
RESTART_COOLDOWN = int(os.getenv('RESTART_COOLDOWN', '60'))  # Охлаждение между перезапусками в секундах

# Настройки логирования
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', '/var/log/app-monitor.log')
MAX_LOG_SIZE = int(os.getenv('MAX_LOG_SIZE', '10485760'))  # 10MB в байтах
BACKUP_COUNT = int(os.getenv('BACKUP_COUNT', '5'))  # Количество бэкап файлов логов

# Пути и команды
APP_SCRIPT = os.getenv('APP_SCRIPT', '/opt/monitoring-system/app.py')
MONITOR_SCRIPT = os.getenv('MONITOR_SCRIPT', '/opt/monitoring-system/monitor.py')
SERVICE_NAME = os.getenv('SERVICE_NAME', 'app-monitor')