#!/usr/bin/env python3
"""
Скрипт для швидкого налаштування та запуску сімейного бота.
"""
import os
import sys
import subprocess

def setup():
    print("=" * 50)
    print("  🤖 СІМЕЙНИЙ TELEGRAM БОТ — НАЛАШТУВАННЯ")
    print("=" * 50)

    # 1. Token
    print("\n📌 КРОК 1: Отримайте токен бота")
    print("   1. Відкрийте Telegram, знайдіть @BotFather")
    print("   2. Надішліть /newbot")
    print("   3. Задайте ім'я та username боту")
    print("   4. Скопіюйте токен\n")
    
    token = input("Вставте ваш BOT TOKEN: ").strip()
    if not token:
        print("❌ Токен не введено!")
        sys.exit(1)

    # 2. Anthropic API (optional)
    print("\n📌 КРОК 2: AI-помічник (необов'язково)")
    print("   Без ключа бот працює з базовими відповідями.")
    print("   Ключ можна отримати на console.anthropic.com\n")
    ai_key = input("Anthropic API ключ (Enter щоб пропустити): ").strip()

    # 3. Patch files
    bot_file = open("bot.py").read().replace("YOUR_BOT_TOKEN_HERE", token)
    open("bot.py", "w").write(bot_file)

    if ai_key:
        ai_file = open("ai_helper.py").read().replace("YOUR_ANTHROPIC_API_KEY_HERE", ai_key)
        open("ai_helper.py", "w").write(ai_file)

    # 4. Install deps
    print("\n📦 Встановлення залежностей...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    print("\n✅ Налаштування завершено!")
    print("\n🚀 Запускаємо бота...")
    print("   (Натисніть Ctrl+C щоб зупинити)\n")
    
    os.execv(sys.executable, [sys.executable, "bot.py"])

if __name__ == "__main__":
    setup()
