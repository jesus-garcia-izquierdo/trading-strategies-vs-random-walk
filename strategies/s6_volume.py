"""
Section 6 - Volume
Notes: Estrategias_de_mercado.pdf, sections 6.1 (page 17) and 6.2 (page 18)

Strategy 6A  Breakout confirmed by volume
    close above the highest price of the last 20 days with volume 25 % above its mean -> buy
    target: one range height H, stop: H/3 (chance about 25 %). The same rule WITHOUT volume is the control.
Strategy 6B  Rotation inside the value area
    the price leaves the zone that holds 70 % of the volume of the last 20 days and closes inside again
    -> trade towards the opposite edge, stop beyond the recent extreme

Structure
---------
breakout_orders(m, volume) -> list[Order]      volume = "high", "low"
value_area(m, i, n)        -> VAL, POC, VAH, price levels and profile
rotation_orders(m)         -> list[Order]
compute() -> dict      plot() -> effect of the volume filter, one real profile, rotation against chance
"""
from common import *


def breakout_orders(m: Market, volume: str, n: int = 20) -> list[Order]:
    orders = []
    for i in range(n, len(m) - 1):
        top, bottom = m.high[i - n:i].max(), m.low[i - n:i].min()       # range of the PREVIOUS n days
        H = top - bottom
        side = 1 if m.close[i] > top else -1 if m.close[i] < bottom else 0
        if side:
            ratio = m.volume[i] / m.volume[i - n:i].mean()
            if (ratio >= 1.25) if volume == "high" else (ratio < 1.25):
                orders.append(Order(i + 1, side, m.close[i] - side * H / 3, m.close[i] + side * H))
    return orders


def value_area(m: Market, i: int, n: int = 20, bins: int = 40) -> tuple:
    """Volume profile of the n days before day i.

    With daily data we do not know at which price each share was traded, so the volume of a day is spread
    evenly between its low and its high. The value area grows from the busiest price (POC) until it holds 70 %.
    """
    lo, hi, v = m.low[i - n:i], m.high[i - n:i], m.volume[i - n:i]
    edges = np.linspace(lo.min(), hi.max(), bins + 1)
    # overlap of each day (row) with each price bin (column)
    overlap = np.clip(np.minimum(hi[:, None], edges[1:]) - np.maximum(lo[:, None], edges[:-1]), 0, None)
    prof = (v[:, None] * overlap / np.maximum(hi - lo, 1e-9)[:, None]).sum(0)
    a = b = int(prof.argmax()); total = prof[a]
    while total < 0.7 * prof.sum():
        up = prof[b + 1] if b + 1 < bins else -1.0
        down = prof[a - 1] if a > 0 else -1.0
        if up >= down: b += 1; total += up
        else: a -= 1; total += down
    centre = (edges[1:] + edges[:-1]) / 2
    return edges[a], centre[prof.argmax()], edges[b + 1], centre, prof


def rotation_orders(m: Market, n: int = 20) -> list[Order]:
    orders = []
    for i in range(n + 1, len(m) - 1):
        val, _, vah, _, _ = value_area(m, i, n)
        if m.close[i - 1] < val <= m.close[i] < vah:                     # came back from below
            orders.append(Order(i + 1, 1, m.low[i - 4:i + 1].min(), vah))
        elif m.close[i - 1] > vah >= m.close[i] > val:                   # came back from above
            orders.append(Order(i + 1, -1, m.high[i - 4:i + 1].max(), val))
    return orders


def compute() -> dict:
    ms = [load_daily(k) for k in MARKETS]
    high = lambda m: run_orders(m, breakout_orders(m, "high"))
    low = lambda m: run_orders(m, breakout_orders(m, "low"))
    rot = lambda m: run_orders(m, rotation_orders(m))
    ts = rot(ms[0])
    good = [t for t in ts if t.hit == 1 and t.side == 1 and t.j - t.i > 5]
    return {"6A": shuffle_test(high, ms), "6A_control": shuffle_test(low, ms), "6B": shuffle_test(rot, ms, 100),
            "trades": all_trades(rot, ms), "example": good[len(good) // 2], "market": ms[0]}


def plot(res: dict) -> None:
    m, t = res["market"], res["example"]
    fig, ax = plt.subplots(1, 4, figsize=(12.2, 3.6), width_ratios=[0.95, 1.5, 0.45, 1.1])
    names = ["volumen\nalto", "volumen\nnormal"]
    for j, k in enumerate(("6A", "6A_control")):
        h, n = res[k]["hit"], res[k]["n"]
        ax[0].bar(j, 100 * h, 0.55, color=(BLUE, GREY)[j]); ax[0].errorbar(j, 100 * h, 200 * np.sqrt(h * (1 - h) / n), color=BLACK, capsize=3)
        ax[0].plot([j - 0.35, j + 0.35], [100 * res[k]["p0"]] * 2, color=RED, lw=1.6)
        ax[0].text(j, 2, f"n={n}", ha="center", color="white", fontsize=8)
    ax[0].set_xticks([0, 1], names); ax[0].set_ylabel("objetivos alcanzados (%)")
    ax[0].set_title("6A  Roturas (rojo: azar)")
    val, poc, vah, centre, prof = value_area(m, t.i - 1)
    draw_trade(ax[1], m, t, pad=20); ax[1].set_title("6B  Regreso al área de valor")
    inside = (centre > val) & (centre < vah)
    ax[2].barh(centre, prof, height=centre[1] - centre[0], color=np.where(inside, BLUE, GREY), alpha=0.75)
    ax[2].set_ylim(ax[1].get_ylim()); ax[2].set_xticks([]); ax[2].set_yticks([]); ax[2].set_title("perfil")
    for y, lab in ((val, "VAL"), (poc, "POC"), (vah, "VAH")):
        ax[2].axhline(y, color=ORANGE, lw=0.8); ax[2].text(prof.max(), y, lab, fontsize=7, ha="right", va="bottom", color=ORANGE)
    draw_hit_vs_chance(ax[3], res["trades"], np.array([0, .2, .3, .4, .5, .65, 1.0])); ax[3].set_xlim(0, 80); ax[3].set_ylim(0, 80)
    ax[3].set_title("6B  Aciertos frente al azar")
    save(fig, "s6_volume")


if __name__ == "__main__":
    plot(compute())
