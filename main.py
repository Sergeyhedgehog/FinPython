from datetime import date, timedelta
import graph

DAYS = 60
MENU = "\nКоманды: доход, покупка, список, график, выход\n> "
data = {
    "money": 0,
    "per_day": 0,
    "incomes": [],
    "purchases": [],
}


def rub(amount):
    return f"{amount:,.0f}".replace(",", " ") + " ₽"


def ask_number(question):
    while True:
        try:
            return float(input(question).replace(" ", "").replace(",", "."))
        except ValueError:
            print("Нужно число, например 1500")


def add_income():
    name = input("Название (например, Стипендия): ")
    amount = ask_number("Сколько приходит: ")
    day = int(ask_number("Какого числа каждого месяца (1–28): "))
    data["incomes"].append({"name": name, "amount": amount, "day": day})


def add_purchase():
    name = input("Что купил или хочешь купить: ")
    price = ask_number("Сколько стоит: ")
    after = int(ask_number("Через сколько дней (0 — уже купил, вычту из денег): "))
    if after == 0:
        data["money"] = data["money"] - price
    else:
        day = date.today() + timedelta(days=after)
        data["purchases"].append({"name": name, "price": price, "date": str(day)})


def show_list():
    print("Деньги:", rub(data["money"]), "| тратишь в день:", rub(data["per_day"]))
    for income in data["incomes"]:
        print("  +", income["name"], rub(income["amount"]), "каждое", income["day"], "число")
    for purchase in data["purchases"]:
        print("  -", purchase["name"], rub(purchase["price"]), purchase["date"])


def make_forecast(data):
    money = data["money"]
    days = [date.today()]
    balances = [money]
    broke_day = None
    for i in range(1, DAYS + 1):
        day = date.today() + timedelta(days=i)
        money = money - data["per_day"]
        for income in data["incomes"]:
            if day.day == income["day"]:
                money = money + income["amount"]
        for purchase in data["purchases"]:
            if purchase["date"] == str(day):
                money = money - purchase["price"]
        if money < 0 and broke_day is None:
            broke_day = day
        days.append(day)
        balances.append(money)
    return days, balances, broke_day


def forecast_text(balances, broke_day):
    if broke_day is None:
        return "Доживёшь! Меньше всего денег будет " + rub(min(balances))
    return "Не доживёшь :( Деньги кончатся " + broke_day.strftime("%d.%m.%Y")


def show_forecast():
    days, balances, broke_day = make_forecast(data)
    print(forecast_text(balances, broke_day))
    graph.draw(days, balances, broke_day)


if __name__ == "__main__":
    print("=== Доживём ли до стипендии? ===")
    data["money"] = ask_number("Сколько у тебя денег сейчас: ")
    data["per_day"] = ask_number("Сколько в среднем тратишь в день: ")
    while True:
        command = input(MENU).strip().lower()
        if command == "доход":
            add_income()
        elif command == "покупка":
            add_purchase()
        elif command == "список":
            show_list()
        elif command == "график":
            show_forecast()
        elif command == "выход":
            break
