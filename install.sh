#!/bin/bash

# Скрипт установки системы мониторинга
set -e

echo "Установка системы мониторинга веб-приложения..."

# Проверяем права root
if [ "$EUID" -ne 0 ]; then
    echo "Пожалуйста, запустите скрипт с правами root (sudo)"
    exit 1
fi

# Директория установки
INSTALL_DIR="/opt/monitoring-system"
SERVICE_NAME="app-monitor"

# Создаем директорию для установки
echo "Создаем директорию для установки: $INSTALL_DIR"
mkdir -p $INSTALL_DIR

# Копируем файлы
echo "Копируем файлы в $INSTALL_DIR..."
cp app.py monitor.py config.py $INSTALL_DIR/

# Устанавливаем права выполнения
chmod +x $INSTALL_DIR/app.py
chmod +x $INSTALL_DIR/monitor.py
chmod +x $INSTALL_DIR/config.py

# Создаем пользователя для службы если не существует
if ! id "appmonitor" &>/dev/null; then
    echo "Создаем пользователя appmonitor..."
    useradd -r -s /bin/false appmonitor
fi

# Устанавливаем владельца файлов
chown -R appmonitor:appmonitor $INSTALL_DIR

# Создаем файл службы systemd
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
echo "Создаем файл службы systemd: $SERVICE_FILE"

cat > $SERVICE_FILE << EOF
[Unit]
Description=Application Monitor Service
After=network.target

[Service]
Type=simple
User=appmonitor
Group=appmonitor
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $INSTALL_DIR/monitor.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Перезагружаем демон systemd и включаем службу
echo "Настраиваем службу systemd..."
systemctl daemon-reload
systemctl enable $SERVICE_NAME

# Создаем директорию для логов
LOG_DIR="/var/log"
echo "Создаем директорию для логов..."
mkdir -p $LOG_DIR
chown appmonitor:appmonitor $LOG_DIR

# Устанавливаем зависимости Python
echo "Устанавливаем зависимости Python..."
pip3 install flask requests

echo ""
echo "Установка завершена успешно!"
echo ""
echo "Для запуска службы выполните:"
echo "sudo systemctl start $SERVICE_NAME"
echo ""
echo "Для просмотра логов:"
echo "sudo journalctl -u $SERVICE_NAME -f"
echo ""
echo "Конфигурационные параметры можно изменить в файле:"
echo "$INSTALL_DIR/config.py"
echo "или через переменные окружения"