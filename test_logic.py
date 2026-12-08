from datetime import date, timedelta

import logic


def new_data(money, per_day):
    return {"money": money, "per_day": per_day, "incomes": [], "purchases": []}


def test_rub():
    assert logic.rub(1500) == "1 500 ₽"


def test_parse_number():
    assert logic.parse_number("1 500") == 1500
    assert logic.parse_number("99,5") == 99.5


def test_enough_money():
    data = new_data(10000, 100)
    days, balances, broke_day = logic.make_forecast(data)
    assert broke_day is None
    assert balances[-1] == 4000


def test_money_runs_out():
    data = new_data(1000, 100)
    days, balances, broke_day = logic.make_forecast(data)
    assert broke_day == date.today() + timedelta(days=11)


def test_income_arrives_on_its_day():
    tomorrow = date.today() + timedelta(days=1)
    data = new_data(0, 0)
    logic.add_income(data, "Стипендия", 3000, tomorrow.day)
    days, balances, broke_day = logic.make_forecast(data)
    assert balances[0] == 0
    assert balances[1] == 3000


def test_purchase_already_made():
    data = new_data(1000, 0)
    logic.add_purchase(data, "Кофе", 250, 0)
    assert data["money"] == 750
    assert data["purchases"] == []


def test_planned_purchase():
    data = new_data(1000, 0)
    logic.add_purchase(data, "Куртка", 600, 3)
    days, balances, broke_day = logic.make_forecast(data)
    assert balances[2] == 1000
    assert balances[3] == 400


def test_forecast_text():
    assert logic.forecast_text([500, 300], None) == "Доживёшь! Меньше всего денег будет 300 ₽"
    assert logic.forecast_text([500, -100], date(2026, 12, 14)) == "Не доживёшь :( Деньги кончатся 14.12.2026"
