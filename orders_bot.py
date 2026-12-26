import requests
from bs4 import BeautifulSoup
import telebot
import time
import json
import re

import os
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = int(os.environ.get("CHAT_ID"))
bot = telebot.TeleBot(BOT_TOKEN)

KEYWORDS = ["сайт", "бот", "лендинг", "парсинг", "телеграм", "монтаж", "видео"]
CATEGORIES = [41, 11]

seen_orders = set()

def get_kwork_orders():
    orders = []
    for cat in CATEGORIES:
        try:
            url = f"https://kwork.ru/projects?c={cat}"
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(url, headers=headers, timeout=10)

            match = re.search(r'window\.stateData\s*=\s*(\{.*?\});', response.text, re.DOTALL)
            if not match:
                continue

            data = json.loads(match.group(1))
            wants = data.get("wants", [])

            for want in wants:
                title = want.get("name", "")
                price = want.get("price", "Не указана")
                order_id = want.get("id")

                if any(kw.lower() in title.lower() for kw in KEYWORDS):
                    if order_id not in seen_orders:
                        seen_orders.add(order_id)
                        orders.append({
                            "title": title,
                            "price": price,
                            "id": order_id,
                            "url": f"https://kwork.ru/projects/{order_id}"
                        })
        except Exception as e:
            print(f"Ошибка: {e}")
    return orders

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Привет! Я слежу за заказами на Kwork. Буду присылать новые.")

@bot.message_handler(commands=['check'])
def check(message):
    orders = get_kwork_orders()
    if not orders:
        bot.send_message(message.chat.id, "Новых заказов нет.")
        return

    for order in orders:
        text = f"📌 {order['title']}\n💰 {order['price']}\n🔗 {order['url']}"
        bot.send_message(message.chat.id, text)

if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling(timeout=10)