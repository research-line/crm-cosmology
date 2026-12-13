"""Four independent emcee ensembles per likelihood. Run posterior_x.py I and posterior_x.py II."""

import sys, time, json, datetime as dt, warnings
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_simpson
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_triangular
import emcee
import joint as sn
import fit as bao
from paper2 import res, BOX
from emcee.autocorr import integrated_time

seedset = [854221, 3502, 671190, 345419]
steps = 3600
warm = 1200
nwalk = 40
x = sn.z
maxz = x.max() * 1.05
tab = json.loads(Path("paper2.json").read_text())


def setup(model, method):
    knd = "CRM_I" if model == "I" else "C_mcmc"
    if model == "I":
        bounds = np.array([(0.10, 0.50), (0.3, 50.0), (0.2, 0.75)])
        names = ["Omega_m", "k", "t", "Phi0", "w0"]
    else:
        bounds = np.asarray(BOX[knd])
        names = ["k", "t", "alpha", "beta", "Phi0"]
    n = 2000 if method == "legacy_full" else 2401
    grid = np.linspace(0, maxz, n)
    g = grid[None, :]
    a = 1 / (1 + g)
    x3 = (1 + g) ** 3
    idx = (x / grid[1]).astype(int)
    coeff = x / grid[1] - idx
    if method in ("legacy_full", "log_k"):
        one = sn.ones
    else:
        one = sn.ones_diag

    def split(t):
        if model == "I":
            m, k, t0 = t.T
            al = 0.0 * m
            beta = 3.0 + al
        else:
            k, t0, al, beta = t.T
            m = 0.05 + 0.0 * al
        return m, k, t0, al, beta

    def derive(t):
        m, k, b, al, be = split(t)
        h = np.tanh(k * b)
        u = np.tanh(k * (1 - b))
        f0 = (1 - m - al) * (1 + h) / (u + h)
        if model == "I":
            # 1-tanh^2 computed as sech^2 for numerical stability.
            w0 = -1 - k / (3 * (u + h) * np.cosh(k * (1 - b)) ** 2)
            return np.c_[t, f0, w0]
        return np.c_[t, f0]

    def logp(t):
        ans = np.full(t.shape[0], -np.inf)
        ok = np.all((t > bounds[:, 0]) & (t < bounds[:, 1]), axis=1)
        if not ok.any():
            return ans
        ids = np.flatnonzero(ok)
        phi = derive(t[ids])[:, len(bounds)]
        ids = ids[(phi > (0 if model == "I" else -2)) & (phi < 5)]
        if not len(ids):
            return ans
        m, k, b, al, be = (u[:, None] for u in split(t[ids]))
        # Stable at early a even in the sharp transition tail.
        shape = np.sinh(k * a) / np.sinh(k) * np.cosh(k * (1 - b)) / np.cosh(k * (a - b))
        e2 = x3 * m + (1 - m - al) * shape
        if model != "I":
            e2 += al * (1 + g) ** be
        inv = 1 / np.sqrt(e2)
        if method == "legacy_full":
            r = np.cumsum(inv, axis=1) * grid[1]
            r[:, 0] = 0
            d = (1 - coeff) * r[:, idx] + coeff * r[:, idx + 1]
            d = d * (1 + x)
        else:
            r = cumulative_simpson(inv, dx=grid[1], axis=1, initial=0)
            d = CubicSpline(grid, r, axis=1)(x) * (1 + sn.zhel)
        delta = (sn.mags - 5 * np.log10(d)).T
        if method in ("legacy_full", "log_k"):
            v = solve_triangular(sn.L, delta, lower=True, check_finite=False)
        else:
            v = delta / sn.sig[:, None]
        v -= one[:, None] * ((one @ v) / (one @ one))[None, :]
        ans[ids] = -0.5 * np.sum(v * v, axis=0)
        return ans

    def test(t):
        out = []
        for a, b in zip(t, -2 * logp(t)):
            if np.isfinite(b):
                v = res(
                    knd,
                    a,
                    "full" if method in ("legacy_full", "log_k") else "diag",
                    method == "legacy_full",
                    2000 if method == "legacy_full" else 7201,
                )
                out.append(float(abs(b - v @ v)))
        assert max(out) < 0.002, (model, method, max(out))
        return out

    return bounds, names, derive, logp, test


