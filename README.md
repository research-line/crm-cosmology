# Curvature Relaxation Model (CRM)

[English](README.md) | [Deutsch](README_de.md)

<img src="assets/banner.png" width="100%" alt="Crm Cosmology banner">

**Research code, computational simulation pipelines, and bilingual preprint series for a geometric modified-gravity cosmology program**

[![Version](https://img.shields.io/badge/Version-1.3.2-blue.svg)](pyproject.toml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18728935.svg)](https://doi.org/10.5281/zenodo.18728935)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Attribution](https://img.shields.io/badge/Attribution-NOTICE-blue.svg)](NOTICE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Platforms](https://img.shields.io/badge/Platforms-Windows%20%7C%20Linux%20%7C%20macOS-4EAA25.svg)](pyproject.toml)
[![CI](https://github.com/research-line/crm-cosmology/actions/workflows/ci.yml/badge.svg)](https://github.com/research-line/crm-cosmology/actions/workflows/ci.yml)
[![Level 1 SBOM](https://img.shields.io/badge/Level%201%20SBOM-Plain%20Text-blue.svg)](THIRD_PARTY_LICENSES.txt)
[![Zero-Egress](https://img.shields.io/badge/Privacy-Zero--Egress%20%7C%20Offline-success.svg)](SECURITY.md)
[![RunAsInvoker](https://img.shields.io/badge/Security-RunAsInvoker%20%7C%20Non--Elevation-informational.svg)](SECURITY.md)
[![Security SLA](https://img.shields.io/badge/Security%20SLA-48h%20Response%20%7C%205d%20Triage-blue.svg)](SECURITY.md)
[![Preprint 8.5](https://img.shields.io/badge/Preprint-8.5-blue.svg)](https://doi.org/10.5281/zenodo.25166700)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-research--line-blue.svg)](https://github.com/research-line)
[![Umbrella](https://img.shields.io/badge/Umbrella-open--bricks-purple.svg)](https://github.com/open-bricks)
[![LLM Ready](https://img.shields.io/badge/LLM--Ready-2026--12--13-yellow.svg)](llms.txt)

> [!NOTE]
> **Edition 8.5 · Numerical corrections**
> Start with the [results](#sec-02) and the [reproduction guide](scripts/validation/crm85/README.md). The older Pantheon+ scripts in `scripts/paper3/` document historical calculations. The corrected analysis is in `scripts/validation/crm85/`. See also [llms.txt](llms.txt).

---

<a id="quick-navigation"></a>
## Quick Navigation

| # | Section | Nav Anchor | Description |
|---|---|---|---|
| 01 | [Quick Reference](#quick-reference) | [`#sec-01`](#sec-01) | Executive repository summary and mission parameters |
| 02 | [Headline Scientific Results](#headline-scientific-results) | [`#sec-02`](#sec-02) | Distance tests, field bounds and rotation curves |
| 03 | [Target Personas & Discoverability](#target-personas--discoverability) | [`#sec-03`](#sec-03) | Core researcher archetypes, workflows, and high-intent SEO discovery |
| 04 | [Comparative Matrix & Model Invariants](#comparative-matrix--model-invariants) | [`#sec-04`](#sec-04) | 10-dimension comparison vs $\Lambda\text{CDM}$, $f(R)$, MOND/TeVeS, and Scalar-Tensor |
| 05 | [System Architecture & Pipeline](#system-architecture--pipeline) | [`#sec-05`](#sec-05) | 4-tier computational simulation and Four-View ASCII Topology Projection |
| 06 | [Curated Verification Lifecycle](#curated-verification-lifecycle) | [`#sec-06`](#sec-06) | 7-step sequence diagram from theoretical action to Zenodo archival |
| 07 | [Governance & Research Invariants](#governance--research-invariants) | [`#sec-07`](#sec-07) | 10 non-negotiable research, security, and reproducibility standards |
| 08 | [Core Papers: Theoretical Series](#core-papers--theoretical-series) | [`#sec-08`](#sec-08) | Papers I--IV bilingual LaTeX and PDF preprint manuscripts |
| 09 | [Extension Papers: Saturation Theorem](#extension-papers--saturation-theorem) | [`#sec-09`](#sec-09) | Papers V--VI, mathematical saturation gates, and QG-CRM |
| 10 | [MCMC Data Reproduction & Datasets](#mcmc-data-reproduction--datasets) | [`#sec-10`](#sec-10) | Inputs and commands for the reproducible analysis |
| 11 | [hi_class Patch Documentation](#hi_class-patch-documentation) | [`#sec-11`](#sec-11) | Historical hi_class proxy and kinetic test |
| 12 | [Sibling Research & Ecosystem Matrix](#sibling-research--ecosystem-matrix) | [`#sec-12`](#sec-12) | 16 partner repositories across research-line, open-bricks, and ellmos-ai |
| 13 | [Discovery & LLM Context](#discovery--llm-context) | [`#sec-13`](#sec-13) | Machine-readable indexing, search keywords, and persona mapping |
| 14 | [Level 1 SBOM & Third-Party Licenses](#level-1-sbom--third-party-licenses) | [`#sec-14`](#sec-14) | Scientific library inventory, Level 1 SBOM, and RunAsInvoker non-elevation |
| 15 | [Repository Structure](#repository-structure) | [`#sec-15`](#sec-15) | Detailed folder taxonomy across papers, scripts, data, and tests |
| 16 | [Testing & Reproducibility](#testing--reproducibility) | [`#sec-16`](#sec-16) | Pytest execution, contract verification, and mathematical gates |
| 17 | [Security Policy & Coordinated Disclosure](#security-policy--coordinated-disclosure) | [`#sec-17`](#sec-17) | 48h response SLA, 5-day triage, contacts, and reporting instructions |
| 18 | [License & Statutory Liability Limitation](#license--statutory-liability-limitation) | [`#sec-18`](#sec-18) | Permissive CC-BY-4.0 license, § 521 BGB disclaimer, and open-science reuse |

---

<a id="sec-01"></a><a id="quick-reference"></a><a id="1-quick-reference"></a><a id="schnellreferenz"></a><a id="1-schnellreferenz"></a>
## 1. Quick Reference

The Curvature Relaxation Model (CRM) asks whether a bounded curvature contribution can account for cosmic acceleration and help explain galaxy dynamics. The title of the series describes the research question. The complete replacement of the dark sector remains a hypothesis.

- **Primary Repository:** [research-line/crm-cosmology](https://github.com/research-line/crm-cosmology)
- **Concept DOI:** [10.5281/zenodo.18728935](https://doi.org/10.5281/zenodo.18728935)
- **Latest Zenodo v8.5 Record:** [10.5281/zenodo.25166700](https://doi.org/10.5281/zenodo.25166700)
- The software version in `pyproject.toml` remains `v1.3.2`. The preprint has its own version history.
- The [repository license](LICENSE) is CC BY 4.0. External data and software retain their own terms.
- The new analysis runs offline with local input files. Data acquisition is a separate step.

---

<a id="sec-02"></a><a id="headline-scientific-results"></a><a id="2-headline-scientific-results"></a><a id="zentrale-wissenschaftliche-ergebnisse"></a><a id="2-zentrale-wissenschaftliche-ergebnisse"></a>
## 2. Headline Scientific Results

The eight [preprints](#sec-08) test different parts of a possible theory. The expansion law, the canonical field, the perturbation proxy and the galactic force law have distinct assumptions. A common relativistic model with a fit to all the observations remains open.

| Test | Result in edition 8.5 | Interpretation |
|---|---|---|
| I · 1,590 Pantheon+ light curves | χ² = 1399.13 for CRM and 1402.92 for flat ΛCDM. Nominal ΔAIC = +0.21 | The sharpness reaches the imposed bound of 50. |
| I · Pantheon+ and 13 DESI DR2 measurements | Nominal ΔAIC = −2.07 for CRM with a free distance scale | A CRM and QCD-inspired mixture reaches χ² = 1406.20. It costs three additional shape parameters relative to CRM and has ΔAIC = +2.14 against CRM. |
| II · Power law | Fixing β = 3 costs 0.20 in χ² on the supernovae | The previous preference for β near two is withdrawn. |
| II · Historical reconstruction | Eight parameters versus two give ΔAIC = +1.71 and ΔBIC = +33.98 | The inferred expansion scale depends on the baryon loading and shift parameter. |
| III · Canonical field | Dust ceiling ≈ 0.27328 for one joint target with matter coefficient ≈ 0.329 | A single tanh² potential also has a strictly positive uniform error under the stated assumptions. Discrete noisy data require a separate test. |
| III · Diagonal high-ℓ CMB residuals | 6625.16 at a historical proxy point and 6628.81 for the reference | This diagnostic uses a background with cold dark matter. The six successful pairs with modified kineticity change the direction of the comparison under dynamical evolution. |
| IV · Rotation curves | 171 galaxies on 3,365 common radii. Quality selection leaves 140 on 2,684 radii. | The comparison with a fixed acceleration scale depends on the bounds on stellar mass. |

Differences are candidate minus reference. The information criteria are nominal, especially near parameter boundaries. The [reproduction guide](scripts/validation/crm85/README.md) includes the data hashes, parameter vectors, diagnostics and the two numerical corrections. The figures below document earlier runs. For current results use the tables and figures in the papers.

### Figures from earlier analyses

| CMB Spectrum Comparison | MCMC Posterior Contours |
|---|---|
| ![CMB TT power spectrum comparison](figures/paper1/cfm_cl_comparison.png) | ![cfm_fR MCMC posterior corner plot](figures/paper2/cfm_contour.png) |

| MOND MCMC Posterior | SPARC Radial Acceleration Relation (RAR) |
|---|---|
| ![CFM plus MOND MCMC posterior plot](figures/paper3/CFM_MOND_MCMC_Posteriors.png) | ![SPARC radial acceleration relation comparison](results/paper4/sparc/rar_full_sparc.png) |

---

<a id="sec-03"></a><a id="target-personas--discoverability"></a><a id="3-target-personas--discoverability"></a><a id="zielgruppen--auffindbarkeit"></a><a id="3-zielgruppen--auffindbarkeit"></a>
## 3. Target Personas & Discoverability

`crm-cosmology` is architected for four specialized research and technical personas across theoretical physics, computational astrophysics, peer review, and autonomous AI reasoning:

### [PERSONA-01] Theoretical Cosmologists & Modified Gravity Researchers
- **Objective:** Formulating geometric actions, investigating $f(R)$ scalaron dynamics, testing Horndeski/EFT proxies, and developing ultraviolet completions (QG-CRM).
- The papers derive conditions for scalar reconstructions and examine explicit counterexamples to stronger claims.
- **High-Intent Queries:**
  - `curvature relaxation model CRM cosmology`
  - `modified gravity f(R) gravity without dark sector`
  - `Horndeski scalaron dynamics MCMC preprint`
  - `quantum quadratic gravity UV completion QG-CRM`

### [PERSONA-02] Computational Astrophysicists & MCMC Data Modelers
- **Objective:** Executing Boltzmann perturbation solvers (CLASS/hi_class), conducting parameter estimation with emcee, and confronting models with cosmological observations.
- The new scripts reproduce distance fits and test the sensitivity of the CMB and SPARC comparisons.
- **High-Intent Queries:**
  - `Planck 2018 CMB hi_class cfm_fR Python MCMC`
  - `Pantheon+ SPARC rotation curves CRM analysis`
  - `hi_class Boltzmann solver patch modified gravity`
  - `radial acceleration relation SPARC modified gravity`

### [PERSONA-03] Open-Science & Mathematical Physics Peer Reviewers
- **Objective:** Auditing bilingual preprint series (Papers I--VI), verifying mathematical proof gates, inspecting Selberg hyperbolic controls, and evaluating boundary quotients ($D'$).
- **Core Value:** Complete LaTeX source code, compiled PDFs, fail-closed pytest gatekeeper suites, and immutable Zenodo DOI archival records.
- **High-Intent Queries:**
  - `dark energy alternative curvature saturation theorem`
  - `CRM papers I II III IV LaTeX PDF Zenodo`
  - `open science cosmology research code papers`
  - `baryon only universe MCMC reproduction`

### [PERSONA-04] Autonomous AI Research Agents & Symbolic/Numerical Evaluators
- **Objective:** Automated literature indexing, semantic reasoning over theoretical actions, deterministic test suite execution, and local-first verification.
- **Core Value:** Standardized machine-readable [`llms.txt`](llms.txt), 18-point dual-anchor navigation parity, unprivileged `RunAsInvoker` certification, and 100% offline zero-egress operation.
- **High-Intent Queries:**
  - `llms.txt crm cosmology research-line`
  - `zero egress reproducible cosmology test suite`
  - `runasinvoker modified gravity python test suite`
  - `invariant cross reference matrix research-line`

---

<a id="sec-04"></a><a id="comparative-matrix--model-invariants"></a><a id="4-comparative-matrix--model-invariants"></a><a id="vergleichsmatrix--modell-invarianten"></a><a id="4-vergleichsmatrix--modell-invarianten"></a>
## 4. Comparative Matrix & Model Invariants

These columns describe common examples. Assumptions differ across models within each family. For the scope of the CRM calculations see [Section 2](#sec-02).

| Dimension / Capability | Standard $\Lambda\text{CDM}$ | Standard $f(R)$ Gravity | MOND / TeVeS / RMOND | General Scalar-Tensor | Curvature Relaxation Model (CRM) |
|---|---|---|---|---|---|
| **1. Dark Energy Mechanism** (`INV-DET-01`) | Cosmological Constant $\Lambda$ (coincidence problem) | Vacuum curvature / Scalaron $R + f(R)$ | Empirical scalar or dark fluid | Slow-roll quintessence scalar $V(\phi)$ | Phenomenological saturation, with restrictions on scalar realizations |
| **2. Dark Matter & Halo Resolution** (`INV-ZERO-02`) | Cold Dark Matter (CDM) particles (undetected) | Incomplete (requires dark matter halos) | Acceleration scale $a_0 \approx 1.2 \times 10^{-10}\text{ m/s}^2$ | Incomplete (relies on CDM particle halos) | Power-law background test. The scalaron fails as early matter. Lensing, screening and a unified force law remain open. |
| **3. Planck 2018 CMB TT+TE+EE Fit** (`INV-USER-03`) | Canonical Baseline ($\Delta\chi^2 = 0.0$) | Mixed (fine-tuning needed to evade solar tests) | Difficult (third acoustic peak tension) | Similar to $\Lambda\text{CDM}$ with extra degrees of freedom | Diagnostic on a cold-dark-matter background. A full likelihood for a baryonic model remains open. |
| **4. GW Speed Compliance ($c_{\text{gw}} = c$)** (`INV-DATA-04`) | Trivial ($c_{\text{gw}} = c$) | Strictly compliant ($\alpha_T = 0$) | Severe fine-tuning / disformal constraints | Many Horndeski models ruled out by GW170817 | Luminal tensors in the tested proxy. Other sectors require separate checks. |
| **5. Galactic RAR on SPARC 171 Galaxies** (`INV-GATE-05`) | Requires individual halo profile tuning | Requires individual halo tuning | Natural match to empirical McGaugh relation | Requires external CDM halos | Empirical acceleration law at fixed radii. A joint fit of the action remains open. |
| **6. Mathematical Saturation Law** (`INV-ARCH-06`) | N/A (linear Einstein field equations) | Ad-hoc power-law or polynomial | Empirical interpolation functions $\mu(x)$ | Phenomenological scalar potentials | **Saturation Theorem (Paper V) with smooth collar classification & $D'$ quotient** |
| **7. Boltzmann Code Integration** (`INV-PLAT-07`) | Native CLASS / CAMB | Standard EFTCAMB / hi_class | Custom patched CAMB (e.g. Skordis-Zlosnik) | Generic hi_class EFT parameterization | Historical hi_class proxy with an explicit kinetic sensitivity test |
| **8. 100% Offline & Zero-Egress Boundary** (`INV-OPEN-08`) | Academic codebases, varied packaging | Academic codebases, varied packaging | Academic codebases, varied packaging | Academic codebases, varied packaging | The 8.5 computations use local inputs. |
| **9. Machine-Readable LLM Parity** (`INV-LLM-09`) | Absent | Absent | Absent | Absent | **Standardized [`llms.txt`](llms.txt) context manifest & 18-point dual navigation** |
| **10. Security Disclosure & SLA** (`INV-SLA-10`) | Informal academic communication | Informal academic communication | Informal academic communication | Informal academic communication | **Binding 48h Response SLA & 5-day triage via [`SECURITY.md`](SECURITY.md)** |

---

<a id="sec-05"></a><a id="system-architecture--pipeline"></a><a id="5-system-architecture--pipeline"></a><a id="systemarchitektur--pipeline"></a><a id="5-systemarchitektur--pipeline"></a>
## 5. System Architecture & Pipeline

### Four-View Architectural Topology Projection

```text
========================================================================================
[VIEW 1: CLI HARNESSES & REPRODUCIBILITY CONTROLS]
----------------------------------------------------------------------------------------
 +---------------------------+  +---------------------------+  +-----------------------+
 | Standalone MCMC Harnesses |  | Mathematical Proof Gate   |  | Automated Pytest      |
 | (scripts/paper1..paper5/) |  | Suites (tests/)           |  | Contract Verifier     |
 +-------------+-------------+  +-------------+-------------+  +-----------+-----------+
               |                              |                            |
               +------------------------------+----------------------------+
                                              | (bounded out-of-process CLI)
                                              v
========================================================================================
[VIEW 2: GEOMETRIC COSMOLOGY & BOLTZMANN INTEGRATION CORE]
----------------------------------------------------------------------------------------
 +------------------------------------------------------------------------------------+
 | Python 3.10-3.13 Numerical Cosmology Core (NumPy, SciPy, Matplotlib, emcee)        |
 |                                                                                    |
 |   hi_class perturbation test      Scalar field bound           Rotation curves     |
 |   Half-braiding proxy             Canonical dust               171 SPARC galaxies  |
 |   Dynamical evolution             Positive shift charge        Fixed common radii  |
 +-----------------------------+------------------------------------+-----------------+
                               |                                    |
                    (parameter estimation)                 (mathematical proof gates)
                               v                                    v
========================================================================================
[VIEW 3: MCMC CHAINS, OBSERVATIONAL DATA & NUMERICAL SENSITIVITY] [VIEW 4: OPEN-SCIENCE LEDGER, PROOF GATES & CITATION ARCHIVE]
----------------------------------------------------------------  -------------------------------------------------------------
 Curated Observational Datasets (Planck / Pantheon+ / SPARC)      Immutable Research Evidence & Zenodo Ledger
 +-------------------------------------------------------------+  +-----------------------------------------------------------+
 | Planck 2018 diagonal high-multipole residuals               |  | Zenodo preprints 8.5 and earlier versions                  |
 | Pantheon+ Type Ia Supernova Covariance Matrices             |  | Bilingual LaTeX/PDF Preprint Series (Papers I - VI)       |
 | SPARC Galactic Rotation Curves (171 Disk Galaxies)          |  | Level 1 SBOM Plain-Text Invariant Manifest (INV-01..10)   |
 +-------------------------------------------------------------+  +-----------------------------------------------------------+
```

### Visual Simulation & Patch Pipeline

```mermaid
flowchart TD
    subgraph Theory ["Theoretical Foundations (Papers I - VI)"]
        T1["Curvature Relaxation Action (f(R) & Saturation Scalar)"]
        T2["EFT / Horndeski Proxy Functions: α_M(a), α_B(a)"]
        T3["Saturation Theorem & QG-CRM (Quantum Quadratic UV)"]
    end

    subgraph Infrastructure ["Code & Patch Pipeline"]
        C1["hi_class Boltzmann Code Patch (scripts/patch_cfm.py)"]
        C2["Python MCMC & Numerical Diagnostics Harness"]
    end

    subgraph Datasets ["Observational Datasets"]
        D1["Planck 2018 TT, TE, EE · ℓ ≥ 30"]
        D2["Pantheon+ Supernova SNe Ia Dataset"]
        D3["SPARC Galaxy Rotation Curves & MOND"]
    end

    subgraph Verification ["Deterministic Gatekeeper (INV-GATE-05)"]
        V1["File hashes and numerical checks"]
        V2["Zero-Egress & RunAsInvoker Boundary"]
    end

    subgraph Outputs ["Reproducible Artifacts"]
        O1["Power spectra and diagonal residuals"]
        O2["Bilingual Paper Series (EN & DE PDFs)"]
        O3["Zenodo Archival Records (DOI 10.5281/zenodo.18728935)"]
    end

    Theory --> Infrastructure
    Infrastructure --> Datasets
    Datasets --> Verification
    Verification --> Outputs
```

---

<a id="sec-06"></a><a id="curated-verification-lifecycle"></a><a id="6-curated-verification-lifecycle"></a><a id="kuratierter-verifikations-lebenszyklus"></a><a id="6-kuratierter-verifikations-lebenszyklus"></a>
## 6. Curated Verification Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Theorist as Theorist / Researcher
    participant Repo as crm-cosmology Repo
    participant Solver as hi_class Boltzmann Engine
    participant Data as Planck / Pantheon+ / SPARC
    participant Sampler as emcee MCMC Sampler
    participant Gates as Proof & Gatekeeper Suite
    participant Zenodo as Zenodo Open-Science DOI

    Theorist->>Repo: Specify the perturbation proxy (cfm_fR)
    Repo->>Solver: Apply native C patch (scripts/patch_cfm.py)
    Data-->>Repo: Supply observational likelihood data (CMB/SN/SPARC)
    Note over Repo,Sampler: Zero-Egress Offline Boundary (INV-ZERO-02) & RunAsInvoker Non-Elevation (INV-USER-03)
    Repo->>Sampler: Execute parameter estimation & MCMC sampling
    Sampler-->>Repo: Compare diagonal scores and solver outcomes
    Repo->>Gates: Run deterministic proof gates & contract tests (pytest)
    Note over Gates,Theorist: Check file identity and assumptions (INV-GATE-05)
    Gates-->>Theorist: Diagnostics, remaining limitations and preprints
    Theorist->>Zenodo: Permanent archival deposit (concept DOI 10.5281/zenodo.18728935)
```

---

<a id="sec-07"></a><a id="governance--research-invariants"></a><a id="7-governance--research-invariants"></a><a id="governance--forschungs-invarianten"></a><a id="7-governance--forschungs-invarianten"></a>
## 7. Governance & Research Invariants

Every release of `crm-cosmology` enforces ten invariant research and security contracts:

| Invariant ID | Title | Operational Contract & Verification |
|---|---|---|
| `INV-DET-01` | Deterministic Numerical Verification | Compare fixed points before refitting. Report the seeds and tolerances used. Optimization and solver paths may differ by environment. |
| `INV-ZERO-02` | 100% Offline & Zero-Egress Privacy | Zero outbound network calls, zero telemetry, and zero cloud dependencies during all computational runs. |
| `INV-USER-03` | Unprivileged Execution / RunAsInvoker | All scripts and test suites execute without root or administrative privileges in user space. |
| `INV-DATA-04` | Curated Evidence Non-Pollution Boundary | External raw datasets (`data/raw/`) remain isolated and gitignored; repository trees stay clean and reproducible. |
| `INV-GATE-05` | Fail-Closed Gate Architecture | Mathematical proof gates fail closed upon uncertainty; non-closed physical gates ($D'$) are explicitly documented. |
| `INV-ARCH-06` | Bilingual Paper Series & Zenodo Archival | All manuscripts exist in English and German in LaTeX source and compiled PDF, anchored to immutable Zenodo DOIs. |
| `INV-PLAT-07` | Cross-Platform Environment Parity | Codebase operates identically across Windows, Linux (Ubuntu/WSL), and macOS with resilient path handling. |
| `INV-OPEN-08` | Permissive Open-Science CC-BY-4.0 | Unrestricted scholarly reuse, citation attribution, and open-source scientific software distribution. |
| `INV-LLM-09` | Machine-Readable LLM Parity | Structured discovery via [`llms.txt`](llms.txt), explicit prompt context, and 18-point navigation anchors. |
| `INV-SLA-10` | 48-Hour Security Response & 5-Day Triage | Coordinated disclosure SLA via GitHub Private Advisories and `security@open-bricks.org`. |

---

<a id="sec-08"></a><a id="core-papers--theoretical-series"></a><a id="8-core-papers--theoretical-series"></a><a id="kernpublikationen--theoretische-serie"></a><a id="8-kernpublikationen--theoretische-serie"></a>
## 8. Core Papers: Theoretical Series

| Paper | English Manuscript | German Manuscript | Topic & Scope |
|---|---|---|---|
| **Paper I** | [`papers/Paper1_EN.tex`](papers/Paper1_EN.tex) · [PDF](papers/Paper1_EN.pdf) | [`papers/Paper1_DE.tex`](papers/Paper1_DE.tex) · [PDF](papers/Paper1_DE.pdf) | Distance integral, sampling, Pantheon+, DESI and QCD-inspired comparison |
| **Paper II** | [`papers/Paper2_EN.tex`](papers/Paper2_EN.tex) · [PDF](papers/Paper2_EN.pdf) | [`papers/Paper2_DE.tex`](papers/Paper2_DE.tex) · [PDF](papers/Paper2_DE.pdf) | Constant and running powers, baryon loading and compressed CMB constraints |
| **Paper III** | [`papers/Paper3_EN.tex`](papers/Paper3_EN.tex) · [PDF](papers/Paper3_EN.pdf) | [`papers/Paper3_DE.tex`](papers/Paper3_DE.tex) · [PDF](papers/Paper3_DE.pdf) | Dust ceiling, scalar potential and perturbation tests |
| **Paper IV** | [`papers/Paper4_EN.tex`](papers/Paper4_EN.tex) · [PDF](papers/Paper4_EN.pdf) | [`papers/Paper4_DE.tex`](papers/Paper4_DE.tex) · [PDF](papers/Paper4_DE.pdf) | Charge, vector action, static solutions and SPARC on common radii |

---

<a id="sec-09"></a><a id="extension-papers--saturation-theorem"></a><a id="9-extension-papers--saturation-theorem"></a><a id="erweiterungspublikationen--saettigungstheorem"></a><a id="9-erweiterungspublikationen--saettigungstheorem"></a>
## 9. Extension Papers: Saturation Theorem

| Paper | English Manuscript | German Manuscript | Topic & Scope | Zenodo DOI |
|---|---|---|---|---|
| **Paper V** | [`papers/extensions/Paper5_EN.tex`](papers/extensions/Paper5_EN.tex) | [`papers/extensions/Paper5_DE.tex`](papers/extensions/Paper5_DE.tex) | The Saturation Theorem: conditional projective-collar normal form for tanh saturation | [10.5281/zenodo.19036188](https://doi.org/10.5281/zenodo.19036188) |
| **Paper VI** | [`papers/extensions/Paper6_EN.tex`](papers/extensions/Paper6_EN.tex) | [`papers/extensions/Paper6_DE.tex`](papers/extensions/Paper6_DE.tex) | QG-CRM: Ultraviolet Completion via Quantum Quadratic Gravity (Draft) | [10.5281/zenodo.19352448](https://doi.org/10.5281/zenodo.19352448) |

### Mathematical Saturation Gates & D' Audit

Paper V proves that Axioms A--D together with signed interior composition imply an Abel/collar structure; the exact $\tanh$ representative appears once the projective boundary quotient $D'$ is imposed. The repository features verified evidence ledgers:

- **Metaphor-Transfer Invariant Audit:**
  [`research/crm-v/CRM5_METAPHOR_AUDIT_INVARIANTS_V1_2026-08-26.md`](research/crm-v/CRM5_METAPHOR_AUDIT_INVARIANTS_V1_2026-08-26.md)
  `python -m pytest tests/test_metaphor_transfer_invariants.py -q`
- **Global-Group Monotonicity Lemma:**
  [`research/crm-v/CRM5_MONOTONICITY_LEMMA_GLOBAL_GROUP_V1_2026-08-26.md`](research/crm-v/CRM5_MONOTONICITY_LEMMA_GLOBAL_GROUP_V1_2026-08-26.md)
  `python -m pytest tests/test_global_monotonicity_lemma.py -q`
- **Axiom C Bump Separation Gate:**
  [`research/crm-v/CRM5_DPRIME_TANH_EPSILON_BUMP_C_INDEPENDENCE_SEPARATION_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_TANH_EPSILON_BUMP_C_INDEPENDENCE_SEPARATION_V1_2026-08-26.md)
  `python -m pytest tests/test_axiom_c_bump_separation_gate.py -q`
- **Smooth-Collar Classification Gate:**
  [`research/crm-v/CRM5_SMOOTH_COLLAR_OPERATIONS_CLASSIFICATION_V1_2026-08-26.md`](research/crm-v/CRM5_SMOOTH_COLLAR_OPERATIONS_CLASSIFICATION_V1_2026-08-26.md)
  `python -m pytest tests/test_smooth_collar_classification_gate.py -q`
- **Projective-Balance Gauge Audit:**
  [`research/crm-v/CRM5_DPRIME_PROJECTIVE_BALANCE_GAUGE_AUDIT_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_PROJECTIVE_BALANCE_GAUGE_AUDIT_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_projective_balance_gauge.py -q`
- **Selberg Hyperbolic Positive-Control:**
  [`research/crm-v/CRM5_SELBERG_HYPERBOLIC_POSITIVE_CONTROL_V1_2026-08-26.md`](research/crm-v/CRM5_SELBERG_HYPERBOLIC_POSITIVE_CONTROL_V1_2026-08-26.md)
  `python -m pytest tests/test_selberg_hyperbolic_positive_control.py -q`
- **2D Yang-Mills Heat Kernel Candidate Gate:**
  [`research/crm-v/CRM5_DPRIME_2DYM_HEAT_KERNEL_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_2DYM_HEAT_KERNEL_V1_2026-08-26.md)
  `python scripts/paper5/dprime_2d_ym_heat_kernel_gate.py`
- **Preregistered LQA 2D Trajectory Gate:**
  [`research/crm-v/CRM5_LQA_2D_TRAJECTORY_RPROJ_V1_2026-08-26.md`](research/crm-v/CRM5_LQA_2D_TRAJECTORY_RPROJ_V1_2026-08-26.md)
  `python scripts/paper5/dprime_lqa_2d_trajectory_gate.py`
- **External IR-Safe Composition Search:**
  [`research/crm-v/CRM5_DPRIME_EXTERNAL_IR_SAFE_COMPOSITION_SEARCH_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_EXTERNAL_IR_SAFE_COMPOSITION_SEARCH_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_external_ir_safe_composition_gate.py -q`
- **Massless RG-Flow Scattering Audit:**
  [`research/crm-v/CRM5_DPRIME_IR_SAFE_EXACT_COMPOSITION_SOURCE_SEARCH_V2_2026-08-26.md`](research/crm-v/CRM5_DPRIME_IR_SAFE_EXACT_COMPOSITION_SOURCE_SEARCH_V2_2026-08-26.md)
  `python -m pytest tests/test_dprime_massless_rg_scattering_gate.py -q`
- **Integrable Defect-Fusion Audit:**
  [`research/crm-v/CRM5_DPRIME_INTEGRABLE_DEFECT_FUSION_SOURCE_SEARCH_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_INTEGRABLE_DEFECT_FUSION_SOURCE_SEARCH_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_integrable_defect_fusion_gate.py -q`
- **Journal Evidence Ledger:**
  [`research/crm-v/CRM5_DPRIME_EVIDENCE_LEDGER_JOURNAL_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_EVIDENCE_LEDGER_JOURNAL_V1_2026-08-26.md)
  `python scripts/paper5/build_dprime_evidence_ledger.py`

---

<a id="sec-10"></a><a id="mcmc-data-reproduction--datasets"></a><a id="10-mcmc-data-reproduction--datasets"></a><a id="mcmc-datenreproduktion--datensaetze"></a><a id="10-mcmc-datenreproduktion--datensaetze"></a>
## 10. MCMC Data Reproduction & Datasets

### Reproduce the corrected results

Follow the [edition 8.5 guide](scripts/validation/crm85/README.md) in a new directory. Check `data_sources.json` before running `quick_check.py`. The two supernova corrections affect both distances and inference. Historical scripts and plots remain available for comparison. Their directory numbering predates the current paper structure.

### Historical environment

```bash
# Clone the repository
git clone https://github.com/research-line/crm-cosmology.git
cd crm-cosmology

# Install Python scientific dependencies
pip install -r requirements.txt
```

### Archived comparisons

The older workflows under `scripts/paper1/` through `scripts/paper4/` are retained for provenance. The supernova fits with the endpoint error, the sampling example with a fixed transition time and the changing radius masks must be read with the qualifications in the papers. Use the 8.5 scripts for new analyses.

---

<a id="sec-11"></a><a id="hi_class-patch-documentation"></a><a id="11-hi_class-patch-documentation"></a><a id="hi_class-patch-dokumentation"></a><a id="11-hi_class-patch-dokumentation"></a>
## 11. hi_class Patch Documentation

The historical `scripts/patch_cfm.py` adds the `cfm_fR` proxy to [hi_class](https://github.com/miguelzuma/hi_class_public). Its input amplitude is u. The implemented running is α_M(a) = u n aⁿ/(1 + u aⁿ) with α_B = −α_M/2. Metric f(R) has α_B = −α_M in these conventions. See Paper III for the effect of this distinction and the separate kinetic test.

| # | Modified File | Location | Functional Change |
|---|---|---|---|
| 0 | `include/background.h` | `gravity_model` enum | Adds `cfm_fR` to the gravity model enumeration |
| 1 | `gravity_models_smg.c` | `gravity_models_init()` | Registers `cfm_fR` as a new gravity model with 3 physical parameters |
| 2 | `gravity_models_smg.c` | `gravity_functions_smg()` | Computes the phenomenological coupling functions for the specified amplitude and exponent |
| 3 | `gravity_models_smg.c` | `gravity_print_stdout_smg()` | Prints the local parameter values |
| 4 | `gravity_models_smg.c` | Error dispatch | Adds `cfm_fR` to the list of recognized models |

---

<a id="sec-12"></a><a id="sibling-research--ecosystem-matrix"></a><a id="12-sibling-research--ecosystem-matrix"></a><a id="geschwister-forschungsnetzwerk--oekosystem-matrix"></a><a id="12-geschwister-forschungsnetzwerk--oekosystem-matrix"></a>
## 12. Sibling Research & Ecosystem Matrix

`crm-cosmology` is integrated within the `research-line` and `open-bricks` open-science ecosystem:

| Repository | Scope / Focus | Synergy with CRM Cosmology |
|---|---|---|
| [`research-line/abc-hct`](https://github.com/research-line/abc-hct) | Hecke curves & Manin-Hecke quotients | Deterministic mathematical certification harness |
| [`research-line/functional-stability-theory`](https://github.com/research-line/functional-stability-theory) | Functional stability & operator theory | Formal dynamical stability proofs and collar bounds |
| [`research-line/fst-nash`](https://github.com/research-line/fst-nash) | Game-theoretic equilibria | Conceptual game-theoretic foundation of Paper I |
| [`research-line/prompt-archaeology-casestudy2`](https://github.com/research-line/prompt-archaeology-casestudy2) | Scholarly prompt archaeology | Open-science verification and LLM research methodology |
| [`research-line/connes-cvs`](https://github.com/research-line/connes-cvs) | Noncommutative spectral triples | Mathematical foundations for UV quantum gravity |
| [`research-line/rh-even-dominance`](https://github.com/research-line/rh-even-dominance) | Riemann Hypothesis operator parity | Spectral analysis and eigenvalue bounds |
| [`research-line/economic-sanctions-coercive-diplomacy`](https://github.com/research-line/economic-sanctions-coercive-diplomacy) | Quantitative international policy | Statistical regression & high-dimensional data modeling |
| [`open-bricks/open-bricks`](https://github.com/open-bricks) | Umbrella software registry | Governance, packaging, and open-source standards |
| [`open201miles/decision-clicker`](https://github.com/open201miles/decision-clicker) | Single-canon decision ledger | Structured policy change tracking and undo mechanics |
| [`open201miles/clip-storyboard-director`](https://github.com/open201miles/clip-storyboard-director) | Local-first storyboard engine | Offline-first media pipeline architecture |
| [`open201miles/system-auditor`](https://github.com/open201miles/system-auditor) | Host audit & diagnostic ledger | Cross-platform invariant enforcement and environment audits |
| [`dev-bricks/safe-start-for-codex`](https://github.com/dev-bricks/safe-start-for-codex) | Subagent sandbox launcher | Zero-egress unprivileged execution boundaries |
| [`entertain-and-more/CultureEvolution`](https://github.com/entertain-and-more/CultureEvolution) | Simulation & strategy engine | Agent-based dynamics and macroscopic attractors |
| [`file-bricks/WinStorePackager`](https://github.com/file-bricks/WinStorePackager) | MSIX packaging automation | Clean reproducible distribution workflows |
| [`doc-bricks/DokuZen`](https://github.com/doc-bricks/DokuZen) | Markdown publishing engine | Technical documentation generation |
| [`doc-bricks/UniversalDocsGrabber`](https://github.com/doc-bricks/UniversalDocsGrabber) | Offline document acquisition | Local scholarly literature ingestion |

---

<a id="sec-13"></a><a id="discovery--llm-context"></a><a id="13-discovery--llm-context"></a><a id="auffindbarkeit--llm-kontext"></a><a id="13-auffindbarkeit--llm-kontext"></a>
## 13. Discovery & LLM Context

For AI agents, autonomous code evaluators, and search systems:

- Canonical Discovery Document: [`llms.txt`](llms.txt)
- Marketing & Discoverability Audit: [`MARKETING-LOG.txt`](MARKETING-LOG.txt)
- Machine-Readable Citations: [`CITATION.cff`](CITATION.cff)
- Target Audiences: Theoretical Cosmologists, Computational Astrophysicists, Open-Science Reviewers, AI Research Agents.
- Primary Search Queries: `curvature relaxation model CRM cosmology`, `modified gravity f(R) gravity without dark sector`, `Planck 2018 CMB hi_class cfm_fR Python MCMC`, `Horndeski scalaron dynamics MCMC preprint`.

---

<a id="sec-14"></a><a id="third-party-licenses"></a><a id="level-1-sbom--third-party-licenses"></a><a id="14-level-1-sbom--third-party-licenses"></a><a id="drittanbieter-lizenzen"></a><a id="level-1-sbom--drittanbieter-lizenzen"></a><a id="14-level-1-sbom--drittanbieter-lizenzen"></a>
## 14. Level 1 SBOM & Third-Party Licenses

All external libraries, mathematical solvers, and tools are audited under permissive open licenses:
- **NumPy & SciPy:** BSD 3-Clause License
- **Matplotlib:** PSF-based / Matplotlib License
- **emcee:** MIT License
- **CLASS & hi_class:** MIT-style / CLASS License
- **pytest & Ruff:** MIT License / Apache License 2.0

See [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) for the full Level 1 SBOM inventory, the Invariant Cross-Reference Matrix table, unprivileged `RunAsInvoker` non-elevation certification, and zero-copyleft guarantees. A machine-readable plain-text companion is available at [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt).

---

<a id="sec-15"></a><a id="repository-structure"></a><a id="15-repository-structure"></a><a id="repository-struktur"></a><a id="15-repository-struktur"></a>
## 15. Repository Structure

```
crm-cosmology/
  README.md                    # Canonical English documentation
  README_de.md                 # Canonical German documentation
  CONTRIBUTING.md              # Bilingual contribution guidelines & quality gates
  LICENSE                      # Creative Commons Attribution 4.0 International
  SECURITY.md                  # Bilingual security policy & 48h SLA
  THIRD_PARTY_LICENSES.md      # Level 1 SBOM & Invariant cross-reference matrix
  THIRD_PARTY_LICENSES.txt     # Level 1 SBOM plain-text companion & invariant inventory
  MARKETING-LOG.txt            # Discoverability audit & persona mappings
  CITATION.cff                 # CFF citation metadata (Zenodo DOI)
  CHANGELOG.md                 # Version history (Keep a Changelog)
  llms.txt                     # LLM / AI agent discovery manifest
  pyproject.toml               # PEP 621 packaging & test configuration
  requirements.txt             # Python scientific computing dependencies
  papers/                      # Core Papers I-IV (LaTeX + PDF, EN + DE)
    extensions/                # Extension Papers V-VI (LaTeX + PDF, EN + DE)
  scripts/                     # Cosmological simulation & analysis scripts
    validation/crm85/          # Edition 8.5 reproductions and diagnostics
    paper1/                    # Paper I: CMB, MCMC analysis
    paper2/                    # Paper II: Model comparison, grid plots
    paper3/                    # Paper III: Pantheon+, MOND, scalaron
    paper4/                    # Paper IV: Galactic MOND, SPARC
    paper5/                    # Paper V: D' diagnostic candidate gates
  results/                     # Generated results, tables, and certificates
  figures/                     # High-resolution plots used in publications
  research/                    # Scientific working audits & notes
  tests/                       # Integrity and regression tests
```

---

<a id="sec-16"></a><a id="testing--reproducibility"></a><a id="verification-testing--reproducibility"></a><a id="16-verification-testing--reproducibility"></a><a id="tests--reproduzierbarkeit"></a><a id="16-tests--reproduzierbarkeit"></a>
## 16. Testing & Reproducibility

Execute the complete verification and contract suite with:

```bash
# Run repository checks
pytest -ra -v

# Run code style & hygiene check
ruff check .

# Validate Python bytecode compilation
python -m compileall -q .
```

---

<a id="sec-17"></a><a id="security-policy--coordinated-disclosure"></a><a id="17-security-policy--coordinated-disclosure"></a><a id="sicherheitsrichtlinie--koordinierte-offenlegung"></a><a id="17-sicherheitsrichtlinie--koordinierte-offenlegung"></a>
## 17. Security Policy & Coordinated Disclosure

We maintain a strict coordinated vulnerability disclosure policy with a **48-hour response SLA** and **5-day triage commitment**. Please report security issues via GitHub Private Advisories or directly to `security@open-bricks.org` and `open-science@research-line.org`. See [`SECURITY.md`](SECURITY.md) for full details.

---

<a id="sec-18"></a><a id="security--license"></a><a id="sicherheit--lizenz"></a><a id="license--statutory-liability-limitation"></a><a id="18-license--statutory-liability-limitation"></a><a id="lizenz--gesetzliche-haftungsbeschraenkung"></a><a id="18-lizenz--gesetzliche-haftungsbeschraenkung"></a>
## 18. License & Statutory Liability Limitation

### License

This repository and all included preprint manuscripts, figures, and documentation are licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

### Haftungsausschluss / Liability Disclaimer

Dieses Projekt ist eine **unentgeltliche Open-Science-Veröffentlichung**. Die Haftung des Urhebers ist gemäß **§ 521 BGB** auf **Vorsatz und grobe Fahrlässigkeit** beschränkt. Nutzung auf eigenes Risiko. Keine Wartungszusage, keine Verfügbarkeitsgarantie, keine Gewähr für Fehlerfreiheit oder Eignung für einen bestimmten Zweck.

*This project is an unpaid open-source donation. Liability is limited to intent and gross negligence (§ 521 German Civil Code). Use at your own risk. No warranty, no maintenance guarantee, no fitness-for-purpose assumed.*
