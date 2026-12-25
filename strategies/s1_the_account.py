"""
Section 1 - The account that every strategy shares
Notes: Estrategias_de_mercado.pdf, section 1.2 (page 3)

Question: if we enter on arbitrary days, with a stop at distance S and a target at distance B = R S,
how often do we reach the target first? Without memory the answer is p0 = S/(S+B) = 1/(1+R).

Structure
---------
orders_every(m, R, side) -> list[Order]   a new order every 5 days, no signal at all
compute()                -> dict          hit rate for R = 1, 2, 3, 5, buying and selling short
plot()                                    observed hits on top of the curve 1/(1+R)
"""
from common import *

RATIOS = (1, 2, 3, 5)


def orders_every(m: Market, R: float, side: int, step: int = 5) -> list[Order]:
    atr = average_range(m)
    # The stop is 2 average ranges away and the target R times further. The order is decided with the
    # close of day i and executed at the open of day i+1.
    return [Order(i + 1, side, m.close[i] - side * 2 * atr[i], m.close[i] + side * 2 * R * atr[i])
            for i in range(20, len(m) - 1, step)]


def compute() -> dict:
    ms = [load_daily(n) for n in MARKETS]
    out = {}
    for side in (1, -1):
        for R in RATIOS:
            rule = lambda m: run_orders(m, orders_every(m, R, side))
            out[(side, R)] = shuffle_test(rule, ms, 100)
    return dict(table=out)


def plot(res: dict) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    x = np.linspace(0.7, 5.6, 100)
    ax.plot(x, 100 / (1 + x), color=BLACK, lw=1.2, label="azar, 1/(1+R)")
    for side, col, lab in ((1, BLUE, "comprando"), (-1, RED, "vendiendo en corto")):
        h = np.array([res["table"][(side, R)]["hit"] for R in RATIOS])
        n = np.array([res["table"][(side, R)]["n"] for R in RATIOS])
        ax.errorbar(np.array(RATIOS) + 0.05 * side, 100 * h, 200 * np.sqrt(h * (1 - h) / n), fmt="o", color=col, capsize=2, ms=5, label=lab)
    ax.set_xlabel("cociente entre objetivo y stop, R = B/S"); ax.set_ylabel("objetivos alcanzados (%)")
    ax.legend()
    save(fig, "s1_the_account")


if __name__ == "__main__":
    plot(compute())
