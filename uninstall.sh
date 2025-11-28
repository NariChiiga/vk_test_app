#!/bin/bash

# Скрипт удаления системы мониторинга
set -e

echo "Удаление системы мониторинга веб-приложения..."

# Проверяем права root
if [ "$EUID" -ne 0 ]; then
    echo "Пожалуйста, запустите скрипт с правами root (sudo)"
    exit 1
fi

SERVICE_NAME="app-monitor"
INSTALL_DIR="/opt/monitoring-system"

# Останавливаем и отключаем службу
if systemctl is-active --quiet $SERVICE_NAME; then
    echo "Останавливаем службу $SERVICE_NAME..."
    systemctl stop $SERVICE_NAME
fi

if systemctl is-enabled --quiet $SERVICE_NAME; then
    echo "Отключаем службу $SERVICE_NAME..."
    systemctl disable $SERVICE_NAME
fi

# Удаляем файл службы
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
if [ -f "$SERVICE_FILE" ]; then
    echo "Удаляем файл службы: $SERVICE_FILE"
    rm $SERVICE_FILE
    systemctl daemon-reload
fi

# Удаляем установленные файлы
if [ -d "$INSTALL_DIR" ]; then
    echo "Удаляем директорию установки: $INSTALL_DIR"
    rm -rf $INSTALL_DIR
fi

# Удаляем пользователя (опционально)
read -p "Удалить пользователя appmonitor? [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if id "appmonitor" &>/dev/null; then
        userdel appmonitor
        echo "Пользователь appmonitor удален"
    fi
fi

echo "Удаление завершено успешно!"