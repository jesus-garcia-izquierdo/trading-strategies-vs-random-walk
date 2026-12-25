"""
Section 5 - Indicators
Notes: Estrategias_de_mercado.pdf, sections 5.1 (page 13) and 5.3 (page 15)

Strategy 5A  70/200 crossover   invested while the 70-day average is above the 200-day average
Strategy 5B  Heikin Ashi        invested from a strong green candle (no lower wick) until the colour changes

These rules have no target, so S/(S+B) does not apply. They are compared with buying and holding the
index, and with the same rule on shuffled histories. Cash earns nothing, which is unfavourable to the rules.

The crossover is the only rule of the project that clearly beats chance, so it gets a second exam on data that
had not been used: monthly prices from 1871 to 1998, with averages of 3 and 10 months.

Structure
---------
position_cross(m), position_heikin(m) -> np.ndarray of 0/1, the position decided at each close
performance(m, pos)                   -> dict: yearly return, volatility, Sharpe, worst fall, equity curve
monthly_check()                       -> dict: the crossover on 1871-1998
compute() -> dict      plot() -> equity curves and worst falls
"""
from common import *


def sma(x: np.ndarray, n: int) -> np.ndarray:
    c = np.cumsum(np.r_[0.0, x])
    return np.r_[np.full(n - 1, np.nan), (c[n:] - c[:-n]) / n]


def position_cross(m: Market) -> np.ndarray:
    return (np.nan_to_num(sma(m.close, 70)) > np.nan_to_num(sma(m.close, 200), nan=np.inf)).astype(float)


def heikin_ashi(m: Market) -> tuple[np.ndarray, np.ndarray]:
    """Open and close of the Heikin Ashi candles. The open is recursive, so it needs a loop."""
    c = (m.open + m.high + m.low + m.close) / 4
    o = np.empty(len(m)); o[0] = (m.open[0] + m.close[0]) / 2
    for i in range(1, len(m)):
        o[i] = (o[i - 1] + c[i - 1]) / 2
    return o, c


def position_heikin(m: Market) -> np.ndarray:
    o, c = heikin_ashi(m)
    strong = (c > o) & (m.low >= o)                      # green, and the day never traded below its open
    pos = np.zeros(len(m))
    for i in range(1, len(m)):
        pos[i] = 1.0 if strong[i] else (pos[i - 1] if c[i] > o[i] else 0.0)
    return pos


def performance(m: Market, pos: np.ndarray, start: int = 200) -> dict:
    """The position decided at the close of day t earns the return of day t+1."""
    r = np.diff(m.close) / m.close[:-1]
    held = pos[:-1]
    changes = np.abs(np.diff(np.r_[0.0, held]))
    net = (held * r - changes * COST / 2)[start:]        # half of the round-trip cost on each change
    eq = np.cumprod(1 + net)
    return dict(cagr=eq[-1] ** (252 / len(net)) - 1, vol=net.std() * 252 ** 0.5, sharpe=net.mean() / net.std() * 252 ** 0.5,
                fall=(eq / np.maximum.accumulate(np.r_[1.0, eq])[1:] - 1).min(), eq=eq, trades=changes[start:].sum() / 2)


def monthly_check(n: int = 1000) -> dict:
    """Crossover of 3 and 10 months on Shiller's prices before 1999 (no dividends, before inflation).

    Those prices are monthly AVERAGES. Averaging makes each change look a little like the previous one even in
    a random walk. To avoid that false memory, the position decided in month t is used in month t+2, not t+1.
    """
    d = pd.read_csv(ROOT / "data/shiller_sp500_monthly.csv", parse_dates=["Date"], index_col="Date")
    price = d.loc[:"1998-12-01", "SP500"].to_numpy()
    r = price[1:] / price[:-1] - 1

    def sharpes(r: np.ndarray) -> tuple[float, float, float]:
        p = np.r_[1.0, np.cumprod(1 + r)]
        pos = (np.nan_to_num(sma(p, 3)) > np.nan_to_num(sma(p, 10), nan=np.inf)).astype(float)
        held, x = pos[9:-2], r[10:]                      # r[k] is the change from month k to month k+1
        net = held * x - np.abs(np.diff(np.r_[0.0, held])) * COST / 2
        eq = np.cumprod(1 + net)
        return net.mean() / net.std() * 12 ** .5, x.mean() / x.std() * 12 ** .5, (eq / np.maximum.accumulate(eq) - 1).min()

    rng = np.random.default_rng(SEED)
    rule, hold, fall = sharpes(r)
    null = np.array([sharpes(rng.permutation(r))[0] for _ in range(n)])
    eq = np.cumprod(1 + r)
    return dict(sharpe=rule, hold=hold, fall=fall, fall_hold=float((eq / np.maximum.accumulate(eq) - 1).min()),
                null_sharpe=float(null.mean()), p_value=float((1 + np.sum(null >= rule)) / (1 + n)))


RULES = {"5A": position_cross, "5B": position_heikin}


def compute(n: int = 300) -> dict:
    ms = [load_daily(k) for k in MARKETS]
    rng = np.random.default_rng(SEED)
    out = {(k, m.name): performance(m, f(m)) for k, f in RULES.items() for m in ms}
    out.update({("hold", m.name): performance(m, np.ones(len(m))) for m in ms})
    # Null: mean Sharpe ratio of the two markets on each shuffled history
    null = {k: [] for k in RULES}
    for _ in range(n):
        xs = joint_shuffle(ms, rng)
        for k, f in RULES.items():
            null[k].append(np.mean([performance(x, f(x))["sharpe"] for x in xs]))
    for k in RULES:
        real = np.mean([out[(k, m.name)]["sharpe"] for m in ms])
        out[k] = dict(sharpe=real, null=np.array(null[k]), null_sharpe=float(np.mean(null[k])),
                      p_value=float((1 + np.sum(np.array(null[k]) >= real)) / (1 + n)))
    return dict(out, monthly=monthly_check(), markets=ms)


def plot(res: dict) -> None:
    m = res["markets"][0]
    x = m.dates[201:]
    fig, ax = four_panels([1.4, 1.4, 0.95, 0.95])
    series = (("hold", GREY, "comprar y mantener"), ("5A", ORANGE, "cruce 70/200"), ("5B", PURPLE, "Heiken Ashi"))
    for k, col, lab in series:
        e = res[(k, m.name)]["eq"]
        ax[0].plot(x, e, color=col, lw=1.1, label=lab)
        ax[1].plot(x, 100 * (e / np.maximum.accumulate(e) - 1), color=col, lw=0.9)
    ax[0].set_yscale("log"); ax[0].set_yticks([0.5, 1, 2], ["0,5", "1", "2"])
    ax[0].set_ylim(0.3, 6); ax[0].minorticks_off(); ax[0].legend(loc="upper left", fontsize=7); ax[0].set_title("Una unidad en el S&P 500 (sin dividendos)")
    ax[1].set_title("Caída desde el máximo anterior (%)")
    for col, k, name in ((2, "5A", "5A  cruce"), (3, "5B", "5B  Heiken Ashi")):
        a = ax[col]
        a.hist(res[k]["null"], 30, color=GREY, alpha=0.6); a.axvline(res[k]["sharpe"], color=BLUE, lw=2)
        a.set_yticks([]); a.spines["left"].set_visible(False); a.set_xlabel("ratio de Sharpe, media de ambos")
        p = f"{res[k]['p_value']:.2f}"
        a.set_title(name + f", p = {p.replace('.', ',')}")
    save(fig, "s5_indicators")


if __name__ == "__main__":
    plot(compute())
