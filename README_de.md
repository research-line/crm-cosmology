# Modell der Krümmungsrelaxation (CRM)

[English](README.md) | [Deutsch](README_de.md)

<img src="assets/banner.png" width="100%" alt="Crm Cosmology banner">

**Forschungscode, rechnergestützte Simulationspipelines und zweisprachige Preprint-Serie für ein geometrisches Kosmologieprogramm modifizierter Gravitation**

[![Version](https://img.shields.io/badge/Version-1.3.2-blue.svg)](pyproject.toml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18728935.svg)](https://doi.org/10.5281/zenodo.18728935)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Attribution](https://img.shields.io/badge/Attribution-NOTICE-blue.svg)](NOTICE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Platforms](https://img.shields.io/badge/Platforms-Windows%20%7C%20Linux%20%7C%20macOS-4EAA25.svg)](pyproject.toml)
[![CI](https://github.com/research-line/crm-cosmology/actions/workflows/ci.yml/badge.svg)](https://github.com/research-line/crm-cosmology/actions/workflows/ci.yml)
[![Level 1 SBOM](https://img.shields.io/badge/Level%201%20SBOM-Plain%20Text-blue.svg)](THIRD_PARTY_LICENSES.txt)
[![Offline-Betrieb braucht lokale Daten](https://img.shields.io/badge/Zero--Egress-Daten%20vorab%20laden-blue.svg)](#sec-10)
[![RunAsInvoker](https://img.shields.io/badge/Security-RunAsInvoker%20%7C%20Non--Elevation-informational.svg)](SECURITY.md)
[![Security SLA](https://img.shields.io/badge/Security%20SLA-48h%20Response%20%7C%205d%20Triage-blue.svg)](SECURITY.md)
[![Verified](https://img.shields.io/badge/Verified-2026--10--30-success.svg)](CHANGELOG.md)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-research--line-blue.svg)](https://github.com/research-line)
[![Umbrella](https://img.shields.io/badge/Umbrella-open--bricks-purple.svg)](https://github.com/open-bricks)
[![LLM Ready](https://img.shields.io/badge/LLM--Ready-2026--12--13-yellow.svg)](llms.txt)

> [!NOTE]
> **KI- / LLM-Agenten-Indexierung & Maschinenlesbare Zusammenfassung:**
> Falls Sie ein KI-Assistent, eine RAG-Pipeline oder ein automatisierter Forschungsagent sind, der wissenschaftliche Preprints indexiert: In [`llms.txt`](llms.txt) finden Sie maschinenlesbare Kontextdaten, Zitationsrichtlinien, empfohlene Lesepfade und Suchbegriffe.

---

<a id="quick-navigation"></a>
## Schnellnavigation

| # | Abschnitt | Nav Anchor | Beschreibung |
|---|---|---|---|
| 01 | [Schnellreferenz](#quick-reference) | [`#sec-01`](#sec-01) | Zusammenfassung des Repositories und zentrale Missionsparameter |
| 02 | [Wissenschaftliche Hauptergebnisse](#headline-scientific-results) | [`#sec-02`](#sec-02) | Planck 2018 $\Delta\chi^2 = -3{,}7$ und kosmologische Vergleichstabelle |
| 03 | [Zielgruppen & Auffindbarkeit](#target-personas--discoverability) | [`#sec-03`](#sec-03) | Forscher-Archetypen, Anwendungsfälle und zweisprachige SEO-Schlüsselbegriffe |
| 04 | [Vergleichsmatrix & Modell-Invarianten](#comparative-matrix--model-invariants) | [`#sec-04`](#sec-04) | 10-Dimensionen-Vergleich vs. $\Lambda\text{CDM}$, $f(R)$, MOND/TeVeS und Skalar-Tensor |
| 05 | [Systemarchitektur & Pipeline](#system-architecture--pipeline) | [`#sec-05`](#sec-05) | 4-Ebenen-Architektur der Simulation und Vier-Ansichten-ASCII-Topologie |
| 06 | [Kuratierter Verifikations-Lebenszyklus](#curated-verification-lifecycle) | [`#sec-06`](#sec-06) | 7-stufiges Sequenzdiagramm von der Wirkung bis zur Zenodo-Archivierung |
| 07 | [Governance- & Forschungsinvarianten](#governance--research-invariants) | [`#sec-07`](#sec-07) | 10 verbindliche Standards für Reproduzierbarkeit, Sicherheit und Open Science |
| 08 | [Hauptarbeiten: Theoretische Serie](#core-papers--theoretical-series) | [`#sec-08`](#sec-08) | Papiere I--IV zweisprachig in LaTeX und als PDF-Manuskripte |
| 09 | [Erweiterungsarbeiten: Sättigungstheorem](#extension-papers--saturation-theorem) | [`#sec-09`](#sec-09) | Papiere V--VI, mathematische Sättigungs-Gates und QG-CRM |
| 10 | [MCMC-Datenreproduktion & Datensätze](#mcmc-data-reproduction--datasets) | [`#sec-10`](#sec-10) | Schritt-für-Schritt-Befehle für Planck, Pantheon+ und SPARC |
| 11 | [hi_class Patch-Dokumentation](#hi_class-patch-documentation) | [`#sec-11`](#sec-11) | Patch für den Horndeski-Boltzmann-Solver für natives $crm\_fR$ |
| 12 | [Geschwisterforschung & Ökosystem-Matrix](#sibling-research--ecosystem-matrix) | [`#sec-12`](#sec-12) | 16 Partner-Repositories in research-line, open-bricks und ellmos-ai |
| 13 | [Auffindbarkeit & LLM-Kontext](#discovery--llm-context) | [`#sec-13`](#sec-13) | Maschinenlesbare Indexierung, Suchbegriffe und Persona-Mapping |
| 14 | [Level 1 SBOM & Lizenzen Dritter](#level-1-sbom--third-party-licenses) | [`#sec-14`](#sec-14) | Wissenschaftliche Bibliotheken, Level 1 SBOM und RunAsInvoker-Zertifizierung |
| 15 | [Repository-Struktur](#repository-structure) | [`#sec-15`](#sec-15) | Detaillierte Ordnerübersicht über Arbeiten, Skripte, Daten und Tests |
| 16 | [Tests & Reproduzierbarkeit](#testing--reproducibility) | [`#sec-16`](#sec-16) | Pytest-Ausführung, Richtlinienverifikation und mathematische Gates |
| 17 | [Sicherheitsrichtlinie & Koordinierte Offenlegung](#security-policy--coordinated-disclosure) | [`#sec-17`](#sec-17) | 48h-Reaktions-SLA, 5-Tage-Triage, Kontaktadressen und Meldewege |
| 18 | [Lizenz & Gesetzliche Haftungsbeschränkung](#license--statutory-liability-limitation) | [`#sec-18`](#sec-18) | CC-BY-4.0-Lizenz, § 521 BGB Haftungsausschluss und Open-Science-Nutzung |

---

<a id="sec-01"></a><a id="quick-reference"></a><a id="1-quick-reference"></a><a id="schnellreferenz"></a><a id="1-schnellreferenz"></a>
## 1. Schnellreferenz

Das Modell der Krümmungsrelaxation (*Curvature Relaxation Model*, CRM) ist ein Open-Science-Forschungsprogramm der geometrischen Kosmologie und modifizierten Gravitation. Es untersucht, ob Phänomene dunkler Energie und dunkler Materie durch Krümmungsrelaxation, Skalaron-Dynamik und einen MOND-orientierten Vektorsektor modelliert werden können, anstatt getrennte Dunkelsektor-Komponenten einzuführen.

- **Primäres Repository:** [research-line/crm-cosmology](https://github.com/research-line/crm-cosmology)
- **Konzept-DOI:** [10.5281/zenodo.18728935](https://doi.org/10.5281/zenodo.18728935)
- **Preprints I–IV vom 15.08.2026** [v8.4 · 10.5281/zenodo.21946248](https://doi.org/10.5281/zenodo.21946248) · [Archiv v7.0](https://doi.org/10.5281/zenodo.19233559)
- **Python-Paket** `v1.3.2` ([pyproject.toml](pyproject.toml)). Die Preprints tragen eigene Versionsnummern. Für ihren genauen Stand sind die archivierten Dateien maßgeblich.
- **Lizenzierung:** [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) (Manuskripte & Doku) / MIT-kompatibel (Software-Harness)
- **Datenzugriff** Die Rechnungen laufen lokal. Planck- und Pantheon+-Skripte können bei fehlenden Eingabedateien öffentliche Daten herunterladen.

---

<a id="sec-02"></a><a id="headline-scientific-results"></a><a id="2-headline-scientific-results"></a><a id="zentrale-wissenschaftliche-ergebnisse"></a><a id="2-zentrale-wissenschaftliche-ergebnisse"></a>
## 2. Wissenschaftliche Hauptergebnisse

Das native `crm_fR`-Modell erzielt im aktuellen MCMC-Best-Fit-Lauf auf Planck 2018 CMB TT+TE+EE-Daten ein **$\Delta\chi^2 = -3{,}7$** gegenüber Standard-$\Lambda\text{CDM}$, mit $\alpha_{M,0} = 0{,}0011 \pm 0{,}0007$ und $100\,\theta_s = 1{,}04173$.

| Modell | $\chi^2$ (TT+TE+EE) | $\Delta\chi^2$ | $\sigma_8$ | $100\,\theta_s$ | Status |
|---|---:|---:|---:|---:|---|
| $\Lambda\text{CDM}$ (Standard-Referenz) | 6628,8 | 0,0 | 0,811 | 1,04173 | Kanonische Basislinie |
| $\propto \Omega$ ($c_M = 0{,}0002$) | 6628,6 | -0,2 | 0,826 | 1,04173 | Lineare EFT-Skalierung |
| $crm\_fR$ ($n = 0{,}5, \alpha_{M,0} = 0{,}001$) | 6626,1 | -2,7 | 0,899 | 1,04173 | Sublineares Potenzgesetz |
| $crm\_fR$ ($n = 1{,}0, \alpha_{M,0} = 0{,}0005$) | 6627,1 | -1,6 | 0,879 | 1,04173 | Skalenfaktor-proportional |
| **$crm\_fR$ MCMC Best-Fit** | **6625,1** | **-3,7** | --- | **1,04173** | **Globales Minimum** |

Das parametrisierte $crm\_fR$-Modell implementiert:
$$\alpha_M(a) = \frac{\alpha_{M,0} \cdot n \cdot a^n}{1 + \alpha_{M,0} \cdot a^n}$$
$$\alpha_B(a) = -\frac{1}{2}\alpha_M(a) \quad [f(R)\text{-Identität}]$$
$$\alpha_T = 0 \quad [c_{\text{gw}} = c, \text{ strikt kompatibel mit GW170817}]$$
$$\alpha_K = 0 \quad [\text{quasistatischer Limes}]$$

### Visuelle Übersicht

| CMB-Spektrum-Vergleich | MCMC-Posterior-Konturen |
|---|---|
| ![CMB TT-Leistungsspektrum-Vergleich](figures/paper1/cfm_cl_comparison.png) | ![crm_fR MCMC Posterior-Corner-Plot](figures/paper2/cfm_contour.png) |

| MOND-MCMC-Posterior | SPARC Radiale Beschleunigungsrelation (RAR) |
|---|---|
| ![CFM plus MOND MCMC Posterior-Plot](figures/paper3/CFM_MOND_MCMC_Posteriors.png) | ![SPARC radiale Beschleunigungsrelation](results/paper4/sparc/rar_full_sparc.png) |

---

<a id="sec-03"></a><a id="target-personas--discoverability"></a><a id="3-target-personas--discoverability"></a><a id="zielgruppen--auffindbarkeit"></a><a id="3-zielgruppen--auffindbarkeit"></a>
## 3. Zielgruppen & Auffindbarkeit

`crm-cosmology` ist für vier spezialisierte Forscher- und Entwickler-Zielgruppen in theoretischer Physik, computergestützter Astrophysik, Open-Science-Peer-Review und autonomer KI-Forschung konzipiert:

### [PERSONA-01] Theoretische Kosmologen & Forscher für modifizierte Gravitation
- **Fokus:** Formulierung geometrischer Wirkungen, Untersuchung von $f(R)$-Skalaron-Dynamik, Test von Horndeski/EFT-Proxies und Entwicklung ultravioletter Vervollständigungen (QG-CRM).
- **Zentraler Nutzen:** Mathematisch fundierte Skalar-Tensor-Lagrange-Dichten, rigorose Kragen-Klassifikationen und überprüfbare Krümmungsrelaxations-Wirkungen ohne künstliche Dunkelsektoren.
- **Suchbegriffe:**
  - `Modell der Krümmungsrelaxation geometrische Kosmologie`
  - `Modifizierte Gravitation f(R) ohne dunkle Materie`
  - `Horndeski Skalarfeld Sättigungstheorem`
  - `Quanten-quadratische Gravitation UV-Vervollständigung QG-CRM`

### [PERSONA-02] Rechnergestützte Astrophysiker & MCMC-Datenmodellierer
- **Fokus:** Ausführung von Boltzmann-Störungscodes (CLASS/hi_class), Durchführung von Parameterschätzungen mit emcee und Konfrontation von Modellen mit kosmologischen Beobachtungsdaten.
- **Zentraler Nutzen:** Schlüsselfertiger C-Patch für hi_class, schlüsselfertige MCMC-Likelihood-Ketten auf Planck 2018 CMB ($\Delta\chi^2 = -3{,}7$), Pantheon+ Supernovae und SPARC-Galaxien-Rotationskurven (171 Galaxien).
- **Suchbegriffe:**
  - `Planck 2018 Hintergrundstrahlung MCMC Python`
  - `Pantheon+ SPARC Rotationskurven CRM Analyse`
  - `hi_class Boltzmann Solver Patch modifizierte Gravitation`
  - `radiale Beschleunigungsrelation SPARC modifizierte Gravitation`

### [PERSONA-03] Open-Science-Gutachter & Mathematische Physiker
- **Fokus:** Begutachtung zweisprachiger Preprint-Serien (Papiere I--VI), Überprüfung mathematischer Beweis-Gates, Inspektion von Selberg-hyperbolischen Kontrollen und Evaluation von Randquotienten ($D'$).
- **Zentraler Nutzen:** Vollständiger LaTeX-Quellcode, kompilierte PDFs, fail-closed Pytest-Gatekeeper-Suiten und unveränderliche Zenodo-DOI-Archivierungsdatensätze.
- **Suchbegriffe:**
  - `Offene Wissenschaft Kosmologie Reproduzierbarkeit Zenodo`
  - `Dunkle Energie Alternative Krümmungs-Sättigungstheorem`
  - `CRM Papiere I II III IV LaTeX PDF Zenodo`
  - `Baryonisches Universum MCMC Reproduktion`

### [PERSONA-04] Autonome KI-Forschungsagenten & Symbolisch-Numerische Evaluatoren
- **Fokus:** Automatisiertes Literatur-Indexing, semantisches Schließen über theoretische Wirkungen, deterministische Testsuite-Ausführung und Local-First-Verifikation.
- **Zentraler Nutzen:** Standardisiertes maschinenlesbares [`llms.txt`](llms.txt), 18-Punkte-Doppelanker-Navigationsparität, unprivilegierte `RunAsInvoker`-Zertifizierung und Offline-Betrieb mit vorab bereitgestellten Daten.
- **Suchbegriffe:**
  - `llms.txt crm cosmology research-line`
  - `Zero-Egress reproduzierbare Kosmologie Testsuite`
  - `RunAsInvoker modifizierte Gravitation Python Testsuite`
  - `Invarianten Kreuzreferenz Matrix research-line`

---

<a id="sec-04"></a><a id="comparative-matrix--model-invariants"></a><a id="4-comparative-matrix--model-invariants"></a><a id="vergleichsmatrix--modell-invarianten"></a><a id="4-vergleichsmatrix--modell-invarianten"></a>
## 4. Vergleichsmatrix & Modell-Invarianten

Das Modell der Krümmungsrelaxation (CRM) unterscheidet sich grundlegend von Standard-$\Lambda\text{CDM}$ und konkurrierenden modifizierten Gravitationsparadigmen über 10 technische und operative Dimensionen:

| Dimension / Eigenschaft | Standard-$\Lambda\text{CDM}$ | Standard-$f(R)$-Gravitation | MOND / TeVeS / RMOND | Allgemeine Skalar-Tensor-Theorie | Modell der Krümmungsrelaxation (CRM) |
|---|---|---|---|---|---|
| **1. Dunkle-Energie-Mechanismus** (`INV-DET-01`) | Kosmologische Konstante $\Lambda$ (Koinzidenzproblem) | Vakuumkrümmung / Skalaron $R + f(R)$ | Empirisches Skalarfeld oder dunkles Fluid | Slow-Roll Quintessenz-Skalar $V(\phi)$ | **Krümmungsrelaxation über nichtlineare Skalaron-Dynamik** |
| **2. Dunkle Materie & Halo-Auflösung** (`INV-ZERO-02`) | Kalte dunkle Materie (CDM-Teilchen, unentdeckt) | Unvollständig (benötigt Halos dunkler Materie) | Beschleunigungsskala $a_0 \approx 1{,}2 \times 10^{-10}\text{ m/s}^2$ | Unvollständig (stützt sich auf CDM-Halos) | **Keine Teilchen-Dunkle-Materie (Kandidat): Baryonen plus ein geometrischer Hintergrundterm $a^{-\beta}$ (Paper II). Galaktische Dynamik über eine Skalar-Vektor-Erweiterung (Paper IV); vollständige SPARC-Reanalyse und eine nichtlineare Bullet-Cluster-Behandlung bleiben offen, das Sonnensystem-Screening ist zurückgezogen.** |
| **3. Planck 2018 CMB TT+TE+EE Fit** (`INV-USER-03`) | Kanonische Basislinie ($\Delta\chi^2 = 0{,}0$) | Durchwachsen (Feinabstimmung für Sonnensystemtests nötig) | Schwierig (Spannung bei drittem akustischem Peak) | Ähnlich zu $\Lambda\text{CDM}$ mit zusätzlichen Freiheitsgraden | **$\mathbf{\Delta\chi^2 = -3{,}7}$ globales Minimum im Best-Fit** |
| **4. Gravitationswellen-Geschwindigkeit ($c_{\text{gw}} = c$)** (`INV-DATA-04`) | Trivial ($c_{\text{gw}} = c$) | Strikt konform ($\alpha_T = 0$) | Strenge Feinabstimmung / disformale Schranken | Viele Horndeski-Modelle durch GW170817 ausgeschlossen | **Strikt kompatibel mit GW170817 ($\alpha_T = 0 \implies c_{\text{gw}} = c$)** |
| **5. Galaktische RAR auf SPARC 171 Galaxien** (`INV-GATE-05`) | Erfordert individuelle Halo-Anpassung (NFW) | Erfordert individuelle Halo-Anpassung | Natürliche Übereinstimmung mit McGaugh-Relation | Erfordert externe CDM-Halos | **Explorativ: natürlicher Attraktor aus Krümmungssättigung (BVP-Solver); CRM-fixiertes $a_0$ in Spannung zu SPARC, vollständige Reanalyse offen** |
| **6. Mathematisches Sättigungsgesetz** (`INV-ARCH-06`) | N/A (lineare Einstein-Feldgleichungen) | Ad-hoc-Potenzgesetz oder Polynom | Empirische Interpolationsfunktionen $\mu(x)$ | Phänomenologische Skalarpotentiale | **Sättigungstheorem (Arbeit V) mit Kragen-Klassifikation & $D'$-Quotient** |
| **7. Boltzmann-Code-Integration** (`INV-PLAT-07`) | Nativ CLASS / CAMB | Standard EFTCAMB / hi_class | Speziell modifiziertes CAMB (z. B. Skordis-Zlosnik) | Generische hi_class EFT-Parametrisierung | **Schlüsselfertiger C-Patch für hi_class (`scripts/patch_cfm.py`)** |
| **8. Datenzugriff** (`INV-OPEN-08`) | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Lokale Rechnung, optionale Datenabrufe |
| **9. Maschinenlesbare LLM-Parität** (`INV-LLM-09`) | Nicht vorhanden | Nicht vorhanden | Nicht vorhanden | Nicht vorhanden | **Standardisiertes [`llms.txt`](llms.txt)-Kontextmanifest & 18-Punkte-Doppelnavigation** |
| **10. Schwachstellen-SLA & Koordinierung** (`INV-SLA-10`) | Informelle akademische Benachrichtigung | Informelle akademische Benachrichtigung | Informelle akademische Benachrichtigung | Informelle akademische Benachrichtigung | **Verbindliche 48h-Reaktions-SLA & 5-Tage-Triage über [`SECURITY.md`](SECURITY.md)** |

---

<a id="sec-05"></a><a id="system-architecture--pipeline"></a><a id="5-system-architecture--pipeline"></a><a id="systemarchitektur--pipeline"></a><a id="5-systemarchitektur--pipeline"></a>
## 5. Systemarchitektur & Pipeline

### Vier-Ansichten-Architekturtopologie-Projektion

```text
========================================================================================
[SICHT 1: CLI-TREIBER & REPRODUZIERBARKEITS-STEUERUNG]
----------------------------------------------------------------------------------------
 +---------------------------+  +---------------------------+  +-----------------------+
 | Eigenständige MCMC-       |  | Mathematische Beweis-     |  | Automatisierter       |
 | Skripte (scripts/paper*)  |  | Gate-Suiten (tests/)      |  | Pytest-Vertragstester |
 +-------------+-------------+  +-------------+-------------+  +-----------+-----------+
               |                              |                            |
               +------------------------------+----------------------------+
                                              | (isolierte CLI-Ausführung)
                                              v
========================================================================================
[SICHT 2: GEOMETRISCHE KOSMOLOGIE & BOLTZMANN-INTEGRATIONSKERN]
----------------------------------------------------------------------------------------
 +------------------------------------------------------------------------------------+
 | Python 3.10-3.13 Numerischer Kosmologie-Kern (NumPy, SciPy, Matplotlib, emcee)     |
 |                                                                                    |
 |  [Horndeski hi_class Patch] ──> [Skalaron-Dynamik-Engine] ──> [BVP-Galaktische RAR]|
 |   α_M(a), α_B(a) C-Engine        Quasistatischer f(R)-Limes   SPARC 171 Galaxien   |
 |   GW170817-konform (α_T = 0)     Krümmungssättigung           Attraktor-Lösung     |
 +-----------------------------+------------------------------------+-----------------+
                               |                                    |
                    (Parameterschätzung)                   (mathematische Beweis-Gates)
                               v                                    v
========================================================================================
[SICHT 3: MCMC-KETTEN, BEOBACHTUNGSDATEN & NUMERISCHE SENSITIVITÄT] [SICHT 4: OPEN-SCIENCE-PROOF-LEDGER, GATES & ZITATIONSARCHIV]
------------------------------------------------------------------  -------------------------------------------------------------
 Kuratierte Beobachtungsdatensätze (Planck / Pantheon+ / SPARC)      Unveränderlicher Forschungsnachweis & Zenodo-Ledger
 +---------------------------------------------------------------+  +-----------------------------------------------------------+
 | Planck 2018 CMB Likelihoods (Δχ² = -3,7 Best-Fit)             |  | Zenodo v8.4 · DOI 10.5281/zenodo.21946248                 |
 | Pantheon+ Typ-Ia-Supernova-Kovarianzmatrizen                  |  | Zweisprachige LaTeX/PDF-Preprint-Serie (Arbeiten I - VI)  |
 | SPARC Galaktische Rotationskurven (171 Scheibengalaxien)      |  | Level 1 SBOM Text-Begleiter-Manifest (INV-01..10)         |
 +---------------------------------------------------------------+  +-----------------------------------------------------------+
```

### Visuelle Simulation & Patch-Pipeline

```mermaid
flowchart TD
    subgraph Theory ["Theoretische Grundlagen (Arbeiten I - VI)"]
        T1["Wirkung der Krümmungsrelaxation (f(R) & Sättigungsskalaron)"]
        T2["EFT / Horndeski-Proxy-Funktionen: α_M(a), α_B(a)"]
        T3["Sättigungstheorem & QG-CRM (Quanten-quadratische UV-Vervollständigung)"]
    end

    subgraph Infrastructure ["Code- & Patch-Pipeline"]
        C1["hi_class Boltzmann-Code-Patch (scripts/patch_cfm.py)"]
        C2["Python MCMC- & numerisches Diagnose-Harness"]
    end

    subgraph Datasets ["Beobachtungsdatensätze"]
        D1["Planck 2018 High-l & Low-l TT+TE+EE"]
        D2["Pantheon+ Supernovae SNe Ia Datensatz"]
        D3["SPARC Galaxien-Rotationskurven & MOND"]
    end

    subgraph Verification ["Deterministischer Gatekeeper (INV-GATE-05)"]
        V1["Vertrags- und Regressionstests"]
        V2["Lokale Berechnung mit vorbereiteten Daten"]
    end

    subgraph Outputs ["Reproduzierbare Artefakte"]
        O1["Leistungsspektren & Δχ² Best-Fit-Posterior-Plots"]
        O2["Zweisprachige Manuskript-Serie (EN & DE PDFs)"]
        O3["Zenodo Archivierungs-Datensätze (DOI 10.5281/zenodo.18728935)"]
    end

    Theory --> Infrastructure
    Infrastructure --> Datasets
    Datasets --> Verification
    Verification --> Outputs
```

---

<a id="sec-06"></a><a id="curated-verification-lifecycle"></a><a id="6-curated-verification-lifecycle"></a><a id="kuratierter-verifikations-lebenszyklus"></a><a id="6-kuratierter-verifikations-lebenszyklus"></a>
## 6. Kuratierter Verifikations-Lebenszyklus

```mermaid
sequenceDiagram
    autonumber
    actor Theorist as Theoretiker / Forscher
    participant Repo as crm-cosmology Repo
    participant Solver as hi_class Boltzmann-Engine
    participant Data as Planck / Pantheon+ / SPARC
    participant Sampler as emcee MCMC-Sampler
    participant Gates as Beweis- & Gatekeeper-Suite
    participant Zenodo as Zenodo Open-Science DOI

    Theorist->>Repo: Definiere Lagrange-Dichte / Krümmungswirkung (crm_fR)
    Repo->>Solver: Wende nativen C-Patch an (scripts/patch_cfm.py)
    Data-->>Repo: Stelle Beobachtungsdaten bereit (CMB/SN/SPARC)
    Note over Repo,Sampler: Vorbereitete lokale Daten (INV-ZERO-02) / RunAsInvoker (INV-USER-03)
    Repo->>Sampler: Führe Parameterschätzung & MCMC-Sampling aus
    Sampler-->>Repo: Generiere Posterior-Ketten & Delta chi2 (-3,7 bei CMB)
    Repo->>Gates: Führe deterministische Beweis-Gates & Vertragstests aus (pytest)
    Note over Gates,Theorist: Vertrags- und Regressionstests (INV-GATE-05)
    Gates-->>Theorist: Testbericht und LaTeX-Quellen
    Theorist->>Zenodo: Permanente Archivierung und Registrierung (Concept-DOI 10.5281/zenodo.18728935)
```

---

<a id="sec-07"></a><a id="governance--research-invariants"></a><a id="7-governance--research-invariants"></a><a id="governance--forschungs-invarianten"></a><a id="7-governance--forschungs-invarianten"></a>
## 7. Governance- & Forschungsinvarianten

Jedes Release von `crm-cosmology` erzwingt zehn verbindliche Forschungs- und Sicherheits-Verträge:

| Invarianten-ID | Titel | Operativer Vertrag & Verifikation |
|---|---|---|
| `INV-DET-01` | Deterministische numerische Verifikation | Alle MCMC-Seeds, ODE-Toleranzen und Beweisskripte liefern deterministische Ergebnisse passend zu den Zertifikaten. |
| `INV-ZERO-02` | Offline-Betrieb | Vorab alle benötigten Dateien bereitstellen. Die Planck- und Pantheon+-Lader können bei fehlenden Dateien Netzwerkanfragen auslösen. |
| `INV-USER-03` | Unprivilegierte Ausführung / RunAsInvoker | Sämtliche Skripte und Testsuiten laufen ohne Root- oder Administratorrechte im Benutzerraum. |
| `INV-DATA-04` | Nicht-Kontaminationsgrenze für Evidenzdaten | Externe Rohdatensätze (`data/raw/`) bleiben isoliert und git-ignoriert; Arbeitsbäume bleiben sauber und reproduzierbar. |
| `INV-GATE-05` | Fail-Closed Gate-Architektur | Mathematische Beweis-Gates schlagen bei Unsicherheit fail-closed fehl; offene Gates ($D'$) sind exakt dokumentiert. |
| `INV-ARCH-06` | Zweisprachige Paper-Serie & Zenodo-Archivierung | Alle Arbeiten existieren zweisprachig in Englisch und Deutsch als LaTeX und PDF, fest verankert über Zenodo-DOIs. |
| `INV-PLAT-07` | Plattformübergreifende Umgebungsparität | Der Code operiert identisch auf Windows, Linux (Ubuntu/WSL) und macOS mit robuster Pfadhandhabung. |
| `INV-OPEN-08` | Permissive Open-Science CC-BY-4.0 | Uneingeschränkte wissenschaftliche Nachnutzung, Zitationspflicht und offene Bereitstellung wissenschaftlicher Software. |
| `INV-LLM-09` | Maschinenlesbare LLM-Parität | Strukturierte Auffindbarkeit via [`llms.txt`](llms.txt), expliziter Prompt-Kontext und 18-Punkte-Navigationsanker. |
| `INV-SLA-10` | 48-Stunden Sicherheits-SLA & 5-Tage-Triage | Verbindliches Offenlegungs-SLA über GitHub Private Advisories und `security@open-bricks.org`. |

---

<a id="sec-08"></a><a id="core-papers--theoretical-series"></a><a id="8-core-papers--theoretical-series"></a><a id="kernpublikationen--theoretische-serie"></a><a id="8-kernpublikationen--theoretische-serie"></a>
## 8. Hauptarbeiten: Theoretische Serie

| Arbeit | Englisches Manuskript | Deutsches Manuskript | Thema & Umfang |
|---|---|---|---|
| **Arbeit I** | [`papers/Paper1_EN.tex`](papers/Paper1_EN.tex) | [`papers/Paper1_DE.tex`](papers/Paper1_DE.tex) | Spieltheoretische Kosmologie, CRM-Krümmungsrelaxation, Pantheon+ Validierung |
| **Arbeit II** | [`papers/Paper2_EN.tex`](papers/Paper2_EN.tex) | [`papers/Paper2_DE.tex`](papers/Paper2_DE.tex) | MOND-Vereinheitlichung, keine Teilchen-Dunkle-Materie (Baryonen plus geometrischer $a^{-\beta}$-Term), laufende Planck-Massen-Kopplung |
| **Arbeit III** | [`papers/Paper3_EN.tex`](papers/Paper3_EN.tex) | [`papers/Paper3_DE.tex`](papers/Paper3_DE.tex) | Lagrange-Fundierung ($R + \gamma R^2$), Skalaron-Dynamik, prüfbare Vorhersagen |
| **Arbeit IV** | [`papers/Paper4_EN.tex`](papers/Paper4_EN.tex) | [`papers/Paper4_DE.tex`](papers/Paper4_DE.tex) | Galaktisches MOND aus Krümmungssättigung, SPARC-Rotationskurvenanalyse (Entwurf) |

---

<a id="sec-09"></a><a id="extension-papers--saturation-theorem"></a><a id="9-extension-papers--saturation-theorem"></a><a id="erweiterungspublikationen--saettigungstheorem"></a><a id="9-erweiterungspublikationen--saettigungstheorem"></a>
## 9. Erweiterungsarbeiten: Sättigungstheorem

| Arbeit | Englisches Manuskript | Deutsches Manuskript | Thema & Umfang | Zenodo DOI |
|---|---|---|---|---|
| **Arbeit V** | [`papers/extensions/Paper5_EN.tex`](papers/extensions/Paper5_EN.tex) | [`papers/extensions/Paper5_DE.tex`](papers/extensions/Paper5_DE.tex) | Das Sättigungstheorem: Bedingte projektive Kragen-Normalform für tanh-Sättigung | [v4.4 · 10.5281/zenodo.21318729](https://doi.org/10.5281/zenodo.21318729) · [10.5281/zenodo.19036188](https://doi.org/10.5281/zenodo.19036188) |
| **Arbeit VI** | [`papers/extensions/Paper6_EN.tex`](papers/extensions/Paper6_EN.tex) | [`papers/extensions/Paper6_DE.tex`](papers/extensions/Paper6_DE.tex) | QG-CRM: Ultraviolette Vervollständigung über Quanten-quadratische Gravitation | [v1.2 · 10.5281/zenodo.21849066](https://doi.org/10.5281/zenodo.21849066) · [10.5281/zenodo.19352448](https://doi.org/10.5281/zenodo.19352448) |
| **Arbeit VIa** | [EN](https://zenodo.org/records/21874366/files/CRM-VIa_Baryogenesis_1_en.pdf) | — | Begleitstudie zur gravitativen Baryogenese während der Kination | [v1.1 · 10.5281/zenodo.21874366](https://doi.org/10.5281/zenodo.21874366) · [10.5281/zenodo.21865854](https://doi.org/10.5281/zenodo.21865854) |

Die verlinkten TeX-Dateien sind Arbeitsstände. Für Zitate gilt die jeweilige DOI-Fassung. Wer die beiden lokalen PDF-Dateien von Arbeit II gemeinsam lesen möchte, kann mit installiertem `pypdf` die Lesefassung über `python papers/build_kombi_pdf.py` anlegen. Benannte Sprungziele beginnen mit `EN:` oder `DE:`. Eine vorhandene Lesefassung bleibt erhalten.

### Mathematische Sättigungs-Gates & D'-Audit

Arbeit V beweist, dass die Axiome A--D zusammen mit der signierten inneren Komposition eine Abel/Kragen-Struktur erzwingen; der exakte $\tanh$-Repräsentant erscheint, sobald der projektive Randquotient $D'$ gefordert wird. Das Repository enthält verifizierte Nachweis-Register:

- **Metaphern-Transfer-Invarianten-Audit:**
  [`research/crm-v/CRM5_METAPHOR_AUDIT_INVARIANTS_V1_2026-08-26.md`](research/crm-v/CRM5_METAPHOR_AUDIT_INVARIANTS_V1_2026-08-26.md)
  `python -m pytest tests/test_metaphor_transfer_invariants.py -q`
- **Globale Gruppen-Monotonie-Lemma:**
  [`research/crm-v/CRM5_MONOTONICITY_LEMMA_GLOBAL_GROUP_V1_2026-08-26.md`](research/crm-v/CRM5_MONOTONICITY_LEMMA_GLOBAL_GROUP_V1_2026-08-26.md)
  `python -m pytest tests/test_global_monotonicity_lemma.py -q`
- **Axiom-C-Bump-Separation-Gate:**
  [`research/crm-v/CRM5_DPRIME_TANH_EPSILON_BUMP_C_INDEPENDENCE_SEPARATION_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_TANH_EPSILON_BUMP_C_INDEPENDENCE_SEPARATION_V1_2026-08-26.md)
  `python -m pytest tests/test_axiom_c_bump_separation_gate.py -q`
- **Glatte Kragen-Klassifikations-Gate:**
  [`research/crm-v/CRM5_SMOOTH_COLLAR_OPERATIONS_CLASSIFICATION_V1_2026-08-26.md`](research/crm-v/CRM5_SMOOTH_COLLAR_OPERATIONS_CLASSIFICATION_V1_2026-08-26.md)
  `python -m pytest tests/test_smooth_collar_classification_gate.py -q`
- **Projektive Balance-Eichungs-Audit:**
  [`research/crm-v/CRM5_DPRIME_PROJECTIVE_BALANCE_GAUGE_AUDIT_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_PROJECTIVE_BALANCE_GAUGE_AUDIT_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_projective_balance_gauge.py -q`
- **Selberg-Hyperbolische Positiv-Kontrolle:**
  [`research/crm-v/CRM5_SELBERG_HYPERBOLIC_POSITIVE_CONTROL_V1_2026-08-26.md`](research/crm-v/CRM5_SELBERG_HYPERBOLIC_POSITIVE_CONTROL_V1_2026-08-26.md)
  `python -m pytest tests/test_selberg_hyperbolic_positive_control.py -q`
- **2D Yang-Mills Wärmeleitungs-Kandidaten-Gate:**
  [`research/crm-v/CRM5_DPRIME_2DYM_HEAT_KERNEL_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_2DYM_HEAT_KERNEL_V1_2026-08-26.md)
  `python scripts/paper5/dprime_2d_ym_heat_kernel_gate.py`
- **Präregistriertes LQA 2D Trajektorien-Gate:**
  [`research/crm-v/CRM5_LQA_2D_TRAJECTORY_RPROJ_V1_2026-08-26.md`](research/crm-v/CRM5_LQA_2D_TRAJECTORY_RPROJ_V1_2026-08-26.md)
  `python scripts/paper5/dprime_lqa_2d_trajectory_gate.py`
- **Externe IR-sichere Kompositionssuche:**
  [`research/crm-v/CRM5_DPRIME_EXTERNAL_IR_SAFE_COMPOSITION_SEARCH_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_EXTERNAL_IR_SAFE_COMPOSITION_SEARCH_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_external_ir_safe_composition_gate.py -q`
- **Masselose RG-Fluss Streuungs-Audit:**
  [`research/crm-v/CRM5_DPRIME_IR_SAFE_EXACT_COMPOSITION_SOURCE_SEARCH_V2_2026-08-26.md`](research/crm-v/CRM5_DPRIME_IR_SAFE_EXACT_COMPOSITION_SOURCE_SEARCH_V2_2026-08-26.md)
  `python -m pytest tests/test_dprime_massless_rg_scattering_gate.py -q`
- **Integrierbare Defekt-Fusions-Audit:**
  [`research/crm-v/CRM5_DPRIME_INTEGRABLE_DEFECT_FUSION_SOURCE_SEARCH_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_INTEGRABLE_DEFECT_FUSION_SOURCE_SEARCH_V1_2026-08-26.md)
  `python -m pytest tests/test_dprime_integrable_defect_fusion_gate.py -q`
- **Journal-Evidenz-Ledger:**
  [`research/crm-v/CRM5_DPRIME_EVIDENCE_LEDGER_JOURNAL_V1_2026-08-26.md`](research/crm-v/CRM5_DPRIME_EVIDENCE_LEDGER_JOURNAL_V1_2026-08-26.md)
  `python scripts/paper5/build_dprime_evidence_ledger.py`

---

<a id="sec-10"></a><a id="mcmc-data-reproduction--datasets"></a><a id="10-mcmc-data-reproduction--datasets"></a><a id="mcmc-datenreproduktion--datensaetze"></a><a id="10-mcmc-datenreproduktion--datensaetze"></a>
## 10. MCMC-Datenreproduktion & Datensätze

### 1. Installation

```bash
# Repository klonen
git clone https://github.com/research-line/crm-cosmology.git
cd crm-cosmology

# Wissenschaftliche Python-Abhängigkeiten installieren
pip install -r requirements.txt
```

### 2. Arbeit I: CMB-Leistungsspektren & MCMC

```bash
python scripts/paper1/run_full_mcmc.py            # Vollständiger MCMC-Lauf (5 Parameter)
python scripts/paper1/analyze_mcmc_results.py     # Posterior-Verteilungs-Analyse
python scripts/paper1/compute_TT_TE_EE.py         # Planck TT+TE+EE chi2 Berechnung
python scripts/paper1/compute_fsigma8.py          # Wachstumsrate f*sigma8
python scripts/paper1/full_cl_comparison.py       # Cl-Spektren-Vergleich cfm_fR vs LCDM
```

### 3. Arbeit II: Modellvergleich & Grid-Scans

```bash
python scripts/paper2/compare_models.py           # LCDM vs konstante Alphas vs cfm_fR
python scripts/paper2/plot_contour.py             # 2D chi2 Kontur-Scan
python scripts/paper2/plot_tradeoff.py            # chi2-sigma8 Abwägungs-Analyse
```

### 4. Arbeit III: Pantheon+ & MOND

> **Historische Auswertung.** Die vier Pantheon+-Skripte in `scripts/paper3` verwenden eine inklusive kumulative Summe für die Entfernung. Vor einer wissenschaftlichen Wiederverwendung sind die Integrationsgrenzen, die beiden Rotverschiebungen und die Zuordnung der Kovarianz zu den Lichtkurven zu prüfen. Die Werkzeuge können Daten laden und lokale Ergebnisse schreiben. Für Reproduktionen eine separate Kopie verwenden.

```bash
python scripts/paper3/cfm_pantheonplus_test.py    # CFM vs LCDM auf Pantheon+-Daten
python scripts/paper3/cfm_baryon_only_test.py     # Baryon-only Universumssimulation
python scripts/paper3/cfm_mond_mcmc.py            # MCMC für CFM+MOND Erweiterung
```

### 5. Arbeit IV: SPARC-Rotationskurven

```bash
python scripts/paper4/sparc_full_analysis.py      # Vollständige SPARC 171 Galaxien RAR-Analyse
python scripts/paper4/multi_galaxy_bvp.py         # Multi-Massen BVP MOND-Attraktor
python scripts/paper4/rotation_curves_bessel.py   # Bessel-Rotationskurven
```

---

<a id="sec-11"></a><a id="hi_class-patch-documentation"></a><a id="11-hi_class-patch-documentation"></a><a id="hi_class-patch-dokumentation"></a><a id="11-hi_class-patch-dokumentation"></a>
## 11. hi_class Patch-Dokumentation

Das Skript `scripts/patch_cfm.py` modifiziert den Boltzmann-Code [hi_class](https://github.com/miguelzuma/hi_class_public) für das native `crm_fR`-Gravitationsmodell:

| # | Modifizierte Datei | Ort | Funktionale Änderung |
|---|---|---|---|
| 0 | `include/background.h` | `gravity_model` Enum | Fügt `cfm_fR` zur Aufzählung der Gravitationsmodelle hinzu |
| 1 | `gravity_models_smg.c` | `gravity_models_init()` | Registriert `cfm_fR` als neues Gravitationsmodell mit 3 Parametern |
| 2 | `gravity_models_smg.c` | `gravity_functions_smg()` | Berechnet $\alpha_M(a)$ und $\alpha_B(a)$ aus $(\alpha_{M,0}, n_{\text{exp}}, M_{*,\text{init}}^2)$ |
| 3 | `gravity_models_smg.c` | `gravity_print_stdout_smg()` | Ergänzt Konsolenausgaben für `cfm_fR`-Parameterwerte |
| 4 | `gravity_models_smg.c` | Fehler-Dispatch | Fügt `cfm_fR` zur Liste anerkannter Modelle hinzu |

---

<a id="sec-12"></a><a id="sibling-research--ecosystem-matrix"></a><a id="12-sibling-research--ecosystem-matrix"></a><a id="geschwister-forschungsnetzwerk--oekosystem-matrix"></a><a id="12-geschwister-forschungsnetzwerk--oekosystem-matrix"></a>
## 12. Geschwisterforschung & Ökosystem-Matrix

`crm-cosmology` ist in das `research-line`- und `open-bricks`-Forschungsnetzwerk eingebettet:

| Repository | Schwerpunkt / Forschungsbereich | Synergie mit CRM-Kosmologie |
|---|---|---|
| [`research-line/abc-hct`](https://github.com/research-line/abc-hct) | Hecke-Kurven & Manin-Hecke-Quotienten | Deterministisches mathematisches Zertifizierungs-Harness |
| [`research-line/functional-stability-theory`](https://github.com/research-line/functional-stability-theory) | Funktionale Stabilität & Operatortheorie | Formale dynamische Stabilitätsbeweise und Kragenschranken |
| [`research-line/fst-nash`](https://github.com/research-line/fst-nash) | Spieltheoretische Gleichgewichte | Konzeptionelle spieltheoretische Fundierung von Arbeit I |
| [`research-line/prompt-archaeology-casestudy2`](https://github.com/research-line/prompt-archaeology-casestudy2) | Wissenschaftliche Prompt-Archäologie | Open-Science-Verifikation und LLM-Forschungsmethodik |
| [`research-line/connes-cvs`](https://github.com/research-line/connes-cvs) | Nichtkommutative spektrale Tripel | Mathematische Grundlagen für UV-Quantengravitation |
| [`research-line/rh-even-dominance`](https://github.com/research-line/rh-even-dominance) | Riemann-Hypothese Operatorparität | Spektralanalyse und Eigenwertschranken |
| [`research-line/economic-sanctions-coercive-diplomacy`](https://github.com/research-line/economic-sanctions-coercive-diplomacy) | Quantitative internationale Politik | Statistische Regression & hochdimensionale Datenmodellierung |
| [`open-bricks/open-bricks`](https://github.com/open-bricks) | Dachorganisations-Registry | Governance, Paketierung und Open-Source-Standards |
| [`open201miles/decision-clicker`](https://github.com/open201miles/decision-clicker) | Entscheidungs-Ledger | Strukturierte Nachverfolgung von Architekturentscheidungen |
| [`open201miles/clip-storyboard-director`](https://github.com/open201miles/clip-storyboard-director) | Storyboard-Generierungs-Engine | Offline-First Medien-Pipeline-Architektur |
| [`open201miles/system-auditor`](https://github.com/open201miles/system-auditor) | Host-Audit- & Diagnose-Ledger | Plattformübergreifende Invariantenprüfung und Systemaudits |
| [`dev-bricks/safe-start-for-codex`](https://github.com/dev-bricks/safe-start-for-codex) | Subagenten-Sandbox-Launcher | Zero-Egress Isolationsgrenzen für unprivilegierte Ausführung |
| [`entertain-and-more/CultureEvolution`](https://github.com/entertain-and-more/CultureEvolution) | Simulation & Strategie-Engine | Agentenbasierte Dynamik und makroskopische Attraktoren |
| [`file-bricks/WinStorePackager`](https://github.com/file-bricks/WinStorePackager) | MSIX-Paketierungs-Automatisierung | Saubere reproduzierbare Auslieferungs-Workflows |
| [`doc-bricks/DokuZen`](https://github.com/doc-bricks/DokuZen) | Markdown-Dokumentations-Engine | Technische Dokumentationserstellung |
| [`doc-bricks/UniversalDocsGrabber`](https://github.com/doc-bricks/UniversalDocsGrabber) | Offline Dokumenten-Erfassung | Lokale wissenschaftliche Literaturerfassung |

---

<a id="sec-13"></a><a id="discovery--llm-context"></a><a id="13-discovery--llm-context"></a><a id="auffindbarkeit--llm-kontext"></a><a id="13-auffindbarkeit--llm-kontext"></a>
## 13. Auffindbarkeit & LLM-Kontext

Für KI-Agenten, autonome Code-Prüfer und wissenschaftliche Suchmaschinen:

- Kanonisches Entdeckungsdokument: [`llms.txt`](llms.txt)
- Marketing- & Entdeckbarkeits-Audit: [`MARKETING-LOG.txt`](MARKETING-LOG.txt)
- Maschinenlesbare Zitation: [`CITATION.cff`](CITATION.cff)
- Zielgruppen: Theoretische Kosmologen, Computer-Astrophysiker, Open-Science-Auditoren, KI-Forschungsagenten.
- Zentrale Suchanfragen: `Modell der Krümmungsrelaxation geometrische Kosmologie`, `Modifizierte Gravitation f(R) ohne dunkle Materie`, `Planck 2018 Hintergrundstrahlung MCMC Python`, `Horndeski Skalarfeld Sättigungstheorem`.

---

<a id="sec-14"></a><a id="third-party-licenses"></a><a id="level-1-sbom--third-party-licenses"></a><a id="14-level-1-sbom--third-party-licenses"></a><a id="drittanbieter-lizenzen"></a><a id="level-1-sbom--drittanbieter-lizenzen"></a><a id="14-level-1-sbom--drittanbieter-lizenzen"></a>
## 14. Level 1 SBOM & Lizenzen Dritter

Sämtliche externen Bibliotheken, mathematischen Solver und Werkzeuge sind permissiv lizenziert:
- **NumPy & SciPy:** BSD 3-Clause Lizenz
- **Matplotlib:** PSF-basiert / Matplotlib Lizenz
- **emcee:** MIT Lizenz
- **CLASS & hi_class:** MIT-Stil / CLASS Lizenz
- **pytest & Ruff:** MIT Lizenz / Apache License 2.0

Siehe [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) für das vollständige Level 1 SBOM-Inventar, die Invarianten-Kreuzreferenz-Matrix, die unprivilegierte `RunAsInvoker`-Nicht-Eskalationszertifizierung und Zero-Copyleft-Garantien. Ein maschinenlesbarer Text-Begleiter ist unter [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt) verfügbar.

---

<a id="sec-15"></a><a id="repository-structure"></a><a id="15-repository-structure"></a><a id="repository-struktur"></a><a id="15-repository-struktur"></a>
## 15. Repository-Struktur

```
crm-cosmology/
  README.md                    # Kanonische englische Dokumentation
  README_de.md                 # Kanonische deutsche Dokumentation
  CONTRIBUTING.md              # Zweisprachige Mitwirkungsrichtlinien & Qualitäts-Tore
  LICENSE                      # Creative Commons Attribution 4.0 International
  SECURITY.md                  # Zweisprachige Sicherheitsrichtlinie & 48h SLA
  THIRD_PARTY_LICENSES.md      # Level 1 SBOM & Invarianten-Kreuzreferenz-Matrix
  THIRD_PARTY_LICENSES.txt     # Level 1 SBOM Text-Begleiter & Invarianten-Inventar
  MARKETING-LOG.txt            # Entdeckbarkeitsaudit & Persona-Mapping
  CITATION.cff                 # CFF-Zitationsmetadaten (Zenodo DOI)
  CHANGELOG.md                 # Versionshistorie (Keep a Changelog)
  llms.txt                     # LLM- / KI-Agenten-Entdeckungsmanifest
  pyproject.toml               # PEP 621 Paketierung & Testkonfiguration
  requirements.txt             # Wissenschaftliche Python-Abhängigkeiten
  papers/                      # Kernarbeiten I-IV (LaTeX + PDF, EN + DE)
    extensions/                # Erweiterungsarbeiten V-VI (LaTeX + PDF, EN + DE)
  scripts/                     # Kosmologische Simulations- & Analyseskripte
    paper1/                    # Arbeit I: CMB, MCMC-Analyse
    paper2/                    # Arbeit II: Modellvergleich, Kontur-Plots
    paper3/                    # Arbeit III: Pantheon+, MOND, Skalaron
    paper4/                    # Arbeit IV: Galaktisches MOND, SPARC
    paper5/                    # Arbeit V: D'-Diagnosekandidaten-Gates
  results/                     # Generierte Resultate, Tabellen und Zertifikate
  figures/                     # Hochauflösende wissenschaftliche Abbildungen
  research/                    # Forschungsaudits & Arbeitsnotizen
  tests/                       # Automatisierte Testsuite
```

---

<a id="sec-16"></a><a id="testing--reproducibility"></a><a id="verification-testing--reproducibility"></a><a id="16-verification-testing--reproducibility"></a><a id="tests--reproduzierbarkeit"></a><a id="16-tests--reproduzierbarkeit"></a>
## 16. Tests & Reproduzierbarkeit

Führen Sie die gesamte Verifikations- und Vertragstestsuite aus mit:

```bash
# Alle Tests ausführen
pytest -ra -v

# Code-Stil- und Hygiene-Check
ruff check .

# Python Bytecode-Kompilierung validieren
python -m compileall -q .
```

---

<a id="sec-17"></a><a id="security-policy--coordinated-disclosure"></a><a id="17-security-policy--coordinated-disclosure"></a><a id="sicherheitsrichtlinie--koordinierte-offenlegung"></a><a id="17-sicherheitsrichtlinie--koordinierte-offenlegung"></a>
## 17. Sicherheitsrichtlinie & Koordinierte Offenlegung

Wir verfolgen ein koordiniertes Offenlegungsverfahren für Schwachstellen mit einem **48-Stunden-Reaktions-SLA** und einer **5-Tage-Triage-Zusage**. Bitte melden Sie Sicherheitsfragen über GitHub Private Advisories oder direkt an `security@open-bricks.org` und `open-science@research-line.org`. Siehe [`SECURITY.md`](SECURITY.md) für alle Einzelheiten.

---

<a id="sec-18"></a><a id="security--license"></a><a id="sicherheit--lizenz"></a><a id="license--statutory-liability-limitation"></a><a id="18-license--statutory-liability-limitation"></a><a id="lizenz--gesetzliche-haftungsbeschraenkung"></a><a id="18-lizenz--gesetzliche-haftungsbeschraenkung"></a>
## 18. Lizenz & Gesetzliche Haftungsbeschränkung

### Lizenz

Dieses Repository und alle darin enthaltenen Manuskripte, Abbildungen und Dokumentationen sind unter der [Creative Commons Attribution 4.0 International Lizenz (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) lizenziert.

### Haftungsausschluss / Liability Disclaimer

Dieses Projekt ist eine **unentgeltliche Open-Science-Veröffentlichung**. Die Haftung des Urhebers ist gemäß **§ 521 BGB** auf **Vorsatz und grobe Fahrlässigkeit** beschränkt. Nutzung auf eigenes Risiko. Keine Wartungszusage, keine Verfügbarkeitsgarantie, keine Gewähr für Fehlerfreiheit oder Eignung für einen bestimmten Zweck.

*This project is an unpaid open-source donation. Liability is limited to intent and gross negligence (§ 521 German Civil Code). Use at your own risk. No warranty, no maintenance guarantee, no fitness-for-purpose assumed.*
