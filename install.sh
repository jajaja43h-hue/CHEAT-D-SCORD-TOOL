#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "Cheat blox free tools kuruluyor..."
pkg update -y && pkg upgrade -y
pkg install -y python git
pip install --upgrade pip
pip install requests rich

echo "Kurulum tamamlandi! Calistirmak icin: python main.py"
