# Reproducing CRM I–IV, edition 8.5

[Deutsch](README_de.md) · [Papers](../../../papers/) · [Edition checksums](papers.json) · [Numerical targets](reference.json)

Start with the fixed parameter points. This separates mistakes in the distance calculation from changes in the fit. Use the longer runs to test sensitivity to parameter bounds, starting values and data selection. The example uses a POSIX shell and CPython 3.12. The numerical work was tested on Apple silicon.

## 1. Prepare a clean copy

Begin at the root of a full checkout of the edition. Use LF line endings and keep the shell open. The separate historical checkout pins the original procedure in `scripts/paper3/cfm_enhanced_analysis.py` to its exact source, including line endings. The corrected scripts are copied from this directory. They read and write files in the current directory. Each reproduction needs a fresh output directory. Never use `python -O`. Several checks use assertions.

```sh
set -eu
source_dir="$PWD"
sandbox="$(mktemp -d)"
cd "$sandbox"
cp -R "$source_dir/scripts/validation/crm85" ./run
git -c core.autocrlf=false clone --no-checkout --no-local "$source_dir" crm_base_lf
git -C crm_base_lf -c core.autocrlf=false switch --detach 3a8a65a4c59fb535586829a94cd9f15c01eaaf82
python3.12 -m venv science
. ./science/bin/activate
python -m pip install numpy==2.4.4 scipy==1.17.1 mpmath==1.3.0 pandas==3.0.2 sympy==1.14.0 matplotlib==3.10.9 emcee==3.1.6
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MPLBACKEND=Agg
cd run
```

## 2. Inputs and quick check

Obtain the exact files in [data_sources.json](data_sources.json) separately. Save them under the listed local names inside `run` and preserve their bytes. The manifest includes URLs and SHA-256 digests. The analysis reads local files. The sources retain their respective terms. For `mgs85.txt` extract only the member `chid_MGSconsensus.dat` from the identified arXiv source archive, preserving its bytes. The SPARC ZIP stays compressed.

| Group | Input | Use |
|---|---|---|
| `distances` | Two Pantheon+ files and two DESI DR2 files | 1,701 light curves before selection, 1,590 after `zHD > 0.01`. Thirteen correlated BAO entries |
| `mgs` | One tabulated SDSS-MGS profile | Low-redshift contribution at z = 0.15 |
| `sparc` | Rotmod archive and two tables | SPARC data for 175 galaxies |
| `cmb` | Three unbinned Planck R3.01 spectra | Diagonal high-multipole TT, TE and EE diagnostic |

```sh
python quick_check.py distances mgs
python quick_check.py
```

The first command checks the input files. The second requires both groups and should end with `FIXED_POINTS_OK`. It evaluates 16 distance scores with separate Gauss–Legendre quadrature, replays 36 compressed-data points using the model evaluator, and checks the scalar bounds. The code profiles a common magnitude offset and, for the joint fits, a free BAO scale. It uses `zHD` in the integral and `1 + zHEL` in the luminosity distance. The full statistical and systematic covariance is symmetrized after a check of the small asymmetry. The historical compressed-data controls also use [the unsuppressed](joint_bao_full.json) and [the suppressed](joint_bao_suppr.json) reference tables.

## 3. Fit the distance data again

```sh
python fetch_sn.py
python fit.py
python verify.py
python joint.py
python verify_sn.py
python paper2.py
python stretch.py
```

With the corrected integration the supernova χ² is about 1402.919 for flat ΛCDM and 1399.134 for CRM I. The sharpness reaches the chosen upper limit of 50. The traditional AIC penalty gives ΔAIC ≈ +0.21 for CRM I. The joint figures with DESI are 1416.139 and 1410.065, respectively, and ΔAIC ≈ −2.07. Consult the bounds for each calculation. The grid for the exploratory hybrid below is narrower. A lower score on fitted observations alone does not demonstrate predictive improvement.

### Running power and compressed early-time observables

```sh
for m in old full desi full_corr desi_corr tab_corr; do
    python r85fit_v2.py "$m"
done
python r85_more.py desi
python r85_more.py desi_corr
python run_slope85.py
python r85verify.py
python r85verify.py more
```

Use `old` to check the published approximation and `tab_corr` for the corrected tabulated case. The four combinations `ee`, `ep`, `pe`, `pp` vary the loading and shift conventions. Keep the corresponding H₀ in km s⁻¹ Mpc⁻¹ and drag horizon in Mpc together. For the historical eight-parameter comparison against two parameters the nominal differences are +1.71 in AIC and +33.98 in BIC. This compression cannot replace a full early-Universe likelihood.

### Scalar reconstruction and currents

```sh
python formen.py ../crm_base_lf
python skalar85.py
python skalar85check.py
python brown85.py
python gravity85.py
python r3test85.py
```

These calculations test formulas, stress-tensor identities, reference expansion histories and selected examples. For the joint target the canonical dust ceiling is about 0.27328. The uniform approximation argument is in Paper III. Its quantifiers concern a fixed continuous target on the stated interval.

## 4. Sampling, predictions and the QCD-inspired test

Run these sections after the distance fits. They require appreciably more time and memory. Use the fixed seeds and one BLAS thread per process. The JSON files preserve settings, parameter bounds and results. Compare scores and numerical diagnostics. Timestamps, timings and some fitted coordinates can differ.

