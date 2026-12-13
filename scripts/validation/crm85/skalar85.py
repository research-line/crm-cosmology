"""Matter ceiling and residual-energy test for the normalized tanh background.
Run in the directory containing the tabulated formen.json fit points.
No sampling or likelihood inference is performed here.
"""

import json, hashlib, sys
from pathlib import Path
import mpmath as mp

mp.mp.dps = 85
a0 = 1 / mp.mpf("3.33")
one = mp.mpf(1)


def cut(fn, lo, hi):
    lo, hi = mp.mpf(lo), mp.mpf(hi)
    assert fn(lo) <= 0 <= fn(hi)
    for _ in range(260):
        c = (lo + hi) / 2
        if fn(c) < 0:
            lo = c
        else:
            hi = c
    return (lo + hi) / 2


def calculate(p):
    m, k, t = map(mp.mpf, p)
    den = mp.tanh(k * (1 - t)) + mp.tanh(k * t)
    A = 1 - m

    def S(a):
        return (mp.tanh(k * (a - t)) + mp.tanh(k * t)) / den

    def T(a):
        return m / a**3 + A * S(a)

    def L(a):
        return A * k * a**4 / (3 * den * mp.cosh(k * (a - t)) ** 2)

    root = cut(lambda a: k * a * mp.tanh(k * (a - t)) - 2, t, t + 3 / k)
    u = max(a0, min(root, one))
    dc = m - L(u)
    y2 = (k * root) ** 2

    # Directly differentiate the logistic form in N, with a different normalization.
    def W(a):
        return (1 - mp.exp(-2 * k * a)) / (1 + mp.exp(2 * k * (t - a)))

    def target(n):
        return m * mp.exp(-3 * n) + A * W(mp.exp(n)) / W(1)

    def direct(n):
        return m + mp.exp(3 * n) * mp.diff(target, n) / 3

    err = max(
        abs(direct(mp.log(a)) - L(a))
        for a in [root, u, t] + [a0 + (1 - a0) * i / 200 for i in range(201)]
    )
    nu = mp.log(root)
    ratio = mp.diff(direct, nu, 3) / mp.diff(direct, nu, 2)
    assert abs(ratio - (6 - y2) / (y2 - 2)) < mp.mpf("1e-66")
    assert err < mp.mpf("1e-75")

    def bound(d):
        h = m - d

        def R(a):
            return h / a**3 + A * S(a)

        if d <= dc:
            x = z = u
        else:
            x = a0 if L(a0) >= h else cut(lambda a: L(a) - h, a0, u)
            z = one if L(1) >= h else cut(lambda a: h - L(a), u, one)
        gain = R(z) - R(x)
        anchored = max(0, R(one) - R(x))
        b = max(anchored, gain / 2)
        assert b >= 0 and gain >= -mp.mpf("1e-70")
        # No growth case can also have the minimum at the right endpoint.
        return dict(d=d, a_left=x, a_right=z, rise=gain, anchor=anchored, lower_E2=b)

    turn = (9 * dc / (2 * u**3 * T(u))) if root == u and dc >= 0 else None
    tests = dict(zero=bound(mp.mpf(0)), five=bound(mp.mpf(".05")), same=bound(m))
    if dc >= 0:
        tests["touch"] = bound(dc)
    return dict(
        params=[m, k, t],
        a_root=root,
        a_max=u,
        z_max=1 / u - 1,
        y2=y2,
        ceiling=dc,
        L=L(u),
        ratio=ratio,
        turn_rhs=turn,
        derivative_error=err,
        ratio_error=abs(ratio - (6 - y2) / (y2 - 2)),
        tests=tests,
    )


def standard(x):
    if isinstance(x, mp.mpf):
        return mp.nstr(x, 44)
    raise ValueError(type(x))


if __name__ == "__main__":
    src = Path("formen.json")
    data = json.loads(src.read_text(encoding="utf-8-sig"), parse_float=mp.mpf)["cases"]
    rows = {
        label + "_" + family: calculate(data[label][family]["params"])
        for label in ("legacy", "diag", "full", "joint")
        for family in ("tanh12", "tanh50")
        if family in data[label]
    }
    output = dict(
        sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
        dps=mp.mp.dps,
        python=sys.version,
        mpmath=mp.__version__,
        a0=a0,
        rows=rows,
    )
    Path("skalar85.json").write_text(json.dumps(output, default=standard, indent=2) + "\n")
    for case, row in rows.items():
        print(
            case,
            *(mp.nstr(row[key], 11) for key in ("a_max", "ceiling", "y2", "ratio", "turn_rhs")),
            *(mp.nstr(p["lower_E2"], 11) for p in row["tests"].values()),
        )
