import io
import warnings
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import telebot

import graph
from main import rub, make_forecast, forecast_text

plt.switch_backend("Agg")
warnings.filterwarnings("ignore", "FigureCanvasAgg is non-interactive")

TOKEN = (Path(__file__).parent / "token.txt").read_text().strip()

bot = telebot.TeleBot(TOKEN, threaded=False)
users = {}
drafts = {}

menu = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
menu.row("Доход", "Покупка")
menu.row("Список", "График")


def say(message, text):
    bot.send_message(message.chat.id, text, reply_markup=menu)


def ask(message, question, next_step):
    bot.send_message(message.chat.id, question)
    bot.register_next_step_handler(message, next_step)


def read_number(message, same_step):
    try:
        return float(message.text.replace(" ", "").replace(",", "."))
    except (ValueError, AttributeError):
        ask(message, "Нужно число, например 1500", same_step)
        return None


@bot.message_handler(commands=["start"])
def start(message):
    users[message.chat.id] = {"money": 0, "per_day": 0, "incomes": [], "purchases": []}
    ask(message, "Доживём ли до стипендии?\n\nСколько у тебя денег сейчас?", save_money)


def save_money(message):
    number = read_number(message, save_money)
    if number is None:
        return
    users[message.chat.id]["money"] = number
    ask(message, "Сколько в среднем тратишь в день?", save_per_day)


def save_per_day(message):
    number = read_number(message, save_per_day)
    if number is None:
        return
    users[message.chat.id]["per_day"] = number
    say(message, "Готово! Выбирай команду на кнопках внизу.")


def income_name(message):
    drafts[message.chat.id] = {"name": message.text}
    ask(message, "Сколько приходит?", income_amount)


def income_amount(message):
    number = read_number(message, income_amount)
    if number is None:
        return
    drafts[message.chat.id]["amount"] = number
    ask(message, "Какого числа каждого месяца (1–28)?", income_day)


def income_day(message):
    number = read_number(message, income_day)
    if number is None:
        return
    income = drafts[message.chat.id]
    income["day"] = int(number)
    users[message.chat.id]["incomes"].append(income)
    say(message, "Добавил доход: " + income["name"])


def purchase_name(message):
    drafts[message.chat.id] = {"name": message.text}
    ask(message, "Сколько стоит?", purchase_price)


def purchase_price(message):
    number = read_number(message, purchase_price)
    if number is None:
        return
    drafts[message.chat.id]["price"] = number
    ask(message, "Через сколько дней? (0 — уже купил, вычту из денег)", purchase_day)


def purchase_day(message):
    after = read_number(message, purchase_day)
    if after is None:
        return
    data = users[message.chat.id]
    purchase = drafts[message.chat.id]
    if after == 0:
        data["money"] = data["money"] - purchase["price"]
        say(message, "Вычел из денег. Осталось " + rub(data["money"]))
    else:
        purchase["date"] = str(date.today() + timedelta(days=int(after)))
        data["purchases"].append(purchase)
        say(message, "Запланировал на " + purchase["date"])


def show_list(message):
    data = users[message.chat.id]
    text = f"Деньги: {rub(data['money'])}\nТратишь в день: {rub(data['per_day'])}"
    for income in data["incomes"]:
        text = text + f"\n+ {income['name']} {rub(income['amount'])}, каждое {income['day']} число"
    for purchase in data["purchases"]:
        text = text + f"\n− {purchase['name']} {rub(purchase['price'])}, {purchase['date']}"
    say(message, text)


def show_forecast(message):
    days, balances, broke_day = make_forecast(users[message.chat.id])
    graph.draw(days, balances, broke_day)
    picture = io.BytesIO()
    plt.savefig(picture, format="png")
    plt.close("all")
    picture.seek(0)
    text = forecast_text(balances, broke_day)
    bot.send_photo(message.chat.id, picture, caption=text, reply_markup=menu)


@bot.message_handler(content_types=["text"])
def on_command(message):
    if message.chat.id not in users:
        bot.send_message(message.chat.id, "Нажми /start")
        return
    command = message.text.lower()
    if command == "доход":
        ask(message, "Как назвать доход? (например, Стипендия)", income_name)
    elif command == "покупка":
        ask(message, "Что купил или хочешь купить?", purchase_name)
    elif command == "список":
        show_list(message)
    elif command == "график":
        show_forecast(message)
    else:
        say(message, "Выбирай команду на кнопках внизу")


print("Бот запущен. Напиши ему в Telegram /start")
bot.infinity_polling()
