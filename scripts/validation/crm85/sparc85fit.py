"""SPARC: compare empirical acceleration anchors on fixed sets of rows."""

import numpy as np
from pathlib import Path
import math, json, hashlib, time
from scipy.optimize import minimize_scalar
from sparc85replayb import load_data, A0_CFM, A0_OBS, KPC


def select(data, props, a, b, quality):
    groups = {}
    for name, t in data.items():
        qty, angle = props[name]
        r, v, e, vg, vd, vb = t.T
        if quality and (qty > 2 or angle < 30):
            continue
        # exact signs of the baryonic velocity squares at the two endpoint factors
        iv = np.rint(t[:, 3:6] * 100).astype(np.int64)
        assert np.allclose(t[:, 3:6], iv * 0.01, rtol=0.0, atol=1.0e-10)
        g, d, h = (iv * abs(iv)).T
        ok = (40 * g + int(40 * a) * d + 28 * h > 0) & (40 * g + int(40 * b) * d + 28 * h > 0)
        if quality:
            ok &= (v > 0) & (10 * np.rint(e * 100) <= np.rint(v * 100))
        if ok.sum() >= 3:
            groups[name] = (t[ok], np.flatnonzero(ok).tolist())
    return groups


class Profile:
    def __init__(self, groups, a, b):
        self.groups = groups
        self.names = list(groups)
        self.lo, self.hi = a, b
        self.count = len(groups)
        self.t = np.vstack([g[0] for g in groups.values()])
        self.ids = np.repeat(np.arange(len(groups)), [len(g[1]) for g in groups.values()])
        r, self.v, e, vg, vd, vb = self.t.T
        self.den = np.maximum(e, 1.0)
        self.cd = vd * np.abs(vd)
        self.cg = vg * np.abs(vg) + 0.7 * vb * np.abs(vb)
        self.ca = 1.0e16 / (r * KPC)
        self.cache = {}
        self.maxmulti = 0

    def profile(self, acc):
        # acc in 1e-10 m/s^2
        if acc in self.cache:
            return self.cache[acc]

        def val(u):
            b = self.cg + self.cd * (u[self.ids] if np.ndim(u) else u)
            assert np.all(b > 0)
            pred = np.sqrt(b / (-np.expm1(-np.sqrt(b * self.ca / acc))))
            return np.bincount(self.ids, ((pred - self.v) / self.den) ** 2)

        if self.lo == self.hi:
            best = val(self.lo)
            u = np.full(self.count, self.lo)
        else:
            grid = np.geomspace(self.lo, self.hi, 41)
            V = np.vstack([val(u) for u in grid])
            picks = (V[1:-1] < V[:-2]) & (V[1:-1] < V[2:])
            self.maxmulti = max(self.maxmulti, int(np.max(picks.sum(axis=0))))
            ix = V.argmin(axis=0)
            # Refine the best grid neighbourhood by vectorised golden-section search.
            u = grid[ix]
            best = V[ix, np.arange(self.count)]
            a = grid[np.maximum(ix - 1, 0)]
            b = grid[np.minimum(ix + 1, len(grid) - 1)]
            for q in range(45):
                h = 0.3819660112501051 * (b - a)
                x1, x2 = a + h, b - h
                p, q = val(x1), val(x2)
                tiny = np.minimum(p, q)
                u = np.where(tiny < best, np.where(p <= q, x1, x2), u)
                best = np.minimum(best, tiny)
                a, b = np.where(p <= q, a, x1), np.where(p <= q, x2, b)
        assert np.isfinite(best).all()
        self.cache[acc] = (best, u)
        return best, u

    def fit(self, omit=None):
        def val(lg):
            y = self.profile(math.exp(lg))[0]
            return math.fsum(y if omit is None else np.delete(y, omit))

        lo, hi = np.log(10.0 ** np.array([-0.5, 1.0]))
        grid = np.linspace(lo, hi, 61)
        score = np.array([val(lg) for lg in grid])
        loc = [
            i
            for i in range(len(grid))
            if (i == 0 or score[i] <= score[i - 1])
            and (i + 1 == len(grid) or score[i] <= score[i + 1])
        ]
        trials = [(score[i], grid[i]) for i in [0, len(grid) - 1, *loc]]
        for k in loc:
            p = minimize_scalar(
                val,
                bounds=(grid[max(0, k - 1)], grid[min(k + 1, len(grid) - 1)]),
                method="bounded",
                options={"xatol": 1.0e-11},
            )
            assert p.success
            trials.append((p.fun, p.x))
        score0, x = min(trials)
        return (
            math.exp(x),
            float(score0),
            [[float(math.exp(u)), float(z)] for u, z in zip(grid, score)],
        )

    def results(self):
        opt, score, grid = self.fit()
        rows = {}
        for tag, acc in (("fixed", A0_CFM * 1.0e10), ("opt", opt), ("obs", A0_OBS * 1.0e10)):
            vals, us = self.profile(acc)
            rows[tag] = dict(
                a=acc,
                total=math.fsum(vals),
                chi2=vals.tolist(),
                disk=us.tolist(),
                edge=int(((us < self.lo + 1.0e-6) | (us > self.hi - 1.0e-6)).sum())
                if self.hi != self.lo
                else 0,
            )
        delta = np.array(rows["fixed"]["chi2"]) - rows["opt"]["chi2"]
        j = int(np.argmax(delta))
        oacc, oscore, _ = self.fit(j)
        gap = math.fsum(np.delete(rows["fixed"]["chi2"], j)) - oscore
        assert abs(score - rows["opt"]["total"]) < 1.0e-8 and gap + 1.0e-7 >= math.fsum(
            delta
        ) - float(delta[j])
        return dict(
            n=len(self.t),
            g=self.count,
            disk=[self.lo, self.hi],
            runs=rows,
            grid=grid,
            delta=math.fsum(delta),
            pref_opt=int((delta > 1.0e-9).sum()),
            pref_fixed=int((delta < -1.0e-9).sum()),
            contributions=delta.tolist(),
            largest=self.names[j],
            contribution=float(delta[j]),
            without_largest=dict(a=oacc, gap=gap),
            max_local_minima=self.maxmulti,
            calls=len(self.cache),
            indices={k: v[1] for k, v in self.groups.items()},
        )


def cases():
    for quality in (False, True):
        for name, a, b, c, d in [
            ("fixed", 0.5, 0.5, 0.5, 0.5),
            ("medium", 0.25, 1, 0.25, 1),
            ("wide", 0.125, 2, 0.125, 2),
            ("commonfixed", 0.125, 2, 0.5, 0.5),
            ("commonmed", 0.125, 2, 0.25, 1),
        ]:
            yield ("clean_" if quality else "all_") + name, quality, a, b, c, d


if __name__ == "__main__":
    data, props, check = load_data()
    assert check["n"] == 3391 and not check["diff"] and not check["missing"]
    res = dict(script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), cases={})
    f = Path("sparc85fit.json")
    assert not f.exists()
    for name, quality, a, b, c, d in cases():
        t0 = time.time()
        group = select(data, props, a, b, quality)
        result = Profile(group, c, d).results()
        res["cases"][name] = result
        print(
            name,
            result["n"],
            result["g"],
            result["runs"]["opt"]["a"],
            result["delta"],
            result["largest"],
            result["without_largest"],
            result["max_local_minima"],
            round(time.time() - t0, 2),
            flush=True,
        )
        f.write_text(json.dumps(res, allow_nan=False, separators=(",", ":")) + "\n")
    print("SPARC_PROFILE_OK")
