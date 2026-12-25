"""
common.py - Tools shared by every section
=========================================

What is in this file
--------------------
1. DATA      load_daily(), load_monthly()      real prices
2. NULL      shuffled_market()                 the same market without memory
3. SWINGS    find_swings()                     turning points, without looking ahead
4. TRADES    Order -> run_orders() -> Trade    one engine for all the strategies
5. SUMMARY   summarize(), shuffle_test()       hit rate against chance
6. PLOTS     colours, language and saving

Data types, and why each one is used
------------------------------------
Market  : dataclass holding one 1D np.ndarray per column (open, high, low, close, volume).
          The loops read one number at a time, and an array is much faster than a DataFrame for that.
Swing   : small dataclass. A turning point needs four labelled values, and `s.price` is easier
          to read than `s[2]`.
Order   : what the rule decides (side, entry, stop, target). It never contains the future.
Trade   : what the market did with that order.
list    : orders and trades are lists, because we do not know how many there will be.

Logic of the whole project
--------------------------
real prices -> rule -> orders -> engine -> trades -> hit rate p  \
                                                                  -> is p larger than chance?
shuffled prices -> same rule -> same engine -> trades -> chance  /
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import matplotlib
matplotlib.use("Agg")                      # draw to files, no window needed (the lessons show the files)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COST = 0.0005                              # round-trip cost, 0.05 % of the price
SEED = 2026                                # same seed, same results
MARKETS = {"S&P 500": "sp500", "Nasdaq": "nasdaq"}


# ---------------------------------------------------------------- 1. DATA
@dataclass
class Market:
    """Daily bars of one market. Every array has the same length."""
    name: str
    dates: np.ndarray                      # datetime64, only used in plots
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray

    def __len__(self) -> int:
        return len(self.close)


def load_daily(name: str) -> Market:
    """Daily S&P 500 or Nasdaq, 1999-2018. The data ship with the `arch` package."""
    import importlib
    df = importlib.import_module(f"arch.data.{MARKETS[name]}").load()
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "Volume"))
    # A few raw bars have an open slightly outside [low, high]. The bar must contain its own open.
    return Market(name, df.index.to_numpy(), o, np.maximum.reduce([h, o, c]), np.minimum.reduce([l, o, c]), c, v)


def period(m: Market, start: str, end: str) -> Market:
    """The part of a market between two dates, to examine a rule in different periods."""
    k = (m.dates >= np.datetime64(start)) & (m.dates < np.datetime64(end))
    return Market(m.name, m.dates[k], m.open[k], m.high[k], m.low[k], m.close[k], m.volume[k])


def load_monthly() -> pd.DataFrame:
    """Monthly US data (Shiller) with gold, all converted to REAL total-return indices.

    stocks : price plus reinvested dividends, divided by consumer prices
    bonds  : a 10-year bond bought at par every month and revalued one month later
             with the bond formula (it uses the long interest rate column)
    gold   : price divided by consumer prices
    """
    d = pd.read_csv(ROOT / "data/shiller_sp500_monthly.csv", parse_dates=["Date"], index_col="Date")
    d = d[d["Dividend"] > 0]               # the most recent months still have no dividend
    cpi = d["Consumer Price Index"]
    out = pd.DataFrame(index=d.index)
    # stocks: the dividend column is annual, so one month pays 1/12 of it
    gross = (d["SP500"] + d["Dividend"] / 12) / d["SP500"].shift(1)
    out["stocks"] = (gross * cpi.shift(1) / cpi).fillna(1).cumprod()
    # bonds: price today of a bond issued last month with coupon y0, when the market now asks y1
    y0, y1 = d["Long Interest Rate"].shift(1) / 100, d["Long Interest Rate"] / 100
    n = 10 - 1 / 12                        # years left after one month
    price = y0 * (1 - (1 + y1) ** -n) / y1 + (1 + y1) ** -n
    out["bonds"] = ((price + y0 / 12) * cpi.shift(1) / cpi).fillna(1).cumprod()
    gold = pd.read_csv(ROOT / "data/gold_monthly.csv", parse_dates=["Date"], index_col="Date")["Price"]
    out["gold"] = gold.reindex(d.index) / cpi
    out["price"] = d["Real Price"]         # real price without dividends, used to detect falls
    return out


def average_range(m: Market, n: int = 20) -> np.ndarray:
    """Average true range of the last n bars: the usual size of one day's move.

    Distances are measured in these units, so that the same rule makes sense in a calm
    year and in a violent one. The first n values are NaN (not enough history).
    """
    prev = np.r_[m.close[0], m.close[:-1]]
    tr = np.maximum(m.high, prev) - np.minimum(m.low, prev)
    c = np.cumsum(np.r_[0.0, tr])
    out = np.full(len(m), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


# ---------------------------------------------------------------- 2. NULL
def shuffled_market(m: Market, rng: np.random.Generator) -> Market:
    """The same days in random order.

    Each day is written relative to the previous close (gap, high, low, close, volume), the days
    are permuted, and the price is rebuilt. The new market has the same total return, the same
    volatility and the same extreme days. The only thing it has lost is MEMORY, which is exactly
    what a chart pattern needs in order to work.
    """
    prev = np.r_[m.open[0], m.close[:-1]]
    k = rng.permutation(len(m))
    close = m.open[0] * np.cumprod((m.close / prev)[k])
    base = np.r_[m.open[0], close[:-1]]
    return Market(m.name, m.dates, base * (m.open / prev)[k], base * (m.high / prev)[k],
                  base * (m.low / prev)[k], close, m.volume[k])


# ---------------------------------------------------------------- 3. SWINGS
@dataclass
class Swing:
    kind: int                              # +1 swing high, -1 swing low
    i: int                                 # bar of the extreme
    price: float
    known: int                             # bar at which we FIND OUT that it was an extreme


def find_swings(m: Market, k: float = 2.0) -> list[Swing]:
    """Zigzag. A high is confirmed when the price has fallen k average ranges from it.

    `known` is always later than `i`. Using a swing before `known` would be looking at the future,
    the most common mistake when chart patterns are tested.
    """
    atr = average_range(m)
    hi, lo, rng_ = m.high.tolist(), m.low.tolist(), atr.tolist()
    swings: list[Swing] = []
    start = 20
    d, ext, ie = 0, 0.0, start             # d: direction of the current leg, 0 = still unknown
    top, bot, it, ib = hi[start], lo[start], start, start
    for i in range(start + 1, len(m)):
        step = k * rng_[i]
        if d == 0:                         # first leg: wait until one side moves enough
            if hi[i] > top: top, it = hi[i], i
            if lo[i] < bot: bot, ib = lo[i], i
            if hi[i] - bot > step and ib < i: d, ext, ie = 1, hi[i], i
            elif top - lo[i] > step and it < i: d, ext, ie = -1, lo[i], i
        elif d == 1:                       # rising leg: update the high or confirm it
            if hi[i] >= ext: ext, ie = hi[i], i
            elif ext - lo[i] > step:
                swings.append(Swing(1, ie, ext, i)); d, ext, ie = -1, lo[i], i
        else:                              # falling leg, the mirror image
            if lo[i] <= ext: ext, ie = lo[i], i
            elif hi[i] - ext > step:
                swings.append(Swing(-1, ie, ext, i)); d, ext, ie = 1, hi[i], i
    return swings


# ---------------------------------------------------------------- 4. TRADES
@dataclass
class Order:
    i: int                                 # the order is alive from this bar on
    side: int                              # +1 buy, -1 sell short
    stop: float
    target: float
    trigger: float | None = None           # None: enter at the open of bar i. Number: when that price is crossed
    expires: int = 0                       # last bar on which a trigger may be crossed
    tag: float = 0.0                       # free number, to group trades later


@dataclass
class Trade:
    i: int
    j: int                                 # entry and exit bars
    side: int
    entry: float
    exit: float
    stop: float
    target: float
    p0: float                              # chance level S / (S + B)
    r: float                               # result in units of the initial risk S, costs included
    hit: int                               # 1 target, 0 stop, -1 neither (time ran out)
    tag: float


def run_orders(m: Market, orders: list[Order], max_bars: int = 250) -> list[Trade]:
    """Executes the orders one at a time (no overlapping positions).

    Pessimistic conventions, so that the test never flatters the strategy:
    * if the stop and the target are both touched on the same day, the stop counts,
    * if the market opens beyond the stop, we get the open and not the stop.
    """
    o, h, l, c = m.open.tolist(), m.high.tolist(), m.low.tolist(), m.close.tolist()
    n, free, trades = len(m), 0, []
    for q in sorted(orders, key=lambda x: x.i):
        s, i = q.side, max(q.i, free)
        if i >= n or (i > q.i and q.trigger is None):
            continue                       # still inside the previous trade
        if q.trigger is None:
            entry = o[i]
        else:                              # wait for the price to cross the trigger
            while i < n and i <= q.expires and (h[i] < q.trigger if s > 0 else l[i] > q.trigger):
                if (l[i] <= q.stop) if s > 0 else (h[i] >= q.stop):
                    i = n                  # the stop level was lost before entering: cancel
                i += 1
            if i >= n or i > q.expires:
                continue
            entry = max(o[i], q.trigger) if s > 0 else min(o[i], q.trigger)
        risk, gain = s * (entry - q.stop), s * (q.target - entry)
        if risk <= 0 or gain <= 0:
            continue                       # opened beyond the stop or the target: no trade
        out, hit, j = None, -1, i
        for j in range(i, min(n, i + max_bars)):
            # On a triggered entry bar we do not know what came first, so that bar can only hurt us.
            if (l[j] <= q.stop) if s > 0 else (h[j] >= q.stop):
                worst = o[j] if j > i else q.stop
                out, hit = (min(worst, q.stop) if s > 0 else max(worst, q.stop)), 0
                break
            if ((h[j] >= q.target) if s > 0 else (l[j] <= q.target)) and (j > i or q.trigger is None):
                out, hit = q.target, 1
                break
        if out is None:
            out = c[j]
        trades.append(Trade(i, j, s, entry, out, q.stop, q.target, risk / (risk + gain),
                            (s * (out - entry) - COST * entry) / risk, hit, q.tag))
        free = j + 1
    return trades


# ---------------------------------------------------------------- 5. SUMMARY
def summarize(trades: list[Trade]) -> dict:
    """Hit rate, chance level and mean result.

    z compares the number of hits with the number expected by chance. Each trade has its own p0,
    so the expected hits are sum(p0) and their variance is sum(p0 (1 - p0)).
    """
    done = [t for t in trades if t.hit >= 0]
    if not done:
        return dict(n=0, hit=np.nan, p0=np.nan, z=np.nan, r=np.nan)
    p0, hit = np.array([t.p0 for t in done]), np.array([t.hit for t in done])
    return dict(n=len(done), hit=float(hit.mean()), p0=float(p0.mean()),
                z=float((hit.sum() - p0.sum()) / np.sqrt((p0 * (1 - p0)).sum())),
                r=float(np.mean([t.r for t in trades])))


def all_trades(rule: Callable[[Market], list[Trade]], markets: list[Market]) -> list[Trade]:
    """Applies one rule to several markets and puts the trades together."""
    return [t for m in markets for t in rule(m)]


def joint_shuffle(markets: list[Market], rng: np.random.Generator) -> list[Market]:
    """Shuffles all the markets with the SAME permutation.

    The S&P 500 and the Nasdaq move together. If each one were shuffled separately, the two would
    look independent and the test would believe it has twice the evidence it really has.
    """
    seed = int(rng.integers(2 ** 32))
    return [shuffled_market(m, np.random.default_rng(seed)) for m in markets]


def shuffle_test(rule: Callable[[Market], list[Trade]], markets: list[Market], n: int = 300) -> dict:
    """Repeats the whole strategy on n shuffled histories.

    Returns the real summary plus
    excess    : real hit rate minus its chance level p0
    p_value   : fraction of memoryless histories whose excess is at least as large
    p_value_r : the same for the mean result in units of risk, which also counts gaps and costs
    null      : the n excesses, for the plots
    """
    rng = np.random.default_rng(SEED)
    real = summarize(all_trades(rule, markets))
    null, null_r = [], []
    for _ in range(n):
        s = summarize(all_trades(rule, joint_shuffle(markets, rng)))
        null.append(s["hit"] - s["p0"]); null_r.append(s["r"])
    null, null_r, excess = np.array(null), np.array(null_r), real["hit"] - real["p0"]
    return dict(real, excess=excess, null=null, null_hit_excess=float(np.nanmean(null)), null_r=float(np.nanmean(null_r)),
                p_value=float((1 + np.sum(null >= excess)) / (1 + np.sum(~np.isnan(null)))),
                p_value_r=float((1 + np.sum(null_r >= real["r"])) / (1 + np.sum(~np.isnan(null_r)))))


# ---------------------------------------------------------------- 6. PLOTS
BLACK, BLUE, GREEN, RED, GREY, ORANGE, PURPLE = ("#222222", "#1F5FA8", "#1E8449", "#B3261E",
                                                 "#8A8F98", "#C46A12", "#6B3FA0")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.2, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7,
                     "legend.frameon": False, "legend.fontsize": 7.4, "axes.titlesize": 8.8, "savefig.dpi": 170,
                     "figure.constrained_layout.use": True, "pdf.fonttype": 42, "axes.titlelocation": "left"})


def in_lesson() -> bool:
    """True inside Jupyter or Colab, False in a normal script."""
    import sys
    return "ipykernel" in sys.modules


def four_panels(widths: list[float]) -> tuple:
    """Four charts: in a row for the documents, two by two in the lessons, where the page is narrower."""
    if in_lesson():
        fig, ax = plt.subplots(2, 2, figsize=(10, 6), width_ratios=widths[:2])
        return fig, ax.ravel()
    return plt.subplots(1, 4, figsize=(13.6, 3.3), width_ratios=widths)


def show(fig: plt.Figure) -> None:
    """Shows a figure inside a lesson. In a normal script it does nothing."""
    if in_lesson():
        import io
        from IPython.display import Image, display
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=110)
        display(Image(buf.getvalue()))
    plt.close(fig)


def scheme(name: str, width: int = 430) -> None:
    """Shows one of the schemes of the notes inside a lesson."""
    from IPython.display import Image, display
    display(Image(str(ROOT / "figures/schemes" / f"{name}.png"), width=width))


def save(fig: plt.Figure, name: str) -> None:
    """PNG for the README and vector PDF for the LaTeX documents. In a lesson, only shows the figure."""
    if in_lesson():
        return show(fig)
    for folder, ext in (("figures", "png"), ("latex/figs", "pdf")):
        path = ROOT / folder
        path.mkdir(parents=True, exist_ok=True)
        fig.savefig(path / f"{name}.{ext}")
    plt.close(fig)


def report(name: str, res: dict) -> None:
    """Prints the result of a shuffle test in three short lines."""
    num = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")          # decimal comma
    err = 200 * np.sqrt(res["hit"] * (1 - res["hit"]) / res["n"])       # two standard errors
    print(name)
    print("  operaciones         ", res["n"])
    print("  aciertos            ", num(100 * res["hit"]), "%  +/-", num(err))
    print("  esperados por azar  ", num(100 * res["p0"]), "%")
    print("  p (barajando)       ", num(res["p_value"], 3 if res["p_value"] < 0.02 else 2))


def draw_trade(ax: plt.Axes, m: Market, t: Trade, points: list[Swing] = (), pad: int = 12) -> None:
    """One real trade: price, swings, entry (blue), stop (red) and target (green)."""
    a = max(0, min([t.i] + [s.i for s in points]) - pad)
    b = min(len(m), t.j + pad)
    x = np.arange(a, b)
    ax.vlines(x, m.low[a:b], m.high[a:b], color=GREY, lw=0.8)
    ax.plot(x, m.close[a:b], color=BLACK, lw=0.9)
    if points:
        ax.plot([s.i for s in points], [s.price for s in points], "o-", color=ORANGE, lw=1, ms=3.5)
    for y, col, lab in ((t.entry, BLUE, "entrada"), (t.stop, RED, "stop"), (t.target, GREEN, "objetivo")):
        ax.plot([t.i, t.j], [y, y], color=col, lw=1.2, ls="--")
        ax.text(b, y, " " + lab, color=col, va="center", fontsize=8)
    ax.plot(t.i, t.entry, "o", color=BLUE, ms=5); ax.plot(t.j, t.exit, "s", color=GREEN if t.hit == 1 else RED, ms=5)
    ticks = np.linspace(a, b - 1, 4).astype(int)
    ax.set_xticks(ticks, [str(m.dates[i])[:10] for i in ticks], fontsize=7)
    ax.set_xlim(a, b + 0.13 * (b - a)); ax.set_ylabel(m.name)


def draw_null(ax: plt.Axes, res: dict) -> None:
    """Where the real strategy falls among the memoryless histories."""
    ax.hist(100 * res["null"], 30, color=GREY, alpha=0.6)
    ax.axvline(100 * res["excess"], color=BLUE, lw=2)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("aciertos menos azar (puntos)")
    ax.set_title(f"real (azul) y barajado, p = {res['p_value']:.2f}".replace(".", ","))


def draw_hit_vs_chance(ax: plt.Axes, trades: list[Trade], bins: np.ndarray, colour: str = BLUE) -> None:
    """Observed hit rate against the chance level. On the diagonal the rule adds nothing."""
    t = [x for x in trades if x.hit >= 0]
    p, h = np.array([x.p0 for x in t]), np.array([x.hit for x in t])
    ax.plot([0, 100], [0, 100], color=GREY, ls="--", lw=1)
    for lo, hi in zip(bins[:-1], bins[1:]):
        k = (p >= lo) & (p < hi)
        if k.sum() >= 8:
            q = h[k].mean()
            ax.errorbar(100 * p[k].mean(), 100 * q, 200 * np.sqrt(max(q * (1 - q), 0.02) / k.sum()), fmt="o", color=colour, ms=5, lw=1.1, capsize=2)
            ax.annotate(f"n={k.sum()}", (100 * p[k].mean(), 100 * q), textcoords="offset points", xytext=(6, -9), fontsize=7, color=GREY)
    ax.set_xlabel("esperado por azar, S/(S+B) (%)")
    ax.set_ylabel("aciertos observados (%)")