```sh
python posterior_x.py I
python posterior_x.py II
for m in I II fixed; do python sobol.py "$m"; done
```

The next block replays the original row splits, groups repeated observations of the same supernova and separates a redshift-ordered stress test. Hold the full covariance fixed. For grouped prediction the validation block is conditioned on training residuals. The separate sensitivity runs use either linear or logarithmic parameter measures. Compare only runs using the same observables, selection and priors.

```sh
python cv_v3.py ../crm_base_lf
python cv_opt.py ../crm_base_lf
for m in LCDM CRM_I QCD_EXP a_times_H z_direct; do
    python marginal.py "$m" 17
done
python verify_marginal.py
python prior_cross.py
for m in CRM_I QCD_EXP a_times_H z_direct; do
    python marginal_focus.py "$m"
    python cv_vier.py ../crm_base_lf "$m" 17
done
```

Optional checks for the intercept, the free and fixed exponents of Paper II, and two CPL prior boxes follow.

```sh
python cv_pred.py ../crm_base_lf 15
python cv_offset.py ../crm_base_lf 15
for m in C C_beta3; do python cv_ii.py ../crm_base_lf "$m" 17; done
for m in CPL_DESI CPL_BOX; do python cv_cpl.py ../crm_base_lf "$m" 17; done
```

### CRQCM and the constant control

The next commands need `cv_v3.json`, `mar_LCDM.json` and `cv_vier_CRM_I_17.json` from the preceding calculation. In particular, generate the CRM I conditional predictions before `verify_crq.py`. The command-line labels `carbon` and `carbon_end` tie the transition center and width to `q = 1 − t` and `d = 1/(2k)`. The label `eg` in the constant controls sets the directly added CRM function to one and retains the H-dependent term with independent center and width.

```sh
python crq.py all
python verify_crq.py
python crq_limits.py
python crq_nulcheck_v3.py
python crq_int.py mix 18
for m in shared tied linked; do python crq_int.py "$m" 17; done
python crq_plus.py wide 18
for m in carbon carbon_end; do python crq_plus.py "$m" 17; done
for m in eg g tgc; do python crq_null_v2.py "$m" 17; done
```

The reference χ² values are 1406.201 for six shape parameters and 1406.491 for four in the constant control. The difference is about 0.29. The fitted mixture fraction moves from about 0.24 to 0.89 as the sharpness bound grows from 12 to 50. Neither the fraction nor the apparent fit gain identifies a microscopic QCD mechanism. Likelihood averages integrate over declared boxes and use the explicit EXP width convention.

## 5. SPARC comparisons

This branch only needs the SPARC group and the science environment. Match exactly the same radii across stellar mass-to-light assumptions before comparing the scores. The fitted acceleration unit is 10⁻¹⁰ m s⁻². There are 171 galaxies with 3,365 retained radii in the common sample and 140 with 2,684 in the quality subset. The 933 leave-one-galaxy-out calculations still fit stellar normalizations in the withheld galaxy. The score ignores radial covariance.

```sh
python quick_check.py sparc
python sparc85replayb.py
python sparc85fit.py
python sparc85checks.py
python sparc85loo.py
python sparc85masks.py
```

## 6. Optional native CMB solver

Use a separate environment with `make`, Git, a C/C++ toolchain and Python development headers. These instructions assume a POSIX platform with `.so` extension modules and a fresh working directory as in step 1. Review the external source and its license before building. `prepare_solver.py` checks out hi_class at `50f447c4085f90f220c84e5a257bf57f9eb631ca` in a new copy, applies the historical CRM patch, checks the modified files and substitutes two setuptools imports for the build. The original source trees remain untouched.

```sh
python quick_check.py cmb
deactivate
python3.12 -m venv ../solver
. ../solver/bin/activate
python -m pip install numpy==1.26.4 scipy==1.13.1 Cython==3.2.6 setuptools==82.0.1
git clone --no-checkout https://github.com/miguelzuma/hi_class_public.git ../upstream
python prepare_solver.py ../upstream ../crm_base_lf
```

```sh
export PYTHONPATH="$PWD/cfm85_base/python"
python -c 'import classy; print(classy.__file__)'
python cmb85.py grid on,old,ic
python cmb85verify.py grid
python cs85.py
python native85build.py cfm85_base cfm85_native
export PYTHONPATH="$PWD/cfm85_native/python"
python native85.py
export PYTHONPATH="$PWD/cfm85_base/python"
python cmb85growth.py
python cmb85profile.py
unset PYTHONPATH
deactivate
```

Check that the printed module is under `cfm85_base/python`. The historical proxy uses a forced quasistatic prescription. Of 42 grid calls, 37 returned usable values in the reference run. Failed or timed-out calls remain missing. The kinetic comparison produced seven fully dynamical results and six usable pairs. To examine the five expensive automatic calls at zero kinetic modification, run `python cs85auto.py` with the base module selected before deactivating the environment. The reference calls reached a 155 s timeout each. Only compare successful cases. The diagonal statistic over 6,405 points omits multipole covariance and nuisance modeling. It cannot establish a detection.

When reporting a calculation give the [paper DOI and PDF hashes](papers.json), the software commit, input hashes, model bounds and the numerical environment. Keep third-party data, solver builds and generated output outside the checkout.
