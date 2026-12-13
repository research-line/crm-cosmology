"""Prior event probabilities by exact m-marginalization and deterministic double quadrature."""

import sys, json, time
from pathlib import Path
import numpy as np
from scipy.special import roots_legendre, expit
from scipy.optimize import brentq
import marginal as base


def threshold(x, q, d):
    t = (x - 1 - q) / d
    u = 2 * x * expit(t) / (3 * d)
    S = expit(-t) / expit(q / d)
    L = np.where(u < 1, u * S**2 / (x**3 * np.where(u < 1, (1 - u) ** 2, 1.0)), 0.0)
    return np.where(u < 1, 2 * L / (1 + 2 * L + np.sqrt(1 + 4 * L)), 1.0)


def critical(q, d):
    bot = np.ones_like(d)
    top = 2 * bot
    for _ in range(50):
        a = 0.5 * (bot + top)
        f = (2 - a) - 2 * (a - 1) * np.exp(a - (1 + q) / d)
        top = np.where(f < 0, a, top)
        bot = np.where(f >= 0, a, bot)
    pos = (bot + top) * d / 2
    assert np.max(abs(pos * (1 + expit((pos - 1 - q) / d)) - 2 * d)) < 1e-12
    return threshold(pos, q, d)


def grid(n, hi, log):
    x, w = roots_legendre(n)
    v = (1 + x) / 2
    q = hi * v[:, None]
    d = (0.05 * (hi / 0.05) ** v if log else 0.05 + (hi - 0.05) * v)[None, :]
    crit = critical(q, d)
    now = threshold(1, q, d)
    assert np.max(abs(now - np.minimum(1, 2 * expit(-q / d) / (3 * d)))) < 1e-13
    end = threshold(3.33, q, d)

    def prob(m):
        return (np.clip(m, 0.05, 0.6) - 0.05) / 0.55

    def mean(z):
        return w @ z @ w / 4

    both = mean(1 - prob(crit))
    positive = mean(1 - prob(now))
    bracket = mean(np.maximum(0, prob(end) - prob(now)))
    assert 0 < bracket < positive < both < 1
    return dict(both=both, positive=positive, bracket=bracket, conditional=bracket / positive)


def verify(n):
    rng = np.random.default_rng(20261213)
    P = base.variables("QCD_EXP", rng.random((n, 3)))
    ref = base.history(P)
    m, q, d = P.T
    pair = m > critical(q, d)
    now = m > threshold(1, q, d)
    bracket = now & (m < threshold(3.33, q, d))
    assert np.array_equal(ref[:, :3], np.column_stack([pair, now, bracket]))

    def w(z, i):
        x = 1 + z
        T = 2 * x / (3 * d[i] * (1 + np.exp((q[i] - z) / d[i])))
        if T >= 1:
            return (
                -T
                * ((1 - m[i]) * (1 + np.exp(-q[i] / d[i])) / (1 + np.exp((z - q[i]) / d[i]))) ** 2
            )
        S = (1 + np.exp(-q[i] / d[i])) / (1 + np.exp((z - q[i]) / d[i]))
        return m[i] * x**3 * (1 - T) ** 2 - T * ((1 - m[i]) * S) ** 2

    errors = []
    for i in np.flatnonzero(bracket)[:1000]:
        true = brentq(lambda z: w(z, i), 0.0, 2.33, xtol=1.0e-14)
        errors.append(abs(true - ref[i, -1]))
    assert len(errors) == 1000 and max(errors) < 1.0e-9
    return dict(n=n, bracket_count=int(sum(bracket)), root_n=len(errors), max_error=max(errors))


tic = time.monotonic()
source = json.loads(Path("mar_QCD_EXP.json").read_text())
report = dict(
    sets={},
    checks=verify(65536),
    hashes={k: base.bao.digest(k) for k in ["prior_cross.py", "marginal.py", "mar_QCD_EXP.json"]},
)
for key, row in source["fine"].items():
    hi = 5.0 if key.startswith("wide") else 3.0
    rules = {i: grid(i, hi, key.endswith("_log")) for i in (128, 384, 768)}
    gap = max(abs(rules[384][a] - v) for a, v in rules[768].items())
    assert gap < 0.001

    def logit(u):
        return np.log(u) - np.log1p(-u)

    table = {
        k: dict(before=v, after=row[k], log_odds_change=logit(row[k]) - logit(v))
        for k, v in rules[768].items()
    }
    report["sets"][key] = dict(rules=rules, change=table, gap=gap)
    print(
        key,
        gap,
        [(k, round(v["before"], 5), round(v["after"], 5)) for k, v in table.items()],
        flush=True,
    )
report["runtime"] = time.monotonic() - tic
Path("prior_cross.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
print("PRIOR_CHECK_OK", report["checks"])
