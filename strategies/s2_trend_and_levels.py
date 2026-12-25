"""
Section 2 - Trend and levels
Notes: Estrategias_de_mercado.pdf, sections 2.1 (page 4) and 2.3 (page 6)

Strategy 2A  Dow trend following   bets on PERSISTENCE
    two rising highs and two rising lows -> buy above the last high, stop under the last low
Strategy 2B  False break           bets on REVERSION
    the price pierces a previous low during the day but closes above it -> buy, target the last high

Both are also applied upside down (short trades).

Structure
---------
trend_orders(m) / false_break_orders(m) -> list[Order]
compute() -> dict with the shuffle test of each one and one example trade
plot()    -> example trade, and position among the shuffled histories
"""
from common import *


def trend_orders(m: Market) -> list[Order]:
    """The target is placed at the same distance as the stop, so chance is close to 50 %."""
    s, orders = find_swings(m, 2.0), []
    for a, b, c, d in zip(s, s[1:], s[2:], s[3:]):       # four consecutive swings, alternating high and low
        side = 1 if d.kind == -1 else -1                 # last confirmed swing is a low -> we look for a purchase
        # with side = +1:  a = high 1, b = low 1, c = high 2, d = low 2 ... wait for the break of high 2
        if side * (c.price - a.price) > 0 and side * (d.price - b.price) > 0:
            risk = side * (c.price - d.price)
            orders.append(Order(d.known + 1, side, d.price, c.price + side * risk, trigger=c.price, expires=d.known + 60))
    return orders


def false_break_orders(m: Market) -> list[Order]:
    s, orders = find_swings(m, 2.0), []
    for high, low in zip(s, s[1:]):                      # two consecutive swings; `low` is the level we watch
        side = 1 if low.kind == -1 else -1
        for i in range(low.known + 1, min(low.known + 60, len(m) - 1)):
            extreme = m.low[i] if side > 0 else m.high[i]
            if side * (extreme - low.price) < 0:         # the level is pierced for the first time
                if side * (m.close[i] - low.price) > 0:  # ... and the close comes back: false break
                    orders.append(Order(i + 1, side, extreme, high.price))
                break                                    # either way, the level has been used
    return orders


def compute() -> dict:
    ms = [load_daily(n) for n in MARKETS]
    out = {}
    for key, rule in (("2A", trend_orders), ("2B", false_break_orders)):
        engine = lambda m, rule=rule: run_orders(m, rule(m))
        out[key] = shuffle_test(engine, ms)
        good = [t for t in engine(ms[0]) if t.side == 1 and 8 < t.j - t.i < 60 and t.hit == 1]
        out[key + "_example"] = good[len(good) // 2]     # a winning trade from the middle of the sample, only to illustrate
    return dict(out, market=ms[0])


def plot(res: dict) -> None:
    m, sw = res["market"], find_swings(res["market"], 2.0)
    fig, ax = four_panels([1.55, 0.9, 1.55, 0.9])
    for col, key, name in ((0, "2A", "2A  Tendencia de Dow, rotura del máximo"),
                           (2, "2B", "2B  Falsa rotura de un mínimo")):
        t = res[key + "_example"]
        pts = [s for s in sw if s.known <= t.i][-4:]
        draw_trade(ax[col], m, t, pts); ax[col].set_title(name)
        draw_null(ax[col + 1], res[key])
    save(fig, "s2_trend_and_levels")


if __name__ == "__main__":
    plot(compute())
