"""
Section 4 - Reversal patterns
Notes: Estrategias_de_mercado.pdf, section 4.1 (page 11)

Strategy 4A  W (double bottom): low, neckline, similar low, break of the neckline -> buy
Strategy 4B  M (double top):    the mirror image -> sell short
    H = distance from the neckline to the extreme.  Target: neckline +/- H.  Stop: the last extreme.

A W must appear after a fall, so the swing before the first low has to be above the neckline by at least H/2.

Structure
---------
pattern_orders(m, side) -> list[Order]      side = +1 looks for W, side = -1 looks for M
compute() -> dict      plot() -> one real W, one real M, and both against chance
"""
from common import *


def pattern_orders(m: Market, side: int) -> list[Order]:
    s, orders = find_swings(m, 2.0), []
    for before, e1, neck, e2 in zip(s, s[1:], s[2:], s[3:]):   # e1, e2: the two extremes of the pattern
        if e2.kind != -side:
            continue
        extreme = min(e1.price, e2.price) if side > 0 else max(e1.price, e2.price)
        H = side * (neck.price - extreme)
        similar = abs(e1.price - e2.price) <= 0.35 * H         # W1, W2 and W3 of the notes
        after_move = side * (before.price - neck.price) >= 0.5 * H
        if similar and after_move:
            orders.append(Order(e2.known + 1, side, e2.price, neck.price + side * H, trigger=neck.price, expires=e2.known + 60))
    return orders


def compute() -> dict:
    ms = [load_daily(n) for n in MARKETS]
    out = {"market": ms[0]}
    for key, side in (("4A", 1), ("4B", -1)):
        rule = lambda m, side=side: run_orders(m, pattern_orders(m, side))
        out[key] = shuffle_test(rule, ms)
        ts = rule(ms[0])
        good = [t for t in ts if t.hit == 1 and t.j - t.i > 4] or ts
        out[key + "_example"] = good[len(good) // 2]
    return out


def plot(res: dict) -> None:
    m, sw = res["market"], find_swings(res["market"], 2.0)
    fig, ax = four_panels([1.55, 0.9, 1.55, 0.9])
    for col, key, name in ((0, "4A", "4A  W, rotura de la clavicular"),
                           (2, "4B", "4B  M, rotura de la clavicular")):
        t = res[key + "_example"]
        draw_trade(ax[col], m, t, [s for s in sw if s.known <= t.i][-4:]); ax[col].set_title(name)
        draw_null(ax[col + 1], res[key])
    save(fig, "s4_patterns")


if __name__ == "__main__":
    plot(compute())
