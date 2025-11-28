#!/usr/bin/env python3
"""Скрипт мониторинга веб-приложения. Проверяет доступность приложения, логирует результаты и перезапускает при сбоях"""

import requests
import time
import logging
import subprocess
import sys
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

# Добавляем текущую директорию в путь для импорта config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import *

class ApplicationMonitor:
    def __init__(self):
        """Инициализация монитора с настройками из config.py"""
        self.setup_logging()
        self.restart_attempts = 0
        self.last_restart_time = 0
        self.app_process = None
        
    def setup_logging(self):
        """Настройка системы логирования с ротацией файлов"""
        # Создаем директорию для логов если не существует
        log_dir = os.path.dirname(LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
            
        # Настраиваем формат логов
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Настраиваем обработчик с ротацией
        handler = RotatingFileHandler(
            LOG_FILE, 
            maxBytes=MAX_LOG_SIZE, 
            backupCount=BACKUP_COUNT
        )
        handler.setFormatter(formatter)
        
        # Настраиваем логгер
        self.logger = logging.getLogger('ApplicationMonitor')
        self.logger.setLevel(getattr(logging, LOG_LEVEL))
        self.logger.addHandler(handler)
        
        # Также выводим логи в консоль для systemd
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
    def check_application(self):
        """
        Проверяет доступность веб-приложения
        Возвращает True если приложение доступно, False в противном случае
        """
        try:
            response = requests.get(f"{APP_URL}/health", timeout=TIMEOUT)
            if response.status_code == 200:
                self.logger.debug(f"Приложение доступно: {response.json()}")
                return True
            else:
                self.logger.warning(f"Приложение ответило с кодом: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ошибка при проверке приложения: {e}")
            return False
    
    def start_application(self):
        """
        Запускает веб-приложение как подпроцесс
        Возвращает объект процесса если успешно, None в противном случае
        """
        try:
            if not os.path.exists(APP_SCRIPT):
                self.logger.error(f"Файл приложения не найден: {APP_SCRIPT}")
                return None
                
            self.logger.info(f"Запуск приложения: {APP_SCRIPT}")
            process = subprocess.Popen(
                [sys.executable, APP_SCRIPT],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Даем приложению время на запуск
            time.sleep(5)
            
            if process.poll() is None:  # Процесс все еще работает
                self.logger.info("Приложение успешно запущено")
                return process
            else:
                # Получаем вывод ошибок если процесс завершился
                stdout, stderr = process.communicate()
                self.logger.error(f"Приложение завершилось: stdout={stdout}, stderr={stderr}")
                return None
                
        except Exception as e:
            self.logger.error(f"Ошибка при запуске приложения: {e}")
            return None
    
    def stop_application(self):
        """Останавливает веб-приложение"""
        if self.app_process and self.app_process.poll() is None:
            self.logger.info("Остановка приложения...")
            self.app_process.terminate()
            try:
                self.app_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.logger.warning("Принудительное завершение приложения...")
                self.app_process.kill()
                self.app_process.wait()
    
    def restart_application(self):
        """
        Перезапускает приложение с проверкой ограничений
        Возвращает True если перезапуск успешен, False в противном случае
        """
        current_time = time.time()
        
        # Проверяем ограничение по количеству попыток
        if self.restart_attempts >= MAX_RESTART_ATTEMPTS:
            self.logger.error(f"Достигнут лимит попыток перезапуска ({MAX_RESTART_ATTEMPTS})")
            return False
            
        # Проверяем ограничение по времени между перезапусками
        if current_time - self.last_restart_time < RESTART_COOLDOWN:
            self.logger.warning("Слишком частый перезапуск, пропускаем...")
            return False
            
        self.logger.info(f"Попытка перезапуска приложения ({self.restart_attempts + 1}/{MAX_RESTART_ATTEMPTS})")
        
        # Останавливаем текущее приложение
        self.stop_application()
        
        # Запускаем новое
        self.app_process = self.start_application()
        
        if self.app_process:
            self.restart_attempts += 1
            self.last_restart_time = current_time
            self.logger.info("Перезапуск приложения выполнен успешно")
            return True
        else:
            self.logger.error("Не удалось перезапустить приложение")
            return False
    
    def reset_restart_counter(self):
        """Сбрасывает счетчик попыток перезапуска при успешной работе"""
        if self.restart_attempts > 0:
            self.logger.info("Сбрасываем счетчик попыток перезапуска")
            self.restart_attempts = 0
    
    def run(self):
        """Основной цикл мониторинга"""
        self.logger.info("Запуск системы мониторинга приложения")
        
        # Первоначальный запуск приложения
        if not self.app_process:
            self.app_process = self.start_application()
        
        while True:
            try:
                # Проверяем доступность приложения
                if self.check_application():
                    self.logger.debug("Приложение работает нормально")
                    self.reset_restart_counter()
                else:
                    self.logger.warning("Приложение недоступно, attempting restart...")
                    self.restart_application()
                
                # Ждем перед следующей проверкой
                time.sleep(CHECK_INTERVAL)
                
            except KeyboardInterrupt:
                self.logger.info("Получен сигнал прерывания, останавливаем мониторинг...")
                break
            except Exception as e:
                self.logger.error(f"Неожиданная ошибка в цикле мониторинга: {e}")
                time.sleep(CHECK_INTERVAL)
        
        # Останавливаем приложение при завершении
        self.stop_application()
        self.logger.info("Система мониторинга остановлена")

if __name__ == '__main__':
    monitor = ApplicationMonitor()
    monitor.run()