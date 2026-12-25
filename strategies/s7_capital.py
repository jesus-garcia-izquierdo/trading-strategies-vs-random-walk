"""
Section 7 - Capital
Notes: Estrategias_de_mercado.pdf, sections 7.1 (page 20) and 7.2 (page 21)

Strategy 7A  Fixed fraction: risk always the same fraction f of the current capital, and compare with Kelly
Strategy 7B  Martingale: double the bet after every loss

The trades are real: purchases of section 1 with target = 2 x stop. As they include the long-run rise of
the index, they have a small advantage, which is the only situation in which the size matters.

Structure
---------
results_in_r()            -> np.ndarray with the result of each real trade in units of risk
growth(r, f)              -> capital at the end, for many random orders of the same trades
martingale(r, ...)        -> fraction of histories that are ruined
compute() -> dict         plot() -> final capital against f, and martingale histories
"""
from common import *
from s1_the_account import orders_every

N_TRADES, N_HIST = 200, 4000               # 200 consecutive trades, 4000 possible histories


def results_in_r() -> np.ndarray:
    ms = [load_daily(k) for k in MARKETS]
    return np.array([t.r for t in all_trades(lambda m: run_orders(m, orders_every(m, 2, 1)), ms)])


def growth(paths: np.ndarray, f: float) -> tuple[np.ndarray, np.ndarray]:
    """Capital multiplies by (1 + f r) on each trade. Returns final capital and worst fall."""
    eq = np.cumprod(np.maximum(1 + f * paths, 1e-9), axis=1)
    worst = (eq / np.maximum.accumulate(np.maximum(eq, 1), axis=1)).min(1) - 1
    return eq[:, -1], worst


def martingale(paths: np.ndarray, first: float = 0.01, double: bool = True) -> np.ndarray:
    """Bets `first` of the initial capital; after a loss doubles, after a gain starts again.

    Returns the capital histories. A history stops (ruin) when the next bet cannot be paid.
    """
    cap, bet = np.ones(len(paths)), np.full(len(paths), first)
    hist = np.empty((len(paths), paths.shape[1] + 1)); hist[:, 0] = 1
    for k in range(paths.shape[1]):
        alive = cap >= bet
        cap = np.where(alive, cap + bet * paths[:, k], cap)
        won = paths[:, k] > 0
        bet = np.where(alive, np.where(won | (not double), first, 2 * bet), np.inf)
        hist[:, k + 1] = cap
    return hist


def compute() -> dict:
    r = results_in_r()
    rng = np.random.default_rng(SEED)
    paths = rng.choice(r, size=(N_HIST, N_TRADES))       # drawn with replacement from the real trades
    fs = np.linspace(0.0025, 0.30, 60)
    fin = [growth(paths, f) for f in fs]
    kelly = fs[int(np.argmax([np.mean(np.log(np.maximum(1 + f * r, 1e-9))) for f in fs]))]
    table = {f: dict(median=float(np.median(growth(paths, f)[0])), bad=float(np.quantile(growth(paths, f)[0], 0.05)),
                     fall=float(np.median(growth(paths, f)[1]))) for f in (0.01, 0.025, 0.05, 0.10, 0.20)}
    mart, flat = martingale(paths), martingale(paths, double=False)
    ruined = np.array([(np.diff(h[-10:]) == 0).all() for h in mart])     # nothing moves any more: ruined
    return dict(r=r, fs=fs, median=[np.median(x[0]) for x in fin], low=[np.quantile(x[0], .05) for x in fin], high=[np.quantile(x[0], .95) for x in fin],
                kelly=float(kelly), table=table, mart=mart, flat=flat, ruined=float(ruined.mean()), is_ruined=ruined,
                mean_r=float(r.mean()), err_r=float(r.std() / len(r) ** .5), n=len(r))


def plot(res: dict) -> None:
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    x = 100 * res["fs"]
    ax[0].fill_between(x, res["low"], res["high"], color=BLUE, alpha=0.12, lw=0, label="90 % de las historias")
    ax[0].plot(x, res["median"], color=BLUE, lw=1.8, label="mediana"); ax[0].axhline(1, color=GREY, lw=0.8)
    ax[0].axvline(2.5, color=GREEN, lw=1, ls="--"); ax[0].text(2.8, 2e-3, "2,5 %", color=GREEN, fontsize=8)
    ax[0].axvline(100 * res["kelly"], color=RED, lw=1, ls="--"); ax[0].text(100 * res["kelly"] + 0.3, 2e-3, "Kelly", color=RED, fontsize=8)
    ax[0].set_yscale("log"); ax[0].set_ylim(1e-3, 300); ax[0].legend(loc="upper right")
    ax[0].set_xlabel("capital arriesgado por operación (%)"); ax[0].set_ylabel("capital tras 200 operaciones (inicio = 1)")
    ax[0].set_title("7A  Fracción fija")
    for h, dead in list(zip(res["mart"], res["is_ruined"]))[:60]:
        ax[1].plot(h, color=RED if dead else GREY, lw=0.6, alpha=0.6)
    ax[1].plot(np.median(res["flat"], 0), color=BLUE, lw=2, label="mismas operaciones, apuesta constante (mediana)")
    pc = f"{100 * res['ruined']:.0f} %"
    ax[1].plot([], color=RED, label=f"martingala, arruinadas ({pc})"); ax[1].plot([], color=GREY, label="martingala, siguen vivas")
    ax[1].legend(loc="upper left", fontsize=7, frameon=True, framealpha=0.95, edgecolor="white"); ax[1].set_xlabel("número de operación"); ax[1].set_ylabel("capital"); ax[1].set_title("7B  Doblar tras cada pérdida")
    ax[1].set_ylim(0, 5.6)
    save(fig, "s7_capital")


if __name__ == "__main__":
    plot(compute())
