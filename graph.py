import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BLUE = "#257de0"
LIGHT_BLUE = "#cce3fd"
RED = "#dc3c3d"
LIGHT_RED = "#f8d0d0"
GRAY = "#666666"


def draw(days, balances, broke_day):
    above_zero = []
    below_zero = []
    for balance in balances:
        above_zero.append(balance >= 0)
        below_zero.append(balance < 0)

    plt.figure("Доживём ли до стипендии?", figsize=(11, 5.5))
    plt.fill_between(days, balances, 0, where=above_zero, interpolate=True, color=LIGHT_BLUE)
    plt.fill_between(days, balances, 0, where=below_zero, interpolate=True, color=LIGHT_RED)
    plt.plot(days, balances, color=BLUE, linewidth=2)
    plt.axhline(0, color=GRAY, linewidth=1)

    if broke_day is None:
        plt.title("Доживёшь! Деньги не кончатся", loc="left", fontsize=14)
    else:
        plt.axvline(broke_day, color=RED, linestyle="--", linewidth=1)
        plt.title("Не доживёшь: деньги кончатся " + broke_day.strftime("%d.%m.%Y"), loc="left", fontsize=14)

    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    plt.ticklabel_format(axis="y", style="plain", useOffset=False)
    plt.grid(axis="y", color="#e6e6e6")
    plt.ylabel("Деньги, ₽")
    plt.tight_layout()
    print("Закрой окно с графиком, чтобы продолжить")
    plt.show()
