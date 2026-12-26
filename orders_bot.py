import os
import json
import re
import requests
import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

import os
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = int(os.environ.get("CHAT_ID"))
bot = telebot.TeleBot(BOT_TOKEN)

KEYWORDS = ["сайт", "бот", "лендинг", "парсинг", "телеграм", "монтаж", "видео"]
CATEGORIES = [41, 11]
seen_orders = set()

def main_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("Посмотреть заказы"))
    return markup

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
                            "url": f"https://kwork.ru/projects/{order_id}"
                        })
        except Exception as e:
            print(f"Ошибка: {e}")
    return orders

def send_orders(chat_id):
    orders = get_kwork_orders()
    if not orders:
        bot.send_message(chat_id, "📭 Новых заказов нет.", reply_markup=main_keyboard())
        return
    for order in orders:
        text = f"📌 {order['title']}\n💰 {order['price']}\n🔗 {order['url']}"
        bot.send_message(chat_id, text)

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привет! 👋 Я бот-охотник за заказами Kwork.\nНажми кнопку ниже, чтобы проверить заказы:",
        reply_markup=main_keyboard()
    )

@bot.message_handler(func=lambda message: message.text == "Посмотреть заказы")
def check_button(message):
    send_orders(message.chat.id)

@bot.message_handler(commands=['check'])
def check_cmd(message):
    send_orders(message.chat.id)

@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.send_message(
        message.chat.id,
        "Нажми кнопку ниже, чтобы посмотреть заказы:",
        reply_markup=main_keyboard()
    )
if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling(timeout=10)