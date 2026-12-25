"""
make_gif.py - Animation of lesson 2: random walks between a stop and a target
=============================================================================

Left : each line is a trade without memory, which ends at the stop (red) or at the target (green).
Right: the fraction of targets reached approaches S / (S + B).

Run:  python strategies/make_gif.py
"""
from common import *
from matplotlib.animation import FuncAnimation, PillowWriter

S, B, TRADES, SHOWN = 2, 6, 1500, 120                 # TRADES are counted, only the first SHOWN are drawn

rng = np.random.default_rng(4)
paths = []                                            # list, because each trade lasts a different time
for _ in range(TRADES):
    x = [0]
    while -S < x[-1] < B:
        x.append(x[-1] + (1 if rng.random() < 0.5 else -1))
    paths.append(x)
hit = np.array([p[-1] == B for p in paths])
rate = 100 * np.cumsum(hit) / np.arange(1, TRADES + 1)
last = np.unique(np.geomspace(1, TRADES, 60).astype(int))   # number of trades finished in each frame

fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), width_ratios=[1.4, 1])
ax[0].axhline(B, color=GREEN); ax[0].axhline(-S, color=RED); ax[0].axhline(0, color=BLUE, ls="--", lw=0.8)
for y, col, lab in ((B, GREEN, "objetivo"), (0, BLUE, "entrada"), (-S, RED, "stop")):
    ax[0].text(61, y, lab, color=col, va="center")
ax[0].set(xlim=(0, 60), ylim=(-S - 0.6, B + 0.6), xlabel="pasos", ylabel="precio - entrada", title="Operaciones sin memoria")
ax[1].axhline(100 * S / (S + B), color=BLACK, ls="--", lw=1)
ax[1].text(1.1, 100 * S / (S + B) + 2, "S / (S + B) = 25 %")
ax[1].set(xscale="log", xlim=(1, TRADES), ylim=(0, 100), xlabel="número de operaciones", title="Objetivos alcanzados (%)")
line, = ax[1].plot([], [], color=BLUE, lw=1.6)
drawn = [0]


def frame(n: int):
    while drawn[0] < min(n, SHOWN):
        p = paths[drawn[0]]
        ax[0].plot(p, color=GREEN if p[-1] == B else RED, lw=0.7, alpha=0.45)
        drawn[0] += 1
    line.set_data(np.arange(1, n + 1), rate[:n])


frames = list(last) + [TRADES] * 15                   # the last image stays on screen for a moment
FuncAnimation(fig, frame, frames=frames, init_func=lambda: None).save(ROOT / "figures/random_walk_barriers.gif", PillowWriter(fps=8), dpi=90)
