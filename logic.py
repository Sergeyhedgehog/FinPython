from datetime import date, timedelta

DAYS = 60


def rub(amount):
    return f"{amount:,.0f}".replace(",", " ") + " ₽"


def parse_number(text):
    return float(text.replace(" ", "").replace(",", "."))


def add_income(data, name, amount, day):
    data["incomes"].append({"name": name, "amount": amount, "day": day})


def add_purchase(data, name, price, after):
    if after == 0:
        data["money"] = data["money"] - price
    else:
        day = date.today() + timedelta(days=after)
        data["purchases"].append({"name": name, "price": price, "date": str(day)})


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
