#!/usr/bin/env python3
"""
Простое веб-приложение, которое возвращает "Hello World!"
Запускается на порту 8080 по умолчанию
"""

from flask import Flask
import os
import signal
import sys

app = Flask(__name__)

@app.route('/')
def hello_world():
    """Обработчик корневого пути, возвращает Hello World!"""
    return 'Hello World!'

@app.route('/health')
def health_check():
    """Эндпоинт для проверки здоровья приложения"""
    return {'status': 'healthy'}, 200

def signal_handler(sig, frame):
    """Обработчик сигналов для graceful shutdown"""
    print("Получен сигнал завершения, останавливаем приложение...")
    sys.exit(0)

if __name__ == '__main__':
    # Регистрируем обработчики сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Получаем порт из переменных окружения или используем по умолчанию
    port = int(os.getenv('APP_PORT', '8080'))
    host = os.getenv('APP_HOST', '0.0.0.0')
    
    print(f"Запуск приложения на {host}:{port}")
    app.run(host=host, port=port, debug=False)