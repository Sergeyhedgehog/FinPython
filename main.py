import graph
import logic

MENU = "\nКоманды: доход, покупка, список, график, выход\n> "
data = {
    "money": 0,
    "per_day": 0,
    "incomes": [],
    "purchases": [],
}


def ask_number(question):
    while True:
        try:
            return logic.parse_number(input(question))
        except ValueError:
            print("Нужно число, например 1500")


def add_income():
    name = input("Название (например, Стипендия): ")
    amount = ask_number("Сколько приходит: ")
    day = int(ask_number("Какого числа каждого месяца (1–28): "))
    logic.add_income(data, name, amount, day)


def add_purchase():
    name = input("Что купил или хочешь купить: ")
    price = ask_number("Сколько стоит: ")
    after = int(ask_number("Через сколько дней (0 — уже купил, вычту из денег): "))
    logic.add_purchase(data, name, price, after)


def show_list():
    print("Деньги:", logic.rub(data["money"]), "| тратишь в день:", logic.rub(data["per_day"]))
    for income in data["incomes"]:
        print("  +", income["name"], logic.rub(income["amount"]), "каждое", income["day"], "число")
    for purchase in data["purchases"]:
        print("  -", purchase["name"], logic.rub(purchase["price"]), purchase["date"])


def show_forecast():
    days, balances, broke_day = logic.make_forecast(data)
    print(logic.forecast_text(balances, broke_day))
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
