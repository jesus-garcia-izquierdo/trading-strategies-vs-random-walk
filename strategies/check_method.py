"""
check_method.py - Can this test find memory when there is some?
================================================================

A test that never finds anything is useless. Here we build markets whose memory we know, because we have put
it there, and count how often the second-impulse test (section 3) detects it.

    x_t = phi * x_(t-1) + r_t        r_t: real daily returns in random order

phi = 0 is a market without memory. phi > 0 makes each day look a little like the previous one.

Run:  python strategies/check_method.py     (a few minutes)
"""
from common import *
from s3_impulses import second_impulse_orders


def planted_market(m: Market, phi: float, rng: np.random.Generator) -> Market:
    x = shuffled_market(m, rng)
    prev = np.r_[x.open[0], x.close[:-1]]
    r = np.log(x.close / prev)
    y = r.copy()
    for i in range(1, len(y)):                           # the memory is added day by day
        y[i] = phi * y[i - 1] + r[i]
    close = x.open[0] * np.exp(np.cumsum(y))
    k = close / x.close                                  # the whole bar moves with its close
    prev2 = np.r_[x.open[0], close[:-1]]
    return Market(m.name, m.dates, prev2, np.maximum(x.high * k, prev2), np.minimum(x.low * k, prev2), close, x.volume)


if __name__ == "__main__":
    base, rng = load_daily("S&P 500"), np.random.default_rng(SEED)
    rule = lambda m: run_orders(m, second_impulse_orders(m))
    for phi in (0.0, 0.1, 0.2, 0.3):
        res = [shuffle_test(rule, [planted_market(base, phi, rng)], 60) for _ in range(30)]
        found = np.mean([r["p_value"] < 0.05 for r in res])
        print(f"phi = {phi:.1f}   mean excess of hits {100 * np.mean([r['excess'] for r in res]):+.1f} points   detected in {100 * found:.0f} % of the markets")
