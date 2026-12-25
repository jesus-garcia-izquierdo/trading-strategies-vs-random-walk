"""
Section 8 - The long run
Notes: Estrategias_de_mercado.pdf, sections 8.2 (page 24) and 8.3 (page 25).
The bond price formula is in Economia_y_mercado_financiero.pdf, section 2.3 (page 11).

Strategy 8A  Monthly contributions for 25 years, against waiting for a 20 % fall before investing
Strategy 8B  Portfolios: 100 % stocks, 60/40, and an "all seasons" version (30 % stocks, 55 % bonds, 15 % gold)

Data: Shiller's monthly series since 1871 and the gold price. Everything is in REAL terms (after inflation).
Prices are monthly averages, so the volatilities are lower than with end-of-month prices.
Portfolios start in 1972, because until 1971 the gold price was fixed by law.

Structure
---------
contribute(index, price, wait) -> final real value of one unit per month in every 25-year window
portfolio(d, weights)          -> pd.Series with the real value, rebalanced every January
compute() -> dict              plot() -> 150 years of windows, and the three portfolios
"""
from common import *

YEARS = 25
WEIGHTS = {"stocks": dict(stocks=1.0), "60/40": dict(stocks=.6, bonds=.4), "seasons": dict(stocks=.30, bonds=.55, gold=.15)}


def contribute(index: np.ndarray, price: np.ndarray, wait: bool) -> np.ndarray:
    """One real unit per month during YEARS years, for every possible starting month.

    wait=True keeps the money in cash (constant purchasing power, a generous assumption) and invests all
    of it when the price is 20 % below its maximum of the last ten years.
    """
    n, out = 12 * YEARS, []
    peak = pd.Series(price).rolling(120, min_periods=1).max().to_numpy()
    cheap = price <= 0.8 * peak
    for a in range(len(index) - n):
        units = cash = 0.0
        for t in range(a, a + n):
            cash += 1
            if not wait or cheap[t]:
                units += cash / index[t]; cash = 0.0
        out.append(units * index[a + n] + cash)
    return np.array(out)


def portfolio(d: pd.DataFrame, w: dict) -> pd.Series:
    value, out = 1.0, []
    units = {k: x / d[k].iloc[0] for k, x in w.items()}
    for date, row in d.iterrows():
        value = sum(units[k] * row[k] for k in w)
        if date.month == 1:                              # rebalance: back to the original weights
            units = {k: value * x / row[k] for k, x in w.items()}
        out.append(value)
    return pd.Series(out, d.index)


def describe(v: pd.Series) -> dict:
    r = v.pct_change().dropna()
    fall = v / v.cummax() - 1
    under = (fall < 0).astype(int)
    longest = int(under.groupby((under == 0).cumsum()).sum().max())      # months in a row below the maximum
    return dict(cagr=float((v.iloc[-1] / v.iloc[0]) ** (12 / (len(v) - 1)) - 1), vol=float(r.std() * 12 ** .5), fall=float(fall.min()), months_under=longest)


def compute() -> dict:
    d = load_monthly()
    ix, px = d["stocks"].to_numpy(), d["price"].to_numpy()
    dca, wait = contribute(ix, px, False), contribute(ix, px, True)
    recent = d.loc["1972-01-01":].dropna()
    ports = {k: portfolio(recent, w) for k, w in WEIGHTS.items()}
    rets = recent[["stocks", "bonds"]].pct_change()
    return dict(starts=d.index[:len(dca)], dca=dca, wait=wait, paid=12 * YEARS, ports=ports, stats={k: describe(v) for k, v in ports.items()},
                corr=rets["stocks"].rolling(60).corr(rets["bonds"]), better=float(np.mean(dca > wait)), median=float(np.median(dca) / (12 * YEARS)), worst=float(dca.min() / (12 * YEARS)),
                median_wait=float(np.median(wait) / (12 * YEARS)), worst_start=str(d.index[int(dca.argmin())].date()), below=float(np.mean(dca < 12 * YEARS)),
                y2022={k: float(v.loc["2022-12-01"] / v.loc["2021-12-01"] - 1) for k, v in ports.items()},
                span=(str(d.index[0].date()), str(d.index[-1].date())))


def plot(res: dict) -> None:
    fig, ax = plt.subplots(1, 2, figsize=(10.8, 3.7))
    ax[0].plot(res["starts"], res["dca"] / res["paid"], color=BLUE, lw=1.3, label="cada mes")
    ax[0].plot(res["starts"], res["wait"] / res["paid"], color=ORANGE, lw=1.1, label="esperando una caída del 20 %")
    ax[0].axhline(1, color=RED, lw=1, ls="--"); ax[0].text(res["starts"][5], 0.72, "dinero aportado", color=RED, fontsize=8)
    ax[0].set_ylim(0, None); ax[0].legend(loc="upper left"); ax[0].set_xlabel("primer mes de los 25 años")
    ax[0].set_ylabel("valor final / aportado (real)"); ax[0].set_title("8A  Aportación mensual, S&P 500 con dividendos")
    names = {"stocks": "acciones", "60/40": "60/40", "seasons": "30 acciones, 55 bonos, 15 oro"}
    for (k, v), col in zip(res["ports"].items(), (BLUE, ORANGE, GREEN)):
        ax[1].plot(v.index, 100 * (v / v.cummax() - 1), color=col, lw=1.1, label=names[k])
    ax[1].legend(loc="lower right", fontsize=7); ax[1].set_title("8B  Caída desde el máximo, en términos reales (%)")
    save(fig, "s8_long_run")


if __name__ == "__main__":
    plot(compute())
