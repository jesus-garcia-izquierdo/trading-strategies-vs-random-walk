"""
Section 3 - Impulses and Fibonacci
Notes: Estrategias_de_mercado.pdf, sections 3.1 (page 8) and 3.3 (page 10)

Strategy 3A  Second impulse
    first impulse O1 -> F1 of height h, pullback to O2, buy the break of F1, stop O2, target O2 + h
    chance level: p0 = d, the fraction of the impulse that was given back
    claim to be tested: "the second impulse equals the first one 85 % of the time"
Strategy 3B  Fibo impulse
    pullback between 38.2 % and 76.4 % of h, buy when the price turns up again,
    target O1 + 1.618 h, stop at one fifth of the way (chance: 1/6)

Structure
---------
second_impulse_orders(m) / fibo_orders(m) -> list[Order]
compute() -> dict      plot() -> hits against chance (the key figure of the project)
"""
from common import *


def second_impulse_orders(m: Market, k: float = 2.0) -> list[Order]:
    s, orders = find_swings(m, k), []             # k: size a move needs to count as a swing
    for O1, F1, O2 in zip(s, s[1:], s[2:]):
        side = 1 if O2.kind == -1 else -1
        h = side * (F1.price - O1.price)                 # height of the first impulse
        d = side * (F1.price - O2.price) / h             # fraction given back
        if 0 < d < 1:                                    # d > 1 would mean that the origin was lost
            orders.append(Order(O2.known + 1, side, O2.price, O2.price + side * h, trigger=F1.price, expires=O2.known + 60, tag=d))
    return orders


def fibo_orders(m: Market) -> list[Order]:
    s, orders = find_swings(m, 2.0), []
    for O1, F1, O2 in zip(s, s[1:], s[2:]):
        side = 1 if O2.kind == -1 else -1
        h = side * (F1.price - O1.price)
        d = side * (F1.price - O2.price) / h
        i = O2.known                                     # today we learn that the pullback has ended
        target = O1.price + side * 1.618 * h
        gain = side * (target - m.close[i])
        if 0.382 <= d <= 0.764 and gain > 0 and i + 1 < len(m):
            orders.append(Order(i + 1, side, m.close[i] - side * gain / 5, target, tag=d))
    return orders


def compute() -> dict:
    ms = [load_daily(n) for n in MARKETS]
    a = lambda m: run_orders(m, second_impulse_orders(m))
    b = lambda m: run_orders(m, fibo_orders(m))
    out = {"3A": shuffle_test(a, ms), "3B": shuffle_test(b, ms), "trades": all_trades(a, ms), "market": ms[0]}
    # Does the conclusion depend on how a swing is defined? Repeat with smaller and larger swings.
    for k in (1.0, 1.5, 3.0, 4.0):
        out[f"swing_{k}"] = summarize(all_trades(lambda m, k=k: run_orders(m, second_impulse_orders(m, k)), ms))
    good = [t for t in a(ms[0]) if t.side == 1 and 8 < t.j - t.i < 60 and t.hit == 1 and 0.35 < t.tag < 0.7]
    out["example"] = good[len(good) // 2]
    return out


def plot(res: dict) -> None:
    m, t = res["market"], res["example"]
    fig, ax = plt.subplots(1, 3, figsize=(11.4, 3.5), width_ratios=[1.45, 1.15, 0.9])
    pts = [s for s in find_swings(m, 2.0) if s.known <= t.i][-3:]
    draw_trade(ax[0], m, t, pts); ax[0].set_title("3A  Segundo impulso, un caso real")
    draw_hit_vs_chance(ax[1], res["trades"], np.array([0, .3, .45, .6, .75, 1.0]))
    ax[1].axhline(85, color=RED, lw=1); ax[1].text(2, 87, "afirmado, 85 %", color=RED, fontsize=8)
    ax[1].set_xlim(0, 100); ax[1].set_ylim(0, 100); ax[1].set_title("3A  Aciertos frente al azar")
    draw_null(ax[2], res["3B"]); ax[2].set_title("3B  Fibo " + ax[2].get_title(loc="left"))
    save(fig, "s3_impulses")


if __name__ == "__main__":
    plot(compute())