def run(model):
    tic = time.monotonic()
    report = dict(
        model=model,
        emcee=emcee.__version__,
        start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        inputs={
            s: bao.digest(s)
            for s in ("posterior_x.py", "paper2.py", "joint.py", "paper2.json", "SN.cov", "SN.dat")
        },
        walker_count=nwalk,
        burnin=warm,
        production=steps,
        likelihoods={},
    )
    for method in ("legacy_full", "log_k"):
        bounds, names, derive, logp, test = setup(model, method)
        knd = "CRM_I" if model == "I" else "C_mcmc"
        best = np.asarray(tab["runs"]["full" if method == "log_k" else "old"][knd]["params"])
        p = np.clip(best, bounds[:, 0] + 1e-8, bounds[:, 1] - 1e-8)
        entry = report["likelihoods"][method] = dict(
            labels=names, bounds=bounds.tolist(), fit_gap=test(p[None, :])[0], runs=[]
        )
        pool = []
        med = []

        def target(theta):
            lp = logp(theta)
            if method == "log_k":
                ok = np.isfinite(lp)
                lp[ok] -= np.log(theta[ok, names.index("k")])
            return lp

        for seed in seedset:
            np.random.seed(seed)
            g = np.random.default_rng(seed)
            pos = g.uniform(*bounds.T, (nwalk, len(bounds)))
            assert np.isfinite(logp(pos)).all()
            sampler = emcee.EnsembleSampler(
                nwalk,
                len(bounds),
                target,
                vectorize=True,
                moves=[
                    (emcee.moves.DEMove(), 0.55),
                    (emcee.moves.DESnookerMove(), 0.15),
                    (emcee.moves.StretchMove(), 0.30),
                ],
            )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                state = sampler.run_mcmc(pos, warm)
                sampler.reset()
                sampler.run_mcmc(state, steps)
            chain = sampler.get_chain()
            assert np.isfinite(sampler.get_log_prob()).all()
            vals = derive(chain.reshape((-1, len(bounds))))
            pool.append(vals)
            summary = np.percentile(vals, [16, 50, 84], axis=0)
            med.append(summary[1])
            ensemble = chain.mean(axis=1)
            tau = integrated_time(ensemble, tol=0, quiet=True, has_walkers=False)
            check = chain.reshape(-1, len(bounds))[g.integers(0, nwalk * steps, 12)]
            gap = test(check)
            assert len(gap) == 12
            rec = dict(
                seed=seed,
                quantile=summary.tolist(),
                mean_acceptance=float(sampler.acceptance_fraction.mean()),
                autocorrelation_ensemble_means=tau.tolist(),
                gap=max(gap),
                check=check.tolist(),
                check_chi=(-2 * logp(check)).tolist(),
                chain_sha256=__import__("hashlib").sha256(chain.tobytes()).hexdigest(),
            )
            entry["runs"].append(rec)
            print(
                model,
                method,
                seed,
                round(time.monotonic() - tic, 1),
                np.round(summary[1], 5),
                round(rec["mean_acceptance"], 3),
                flush=True,
            )
            assert time.monotonic() - tic < 10800
        pool = np.vstack(pool)
        q = np.percentile(pool, [16, 50, 84], axis=0)
        s = np.ptp(np.array(med), axis=0) / (q[2] - q[0])
        k = pool[:, names.index("k")]
        entry.update(
            percentiles=q.tolist(),
            spread=s.tolist(),
            median_check=bool(s.max() < 0.1),
            low_k=float((k < 3).mean()),
            high_k=float((k > 40).mean()),
        )
        if model == "I":
            m = pool[:, 0]
            entry.update(
                x0=np.percentile(1 - m, [16, 50, 84]).tolist(),
                frac_w0_near_minus1=float((pool[:, -1] > -1.001).mean()),
            )
        else:
            entry.update(frac_beta_below_3=float((pool[:, 3] < 3).mean()))
        print("SPREAD", np.round(s, 4), flush=True)
        report["runtime_s"] = time.monotonic() - tic
        Path("posterior_x_" + model + ".json").write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n"
        )
    print("POSTERIOR_X_OK", model, flush=True)


if __name__ == "__main__":
    assert sys.argv[1] in ("I", "II")
    run(sys.argv[1])
