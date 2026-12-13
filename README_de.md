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
[![Zero-Egress](https://img.shields.io/badge/Privacy-Zero--Egress%20%7C%20Offline-success.svg)](SECURITY.md)
[![RunAsInvoker](https://img.shields.io/badge/Security-RunAsInvoker%20%7C%20Non--Elevation-informational.svg)](SECURITY.md)
[![Security SLA](https://img.shields.io/badge/Security%20SLA-48h%20Response%20%7C%205d%20Triage-blue.svg)](SECURITY.md)
[![Preprint 8.5](https://img.shields.io/badge/Preprint-8.5-blue.svg)](https://doi.org/10.5281/zenodo.25166700)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-research--line-blue.svg)](https://github.com/research-line)
[![Umbrella](https://img.shields.io/badge/Umbrella-open--bricks-purple.svg)](https://github.com/open-bricks)
[![LLM Ready](https://img.shields.io/badge/LLM--Ready-2026--12--13-yellow.svg)](llms.txt)

> [!NOTE]
> **Ausgabe 8.5 · Numerische Korrekturen**
> Aktuelle [Befunde](#sec-02) und [Anleitung zur Nachrechnung](scripts/validation/crm85/README_de.md). Die früheren Pantheon+-Skripte unter `scripts/paper3/` dokumentieren ältere Rechnungen. Die korrigierte Analyse steht in `scripts/validation/crm85/`. Siehe auch [llms.txt](llms.txt).

---

<a id="quick-navigation"></a>
## Schnellnavigation

| # | Abschnitt | Nav Anchor | Beschreibung |
|---|---|---|---|
| 01 | [Schnellreferenz](#quick-reference) | [`#sec-01`](#sec-01) | Zusammenfassung des Repositories und zentrale Missionsparameter |
| 02 | [Wissenschaftliche Hauptergebnisse](#headline-scientific-results) | [`#sec-02`](#sec-02) | Distanzen, Feldgrenzen und Rotationskurven |
| 03 | [Zielgruppen & Auffindbarkeit](#target-personas--discoverability) | [`#sec-03`](#sec-03) | Forscher-Archetypen, Anwendungsfälle und zweisprachige SEO-Schlüsselbegriffe |
| 04 | [Vergleichsmatrix & Modell-Invarianten](#comparative-matrix--model-invariants) | [`#sec-04`](#sec-04) | 10-Dimensionen-Vergleich vs. $\Lambda\text{CDM}$, $f(R)$, MOND/TeVeS und Skalar-Tensor |
| 05 | [Systemarchitektur & Pipeline](#system-architecture--pipeline) | [`#sec-05`](#sec-05) | 4-Ebenen-Architektur der Simulation und Vier-Ansichten-ASCII-Topologie |
| 06 | [Kuratierter Verifikations-Lebenszyklus](#curated-verification-lifecycle) | [`#sec-06`](#sec-06) | 7-stufiges Sequenzdiagramm von der Wirkung bis zur Zenodo-Archivierung |
| 07 | [Governance- & Forschungsinvarianten](#governance--research-invariants) | [`#sec-07`](#sec-07) | 10 verbindliche Standards für Reproduzierbarkeit, Sicherheit und Open Science |
| 08 | [Hauptarbeiten: Theoretische Serie](#core-papers--theoretical-series) | [`#sec-08`](#sec-08) | Papiere I--IV zweisprachig in LaTeX und als PDF-Manuskripte |
| 09 | [Erweiterungsarbeiten: Sättigungstheorem](#extension-papers--saturation-theorem) | [`#sec-09`](#sec-09) | Papiere V--VI, mathematische Sättigungs-Gates und QG-CRM |
| 10 | [MCMC-Datenreproduktion & Datensätze](#mcmc-data-reproduction--datasets) | [`#sec-10`](#sec-10) | Eingaben und Befehle für die Nachrechnung |
| 11 | [hi_class Patch-Dokumentation](#hi_class-patch-documentation) | [`#sec-11`](#sec-11) | Historisches Störungsmodell und kinetischer Test in hi_class |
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

Das Modell der Krümmungsrelaxation (*Curvature Relaxation Model*, CRM) untersucht, ob ein begrenzter Krümmungsbeitrag die kosmische Beschleunigung erklären und zur Beschreibung der Galaxiendynamik beitragen kann. Der Titel der Reihe benennt das Forschungsziel. Ein vollständiger Ersatz des dunklen Sektors bleibt eine Hypothese.

- **Primäres Repository:** [research-line/crm-cosmology](https://github.com/research-line/crm-cosmology)
- **Konzept-DOI:** [10.5281/zenodo.18728935](https://doi.org/10.5281/zenodo.18728935)
- **Aktueller Zenodo-v8.5-Datensatz:** [10.5281/zenodo.25166700](https://doi.org/10.5281/zenodo.25166700)
- Die Softwareversion in `pyproject.toml` bleibt `v1.3.2`. Der Preprint hat eine eigene Versionsgeschichte.
- Die [Lizenz des Repositorys](LICENSE) ist CC BY 4.0. Für externe Daten und Software gelten die jeweiligen Bedingungen.
- Die neue Analyse läuft offline mit lokalen Eingabedateien. Die Datenbeschaffung erfolgt getrennt.

---

<a id="sec-02"></a><a id="headline-scientific-results"></a><a id="2-headline-scientific-results"></a><a id="zentrale-wissenschaftliche-ergebnisse"></a><a id="2-zentrale-wissenschaftliche-ergebnisse"></a>
## 2. Wissenschaftliche Hauptergebnisse

Die acht [Preprints](#sec-08) prüfen verschiedene Teile einer möglichen Theorie. Expansionsgesetz, kanonisches Feld, Störungsmodell und galaktisches Kraftgesetz setzen unterschiedliche Annahmen voraus. Ein gemeinsames relativistisches Modell mit einer Anpassung an alle Beobachtungen bleibt offen.

| Prüfung | Ergebnis in Ausgabe 8.5 | Einordnung |
|---|---|---|
| I · 1.590 Pantheon+-Lichtkurven | χ² = 1399,13 für CRM und 1402,92 für flaches ΛCDM. Nominell ΔAIC = +0,21 | Die Steilheit erreicht die vorgegebene Grenze von 50. |
| I · Pantheon+ und 13 DESI-DR2-Messungen | Nominell ΔAIC = −2,07 für CRM bei freier Distanzskala | Die Mischung aus CRM und einem QCD-motivierten Term erreicht χ² = 1406,20. Sie braucht drei zusätzliche Formparameter und hat gegenüber CRM ein ΔAIC von +2,14. |
| II · Potenzgesetz | Die Festlegung auf β = 3 kostet bei den Supernovae 0,20 in χ² | Die frühere Präferenz für β nahe zwei wird zurückgenommen. |
| II · Historischer Nachbau | Acht gegen zwei Parameter ergeben ΔAIC = +1,71 und ΔBIC = +33,98 | Die ermittelte Expansionsskala hängt von Baryonenlast und Verschiebungsparameter ab. |
| III · Kanonisches Feld | Staubgrenze ≈ 0,27328 für ein gemeinsames Zielprofil mit Materiekoeffizient ≈ 0,329 | Für ein einzelnes tanh²-Potential bleibt unter den angegebenen Annahmen ein positiver gleichmäßiger Mindestfehler. Verrauschte Einzelmessungen erfordern einen eigenen Test. |
| III · Diagonale CMB-Residuen bei hohen Multipolen | 6625,16 an einem historischen Modellpunkt und 6628,81 für die Referenz | Der Hintergrund enthält kalte dunkle Materie. Bei sechs auswertbaren Paaren mit geänderter Kinetizität kehrt sich der Vergleich unter dynamischer Entwicklung um. |
| IV · Rotationskurven | 171 Galaxien auf 3.365 gemeinsamen Radien. Nach Qualitätsauswahl bleiben 140 auf 2.684 Radien. | Der Vergleich mit einer festen Beschleunigungsskala hängt von den Grenzen für die Sternmasse ab. |

Die Differenzen sind als Kandidat minus Referenz definiert. Besonders an Parametergrenzen sind die Informationskriterien nominell zu verstehen. Die [Anleitung zur Nachrechnung](scripts/validation/crm85/README_de.md) nennt Prüfsummen, Parameter, Kontrollrechnungen und die beiden numerischen Korrekturen. Die folgenden Grafiken zeigen ältere Läufe. Für den aktuellen Stand gelten die Tabellen und Abbildungen der Arbeiten.

### Abbildungen früherer Analysen

| CMB-Spektrum-Vergleich | MCMC-Posterior-Konturen |
|---|---|
| ![CMB TT-Leistungsspektrum-Vergleich](figures/paper1/cfm_cl_comparison.png) | ![cfm_fR MCMC Posterior-Corner-Plot](figures/paper2/cfm_contour.png) |

| MOND-MCMC-Posterior | SPARC Radiale Beschleunigungsrelation (RAR) |
|---|---|
| ![CFM plus MOND MCMC Posterior-Plot](figures/paper3/CFM_MOND_MCMC_Posteriors.png) | ![SPARC radiale Beschleunigungsrelation](results/paper4/sparc/rar_full_sparc.png) |

---

<a id="sec-03"></a><a id="target-personas--discoverability"></a><a id="3-target-personas--discoverability"></a><a id="zielgruppen--auffindbarkeit"></a><a id="3-zielgruppen--auffindbarkeit"></a>
## 3. Zielgruppen & Auffindbarkeit

`crm-cosmology` ist für vier spezialisierte Forscher- und Entwickler-Zielgruppen in theoretischer Physik, computergestützter Astrophysik, Open-Science-Peer-Review und autonomer KI-Forschung konzipiert:

### [PERSONA-01] Theoretische Kosmologen & Forscher für modifizierte Gravitation
- **Fokus:** Formulierung geometrischer Wirkungen, Untersuchung von $f(R)$-Skalaron-Dynamik, Test von Horndeski/EFT-Proxies und Entwicklung ultravioletter Vervollständigungen (QG-CRM).
- Die Arbeiten leiten Bedingungen für skalare Rekonstruktionen her und prüfen stärkere Aussagen anhand konkreter Gegenbeispiele.
- **Suchbegriffe:**
  - `Modell der Krümmungsrelaxation geometrische Kosmologie`
  - `Modifizierte Gravitation f(R) ohne dunkle Materie`
  - `Horndeski Skalarfeld Sättigungstheorem`
  - `Quanten-quadratische Gravitation UV-Vervollständigung QG-CRM`

### [PERSONA-02] Rechnergestützte Astrophysiker & MCMC-Datenmodellierer
- **Fokus:** Ausführung von Boltzmann-Störungscodes (CLASS/hi_class), Durchführung von Parameterschätzungen mit emcee und Konfrontation von Modellen mit kosmologischen Beobachtungsdaten.
- Die neuen Skripte rechnen Distanzanpassungen nach und prüfen, wie empfindlich die CMB- und SPARC-Vergleiche sind.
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
- **Zentraler Nutzen:** Standardisiertes maschinenlesbares [`llms.txt`](llms.txt), 18-Punkte-Doppelanker-Navigationsparität, unprivilegierte `RunAsInvoker`-Zertifizierung und 100% offline Zero-Egress-Betrieb.
- **Suchbegriffe:**
  - `llms.txt crm cosmology research-line`
  - `Zero-Egress reproduzierbare Kosmologie Testsuite`
  - `RunAsInvoker modifizierte Gravitation Python Testsuite`
  - `Invarianten Kreuzreferenz Matrix research-line`

---

<a id="sec-04"></a><a id="comparative-matrix--model-invariants"></a><a id="4-comparative-matrix--model-invariants"></a><a id="vergleichsmatrix--modell-invarianten"></a><a id="4-vergleichsmatrix--modell-invarianten"></a>
## 4. Vergleichsmatrix & Modell-Invarianten

Die Spalten beschreiben typische Beispiele. Auch innerhalb einer Modellfamilie unterscheiden sich die Annahmen. Zum Geltungsbereich der CRM-Rechnungen siehe [Abschnitt 2](#sec-02).

| Dimension / Eigenschaft | Standard-$\Lambda\text{CDM}$ | Standard-$f(R)$-Gravitation | MOND / TeVeS / RMOND | Allgemeine Skalar-Tensor-Theorie | Modell der Krümmungsrelaxation (CRM) |
|---|---|---|---|---|---|
| **1. Dunkle-Energie-Mechanismus** (`INV-DET-01`) | Kosmologische Konstante $\Lambda$ (Koinzidenzproblem) | Vakuumkrümmung / Skalaron $R + f(R)$ | Empirisches Skalarfeld oder dunkles Fluid | Slow-Roll Quintessenz-Skalar $V(\phi)$ | Phänomenologische Sättigung mit Einschränkungen für skalare Realisierungen |
| **2. Dunkle Materie & Halo-Auflösung** (`INV-ZERO-02`) | Kalte dunkle Materie (CDM-Teilchen, unentdeckt) | Unvollständig (benötigt Halos dunkler Materie) | Beschleunigungsskala $a_0 \approx 1{,}2 \times 10^{-10}\text{ m/s}^2$ | Unvollständig (stützt sich auf CDM-Halos) | Potenzgesetz für den Hintergrund. Das Skalaron scheidet als frühe Materie aus. Linseneffekt, Abschirmung und ein gemeinsames Kraftgesetz bleiben offen. |
| **3. Planck 2018 CMB TT+TE+EE Fit** (`INV-USER-03`) | Kanonische Basislinie ($\Delta\chi^2 = 0{,}0$) | Durchwachsen (Feinabstimmung für Sonnensystemtests nötig) | Schwierig (Spannung bei drittem akustischem Peak) | Ähnlich zu $\Lambda\text{CDM}$ mit zusätzlichen Freiheitsgraden | Diagnose mit kalter dunkler Materie im Hintergrund. Eine vollständige Likelihood für ein baryonisches Modell bleibt offen. |
| **4. Gravitationswellen-Geschwindigkeit ($c_{\text{gw}} = c$)** (`INV-DATA-04`) | Trivial ($c_{\text{gw}} = c$) | Strikt konform ($\alpha_T = 0$) | Strenge Feinabstimmung / disformale Schranken | Viele Horndeski-Modelle durch GW170817 ausgeschlossen | Lichtgeschwindigkeit für Tensoren im geprüften Störungsmodell. Weitere Sektoren erfordern eigene Prüfungen. |
| **5. Galaktische RAR auf SPARC 171 Galaxien** (`INV-GATE-05`) | Erfordert individuelle Halo-Anpassung (NFW) | Erfordert individuelle Halo-Anpassung | Natürliche Übereinstimmung mit McGaugh-Relation | Erfordert externe CDM-Halos | Empirisches Beschleunigungsgesetz bei festen Radien. Eine gemeinsame Anpassung der Wirkung bleibt offen. |
| **6. Mathematisches Sättigungsgesetz** (`INV-ARCH-06`) | N/A (lineare Einstein-Feldgleichungen) | Ad-hoc-Potenzgesetz oder Polynom | Empirische Interpolationsfunktionen $\mu(x)$ | Phänomenologische Skalarpotentiale | **Sättigungstheorem (Arbeit V) mit Kragen-Klassifikation & $D'$-Quotient** |
| **7. Boltzmann-Code-Integration** (`INV-PLAT-07`) | Nativ CLASS / CAMB | Standard EFTCAMB / hi_class | Speziell modifiziertes CAMB (z. B. Skordis-Zlosnik) | Generische hi_class EFT-Parametrisierung | Historisches Störungsmodell in hi_class mit Prüfung des kinetischen Terms |
| **8. 100% Offline & Zero-Egress** (`INV-OPEN-08`) | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Akademischer Code, uneinheitlich | Die Rechnungen zu 8.5 nutzen lokale Daten. |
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
 |   Störungstest mit hi_class       Skalarfeldgrenze             Rotationskurven     |
 |   Halbe Braiding-Kopplung         Kanonischer Staub            171 SPARC-Galaxien  |
 |   Dynamische Entwicklung          Positive Verschiebungsladung Gemeinsame Radien   |
 +-----------------------------+------------------------------------+-----------------+
                               |                                    |
                    (Parameterschätzung)                   (mathematische Beweis-Gates)
                               v                                    v
========================================================================================
[SICHT 3: MCMC-KETTEN, BEOBACHTUNGSDATEN & NUMERISCHE SENSITIVITÄT] [SICHT 4: OPEN-SCIENCE-PROOF-LEDGER, GATES & ZITATIONSARCHIV]
------------------------------------------------------------------  -------------------------------------------------------------
 Kuratierte Beobachtungsdatensätze (Planck / Pantheon+ / SPARC)      Unveränderlicher Forschungsnachweis & Zenodo-Ledger
 +---------------------------------------------------------------+  +-----------------------------------------------------------+
 | Diagonale Planck-Residuen bei hohen Multipolen                 |  | Zenodo-Preprints 8.5 und Vorgänger                        |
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
        D1["Planck 2018 TT, TE, EE · ℓ ≥ 30"]
        D2["Pantheon+ Supernovae SNe Ia Datensatz"]
        D3["SPARC Galaxien-Rotationskurven & MOND"]
    end

    subgraph Verification ["Deterministischer Gatekeeper (INV-GATE-05)"]
        V1["Dateiprüfsummen und numerische Tests"]
        V2["Zero-Egress- & RunAsInvoker-Grenze"]
    end

    subgraph Outputs ["Reproduzierbare Artefakte"]
        O1["Leistungsspektren und diagonale Residuen"]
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

    Theorist->>Repo: Störungsmodell festlegen (cfm_fR)
    Repo->>Solver: Wende nativen C-Patch an (scripts/patch_cfm.py)
    Data-->>Repo: Stelle Beobachtungsdaten bereit (CMB/SN/SPARC)
    Note over Repo,Sampler: Zero-Egress Offline-Grenze (INV-ZERO-02) & RunAsInvoker unprivilegierte Ausführung (INV-USER-03)
    Repo->>Sampler: Führe Parameterschätzung & MCMC-Sampling aus
    Sampler-->>Repo: Diagonale Summen und Solver-Ergebnisse vergleichen
    Repo->>Gates: Führe deterministische Beweis-Gates & Vertragstests aus (pytest)
    Note over Gates,Theorist: Dateiidentität und Annahmen prüfen (INV-GATE-05)
    Gates-->>Theorist: Diagnose, offene Grenzen und Preprints
    Theorist->>Zenodo: Permanente Archivierung und Registrierung (Concept-DOI 10.5281/zenodo.18728935)
```

---

<a id="sec-07"></a><a id="governance--research-invariants"></a><a id="7-governance--research-invariants"></a><a id="governance--forschungs-invarianten"></a><a id="7-governance--forschungs-invarianten"></a>
## 7. Governance- & Forschungsinvarianten

Jedes Release von `crm-cosmology` erzwingt zehn verbindliche Forschungs- und Sicherheits-Verträge:

| Invarianten-ID | Titel | Operativer Vertrag & Verifikation |
|---|---|---|
| `INV-DET-01` | Deterministische numerische Verifikation | Feste Punkte vor dem Nachfit vergleichen. Zufallsstarts und Toleranzen angeben. Optimierung und Lösungswege können sich je nach Umgebung unterscheiden. |
| `INV-ZERO-02` | 100% Offline & Zero-Egress Privatsphäre | Null ausgehende Netzwerkaufrufe, null Telemetrie und null Cloud-Abhängigkeiten bei allen Berechnungen. |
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
| **Arbeit I** | [`papers/Paper1_EN.tex`](papers/Paper1_EN.tex) · [PDF](papers/Paper1_EN.pdf) | [`papers/Paper1_DE.tex`](papers/Paper1_DE.tex) · [PDF](papers/Paper1_DE.pdf) | Distanzintegral, Stichprobe, Pantheon+, DESI und QCD-Vergleich |
| **Arbeit II** | [`papers/Paper2_EN.tex`](papers/Paper2_EN.tex) · [PDF](papers/Paper2_EN.pdf) | [`papers/Paper2_DE.tex`](papers/Paper2_DE.tex) · [PDF](papers/Paper2_DE.pdf) | Konstantes und laufendes Potenzgesetz, Baryonenlast und komprimierte CMB-Werte |
| **Arbeit III** | [`papers/Paper3_EN.tex`](papers/Paper3_EN.tex) · [PDF](papers/Paper3_EN.pdf) | [`papers/Paper3_DE.tex`](papers/Paper3_DE.tex) · [PDF](papers/Paper3_DE.pdf) | Staubgrenze, Skalarpotential und Vergleich der Störungsrechnungen |
| **Arbeit IV** | [`papers/Paper4_EN.tex`](papers/Paper4_EN.tex) · [PDF](papers/Paper4_EN.pdf) | [`papers/Paper4_DE.tex`](papers/Paper4_DE.tex) · [PDF](papers/Paper4_DE.pdf) | Ladung, Vektorwirkung, stationäre Lösungen und SPARC auf gemeinsamen Radien |

---

<a id="sec-09"></a><a id="extension-papers--saturation-theorem"></a><a id="9-extension-papers--saturation-theorem"></a><a id="erweiterungspublikationen--saettigungstheorem"></a><a id="9-erweiterungspublikationen--saettigungstheorem"></a>
## 9. Erweiterungsarbeiten: Sättigungstheorem

| Arbeit | Englisches Manuskript | Deutsches Manuskript | Thema & Umfang | Zenodo DOI |
|---|---|---|---|---|
| **Arbeit V** | [`papers/extensions/Paper5_EN.tex`](papers/extensions/Paper5_EN.tex) | [`papers/extensions/Paper5_DE.tex`](papers/extensions/Paper5_DE.tex) | Das Sättigungstheorem: Bedingte projektive Kragen-Normalform für tanh-Sättigung | [10.5281/zenodo.19036188](https://doi.org/10.5281/zenodo.19036188) |
| **Arbeit VI** | [`papers/extensions/Paper6_EN.tex`](papers/extensions/Paper6_EN.tex) | [`papers/extensions/Paper6_DE.tex`](papers/extensions/Paper6_DE.tex) | QG-CRM: Ultraviolette Vervollständigung über Quanten-quadratische Gravitation (Entwurf) | [10.5281/zenodo.19352448](https://doi.org/10.5281/zenodo.19352448) |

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

### Korrigierte Ergebnisse nachrechnen

Die [Anleitung zu Ausgabe 8.5](scripts/validation/crm85/README_de.md) beschreibt den Ablauf in einem neuen Verzeichnis. Zuerst die Eingaben gegen `data_sources.json` prüfen, dann `quick_check.py` ausführen. Die beiden Supernova-Korrekturen betreffen Distanzen und Parameterschätzung. Ältere Skripte und Grafiken bleiben zum Vergleich verfügbar. Die Nummerierung ihrer Ordner stammt aus einer früheren Gliederung.

### Historische Umgebung

```bash
# Repository klonen
git clone https://github.com/research-line/crm-cosmology.git
cd crm-cosmology

# Wissenschaftliche Python-Abhängigkeiten installieren
pip install -r requirements.txt
```

### Archivierte Vergleiche

Die älteren Verfahren in `scripts/paper1/` bis `scripts/paper4/` dokumentieren den früheren Stand. Für die Abstandssumme mit zusätzlichem Endpunkt, das Stichprobenbeispiel mit festem Übergangszeitpunkt und die wechselnden Radien gelten die Einschränkungen in den Arbeiten. Für neue Analysen dienen die Skripte zu 8.5.

---

<a id="sec-11"></a><a id="hi_class-patch-documentation"></a><a id="11-hi_class-patch-documentation"></a><a id="hi_class-patch-dokumentation"></a><a id="11-hi_class-patch-dokumentation"></a>
## 11. hi_class Patch-Dokumentation

Das historische Skript `scripts/patch_cfm.py` ergänzt [hi_class](https://github.com/miguelzuma/hi_class_public) um das Störungsmodell `cfm_fR`. Die Eingabeamplitude ist u. Implementiert sind α_M(a) = u n aⁿ/(1 + u aⁿ) und α_B = −α_M/2. Für metrisches f(R) gilt in dieser Konvention α_B = −α_M. Arbeit III erklärt die Bedeutung dieses Unterschieds und die getrennte Prüfung der Kinetizität.

| # | Modifizierte Datei | Ort | Funktionale Änderung |
|---|---|---|---|
| 0 | `include/background.h` | `gravity_model` Enum | Fügt `cfm_fR` zur Aufzählung der Gravitationsmodelle hinzu |
| 1 | `gravity_models_smg.c` | `gravity_models_init()` | Registriert `cfm_fR` als neues Gravitationsmodell mit 3 Parametern |
| 2 | `gravity_models_smg.c` | `gravity_functions_smg()` | Berechnet die phänomenologischen Kopplungsfunktionen für die angegebene Amplitude und den Exponenten |
| 3 | `gravity_models_smg.c` | `gravity_print_stdout_smg()` | Gibt die Parameter lokal aus |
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
    validation/crm85/          # Nachrechnungen und Prüfungen zu 8.5
    paper1/                    # Arbeit I: CMB, MCMC-Analyse
    paper2/                    # Arbeit II: Modellvergleich, Kontur-Plots
    paper3/                    # Arbeit III: Pantheon+, MOND, Skalaron
    paper4/                    # Arbeit IV: Galaktisches MOND, SPARC
    paper5/                    # Arbeit V: D'-Diagnosekandidaten-Gates
  results/                     # Generierte Resultate, Tabellen und Zertifikate
  figures/                     # Hochauflösende wissenschaftliche Abbildungen
  research/                    # Forschungsaudits & Arbeitsnotizen
  tests/                       # Integritäts- und Regressionstests
```

---

<a id="sec-16"></a><a id="testing--reproducibility"></a><a id="verification-testing--reproducibility"></a><a id="16-verification-testing--reproducibility"></a><a id="tests--reproduzierbarkeit"></a><a id="16-tests--reproduzierbarkeit"></a>
## 16. Tests & Reproduzierbarkeit

Führen Sie die gesamte Verifikations- und Vertragstestsuite aus mit:

```bash
# Prüfungen des Repositorys ausführen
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
