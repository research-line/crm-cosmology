# Changelog

All notable changes to the **Curvature Relaxation Model (CRM)** research repository will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to open-science preprint versioning tied to Zenodo archival records.

## [Unreleased]

## [Papers 8.5](https://doi.org/10.5281/zenodo.25166700) - 2026-12-13

This edition revises all eight core preprints. It restores qualifications from 8.0 that were missing in 8.1–8.4. The Python package retains version 1.3.2. The [calculation guide](scripts/validation/crm85/README.md) and its [German translation](scripts/validation/crm85/README_de.md) document inputs and fixed-parameter checks.

- **Paper I** corrects a distance-integration error and the initialization of a sampler that left the transition parameter fixed. The revised Pantheon+ comparison gives a nominal ΔAIC of +0.21. Adding DESI DR2 with a free distance scale gives −2.07. A hybrid with a QCD-inspired term does not establish a preference for a new component.
- **Paper II** withdraws a preference for a power near two. The historical compressed-data reconstruction gives +1.71 in AIC and +33.98 in BIC for eight parameters against two. It illustrates the sensitivity to the drag scale and baryon loading. The point at z = 0.15 is SDSS-MGS.
- **Paper III** separates the canonical reconstruction bound, the single-plateau obstruction and the historical half-braiding proxy. It withdraws the significance inference from a one-sided prior and reports dynamical and quasistatic comparisons with their failed cases.
- **Paper IV** corrects the current variation, gives a critical exterior solution and derives a charge bound. SPARC comparisons use identical radial samples, a quality subset and tests withholding one galaxy at a time.
- The six completed pairs in the perturbation test, the missing pairing, fixed radius masks, eight PDF hashes and source hashes are explicit regression checks. Legacy figures and pre-8.5 analysis scripts are retained for historical comparison.

## Earlier repository changes

### Changed
- **Manuscript & Publication Artifact Synchronization, PyMuPDF Text-Layer Verification & Automated Contract Testing (RESEARCH_GITHUB_CHECK: 2026-11-07):**
  - Synchronized all 8 canonical manuscript TeX files and publication PDFs (Paper1_DE, Paper1_EN, Paper2_DE, Paper2_EN, Paper3_DE, Paper3_EN, Paper4_DE, Paper4_EN) from the OneDrive research workspace into papers/.
  - Integrated the complete Paper II German translation (1,398 lines, 21 pages, 90,681 characters), fully harmonized with the live Zenodo v8.4 release record (10.5281/zenodo.21946248).
  - Incorporated literature audit corrections and UTF-8 claim hardening across Paper 1, Paper 3, and Paper 4.
  - Cleaned trailing whitespace on table formatting in Paper2_DE.tex and Paper2_EN.tex, ensuring 100% clean git diff --check validation.
  - Executed PyMuPDF text-layer verification across all 167 publication pages (664,432 text-layer characters) confirming exactly 0 mojibake (\ufffd) characters, 0 broken citations ([?]), and 0 unresolved cross-references (??).
  - Added automated contract test module 	ests/test_manuscript_integrity.py with 3 test functions (artifact presence & sizes, page counts & textlayer verification, zero sensitive leaks), expanding test suite coverage to 159 passed tests (100% green).
  - Version remains strictly 1.3.2 frozen pursuant to Pfad A/B immutability rule T-20260920-167562623.
- **Repository Hygiene, PEP 639 License Standardization, Pytest Discovery Isolation & Packaging Contract Tests (Pfad A: 2026-11-01):**
  - Upgraded packaging configuration in `pyproject.toml` to comply with modern setuptools (`>=77`) and PEP 639 SPDX string format (`license = "CC-BY-4.0"` replacing legacy `{ text = "CC-BY-4.0" }` table format that caused build failures under modern setuptools).
  - Removed superseded license classifier from `classifiers` pursuant to PEP 639 strict disambiguation rules (preventing setuptools `InvalidConfigError`).
  - Configured explicit package discovery via `[tool.setuptools.packages.find]` with `include = ["scripts*"]` and exclusions for documentation/data trees to ensure clean flat-layout wheel building.
  - Added `"scripts"` to `norecursedirs` under `[tool.pytest.ini_options]` in `pyproject.toml` to isolate test discovery against external/optional Boltzmann solver scripts (`scripts/test_cfm_fR_native.py`) when pytest is called with explicit directory targets.
  - Hardened `.gitignore` with Python packaging build artifacts (`build/`, `dist/`, `*.egg-info/`, `*.egg`).
  - Extended contract verification suite in `tests/test_metadata.py` with tests for PEP 639 packaging compliance and pytest discovery guardrails.
  - Version remains strictly `1.3.2` frozen pursuant to Pfad A immutability rule `T-20260920-167562623`.
- **Pfad B Discoverability, Interactive Sequence & Flowchart Enhancement & Verification Recency (Pfad B: 2026-10-30):**
  - Enhanced visual flowchart and sequence diagrams in Section 05 and Section 06 across both `README.md` and `README_de.md` by integrating the Deterministic Verification Gatekeeper (`INV-GATE-05`) into the computational dataflow and explicit zero-egress (`INV-ZERO-02`) / unprivileged `RunAsInvoker` (`INV-USER-03`) notes into the lifecycle sequence diagram.
  - Re-audited and synchronized recency timestamps to `2026-10-30` across `README.md`, `README_de.md`, `llms.txt` (`Last-checked: 2026-10-30`), `THIRD_PARTY_LICENSES.md`, `THIRD_PARTY_LICENSES.txt`, and `MARKETING-LOG.txt` Section 13.
  - Updated documentation badges to reflect 154 passing tests (100% green) and verified release status.
  - Added new automated contract verification test in `tests/test_metadata.py` validating Pfad B 2026-10-30 verification recency, sequence diagram boundary annotations, and Level 1 SBOM recency (bringing test suite to 154 passed tests | 100% green). Version remains strictly `1.3.2` frozen pursuant to Pfad B immutability rule `T-20260920-167562623`.
- **Repository Hygiene, CI Lifecycle Workflows, Bilingual CONTRIBUTING.md Guidelines & Contract Tests (Pfad A: 2026-10-03):**
  - Added bilingual `CONTRIBUTING.md` guidelines (English / Deutsch) defining 10 core governance invariants (`INV-DET-01` to `INV-SLA-10`), unprivileged `RunAsInvoker` mode (`INV-USER-03`), Plan D local development workflow (`C:\_Local_DEV\repos\crm-cosmology`), strict version-freeze discipline (`1.3.2` frozen per `T-20260920-167562623`), local quality gates, § 521 BGB statutory disclaimer, and 48h security response SLA.
  - Deployed GitHub Actions lifecycle workflows `.github/workflows/auto-assign.yml` (least-privilege `issues: write`, `pull-requests: write`, `timeout-minutes: 5`, `cancel-in-progress: true`) and `.github/workflows/label-sync.yml` (`EndBug/label-sync@v2`, `timeout-minutes: 5`) with canonical `.github/labels.yml` (11 standard governance labels per GOVERNANCE.md §4.2).
  - Hardened multi-host cloud-sync and lock defense in `.gitignore` with `Desktop.ini`, `desktop.ini`, `ehthumbs.db`, `*.swp`, `*.swo`, `*~`, `TASKPLAN_*.md`, `*-TASKPLAN*`, `*-ASUS-GEI.*`, `*-IDEAPAD-GEI.*`, `*-WORKSTATION-LG.*`, `LOCK.dev.*`, `LOCK.antigravity.*`, `LOCK.bugsearch.*`.
  - Standardized PEP 621 packaging metadata in `pyproject.toml` by registering `Contributing` URL in `[project.urls]`, adding `CONTRIBUTING.md` to `license-files` whitelist, and setting `addopts = "-ra -v --basetemp=.pytest_temp"` in pytest options.
  - Re-audited Level 1 SBOM companion files `THIRD_PARTY_LICENSES.md` and `THIRD_PARTY_LICENSES.txt` (Stand: 2026-10-03) with invariant matrix cross-referencing `CONTRIBUTING.md`.
  - Synchronized documentation badges, `llms.txt` (`Last-checked: 2026-10-03`, 153 tests baseline), and `MARKETING-LOG.txt` Section 12.
  - Expanded automated test suite `tests/test_metadata.py` with 5 new contract tests (bilingual CONTRIBUTING.md guidelines & 10 invariants, CI lifecycle workflows & label sync, PEP 621 Contributing URL and license-files, multi-host lock defense, and Pfad A recency audit), bringing test coverage to 153 passed tests (100% green). Version remains `1.3.2` strictly frozen per `T-20260920-167562623`.
- **Pfad B Discoverability, Visual Architecture & Level 1 SBOM Plain-Text Companion (2026-09-29):**
  - Upgraded 18-point quick navigation in `README.md` and `README_de.md` with explicit `Nav Anchor` table column linking to dual bilateral anchors (`#sec-01` to `#sec-18`) while preserving 100% backwards compatibility for semantic slug anchors (`<a id="...">`).
  - Integrated comprehensive Four-View Architectural Topology ASCII projection (`VIEW 1` to `VIEW 4` / `SICHT 1` to `SICHT 4`) into Section 05 across both English and German documentation, mapping mathematical layers, dataflow verification, module topology, and invariant boundaries.
  - Created canonical plain-text Level 1 SBOM companion `THIRD_PARTY_LICENSES.txt` certifying unprivileged `RunAsInvoker` non-elevation guarantees (`INV-USER-03`), zero-copyleft whitelist compliance, runtime/development dependency inventories, and zero-egress offline verification.
  - Upgraded `pyproject.toml` PEP 621 packaging metadata to declare `THIRD_PARTY_LICENSES.txt` in `license-files` and registered canonical project URLs for `Level 1 SBOM`, `Third-Party Licenses (Text)`, and `Plain-Text License`.
  - Enriched root `NOTICE` with reciprocal cross-references to both markdown and plain-text Level 1 SBOM artifacts.
  - Re-audited `llms.txt` and documentation badges for `2026-09-29` and expanded test suite assertions. Version remains `1.3.2` pursuant to Pfad B immutability rule `T-20260920-167562623`.
- **Technical Hygiene, Multi-Host Guardrails & Metadata Contract Expansion (Pfad A 2026-09-26):**
  - Standardized PEP 621 project URLs in `pyproject.toml` with canonical `Notice` link and saturated `keywords` (20/20 topics aligned with GitHub metadata).
  - Strengthened `.gitignore` multi-host protection against laptop and Apple silicon tokens (`*-LAPTOP*`, `*-Mac Studio*`, `*-MacBook*`, `*-IDEAPAD*`), canonical `.automation-lock`, and testing caches (`.pytest_temp/`, `.hypothesis/`).
  - Added `.pytest_temp` and `.hypothesis` to `norecursedirs` under `[tool.pytest.ini_options]` in `pyproject.toml`.
  - Enriched root `NOTICE` attribution file certifying copyright holder Lukas Geiger, research-line organization, and open-bricks umbrella.
  - Re-audited `THIRD_PARTY_LICENSES.md` (Stand 2026-09-26) with Level 1 SBOM cross-referencing `NOTICE`.
  - Synchronized documentation badges, `llms.txt` (`Last-checked: 2026-09-26`), and `MARKETING-LOG.txt` Section 10.
  - Expanded `tests/test_metadata.py` with 6 automated contract tests verifying PEP 621 Notice URL, saturated keywords, formal NOTICE attribution, multi-host .gitignore patterns, SBOM recency, and unreleased changelog entry (expanding suite to 142 passed tests | 100% green). Version remains `1.3.2` pursuant to Pfad A immutability rule `T-20260920-167562623`.
- **Cross-Platform Test Determinism & Zenodo v8.4 Metadata Sync (2026-09-23):**
  - Synchronized `CITATION.cff` to published Zenodo v8.4 preprint series (`10.5281/zenodo.21946248`, released 2026-08-15).
  - Hardened gate test assertions in `tests/test_dprime_integrable_defect_fusion_gate.py`, `tests/test_dprime_massless_rg_scattering_gate.py`, and `tests/test_smooth_collar_classification_gate.py` with `_assert_nested_approx_equal` to absorb cross-platform (glibc vs MSVCRT) 1-ULP transcendental floating-point precision differences.
- **Technical Hygiene & Lifecycle Workflow Hardening (Pfad A 2026-09-22):**
  - Hardened `.github/workflows/ci.yml` with a bytecode compilation gate (`python -m compileall -q scripts tests`).
  - Added bounded execution timeouts (`timeout-minutes: 10` for `stale.yml`, `timeout-minutes: 5` for `welcome.yml`) and concurrency cancellation (`cancel-in-progress: true`) across issue/PR lifecycle automation workflows.
  - Configured `norecursedirs` under `[tool.pytest.ini_options]` in `pyproject.toml` to guard test discovery against caches, build outputs, and raw datasets.
  - Strengthened `.gitignore` with canonical lock patterns (`LOCK.user.*`, `LOCK.until.*`, `LOCK.condition.*`).
  - Synchronized `llms.txt` Last-checked timestamp (`2026-09-22`) and documentation test badges (`136 passed | 100%`). Version remains `1.3.2` pursuant to Pfad A immutability rule `T-20260920-167562623`.
  - Expanded automated contract test suite in `tests/test_metadata.py` with 5 new verification gates covering bytecode compilation, lifecycle workflow limits, pytest discovery guardrails, canonical lock defense, and changelog hygiene (expanding suite from 131 to 136 tests | 100% green).

## [1.3.2] - 2026-09-20

### Changed
- **Pfad B Discoverability, Visual Architecture & 18-Point Navigation Parity (2026-09-20):**
  - Expanded bilingual navigation from 15 to 18 points across `README.md` and `README_de.md` with 100% reciprocal dual HTML anchors (`<a id="..."></a>`) and complete backwards-compatible preservation of all legacy 1.3.0 anchors.
  - Formulated dedicated Section 3: **Target Personas & Discoverability** defining 4 researcher personas (`[PERSONA-01]` to `[PERSONA-04]`) with objective, core value, and high-intent discovery search queries in English and German.
  - Formulated dedicated Section 4: **Comparative Matrix & Model Invariants** detailing a 10-dimension benchmark comparing CRM against Standard $\Lambda\text{CDM}$, Standard $f(R)$, MOND/TeVeS/RMOND, and General Scalar-Tensor theories, mapped to `INV-DET-01` through `INV-SLA-10`.
  - Upgraded `THIRD_PARTY_LICENSES.md` with a formal **Level 1 Software Bill of Materials (SBOM)**, SPDX license identifiers, copyright holders, isolation boundaries, an Invariant Cross-Reference Matrix, and unprivileged `RunAsInvoker` non-elevation certification.
  - Hardened packaging compliance in `pyproject.toml` by declaring `license-files = ["LICENSE", "NOTICE", "THIRD_PARTY_LICENSES.md"]`.
  - Added explicit German statutory limitation of liability pursuant to Section 521 BGB (*Gefälligkeitsrecht*) in Section 18 of both `README.md` and `README_de.md`.
  - Synchronized version `1.3.2` and `2026-09-20` timestamps across `pyproject.toml`, `README.md`, `README_de.md`, `llms.txt`, `THIRD_PARTY_LICENSES.md`, `MARKETING-LOG.txt`, and contract tests.
  - Expanded automated test suite `tests/test_metadata.py` with 18-point dual navigation assertions, persona validations, 10-dimension comparative matrix checks, Level 1 SBOM audits, RunAsInvoker verification, and § 521 BGB statutory notice checks.

## [1.3.1] - 2026-09-12

### Changed
- **Technical Hygiene, CI Hardening & Metadata Modernization (Pfad A 2026-09-12):**
  - Hardened `.github/workflows/ci.yml` with concurrency control (`cancel-in-progress: true`), job-level `timeout-minutes: 15`, Python 3.13 matrix extension, automated `ruff check .` lint step, and standardized `python -m pytest -ra -v` execution.
  - Hardened `pyproject.toml` PEP 621 compliance with explicit `license-files = ["LICENSE", "NOTICE"]` and expanded `[tool.ruff.lint]` rule sets (`E`, `F`, `W`, `B`, `SIM`, `C4`, `RUF`).
  - Strengthened `.gitignore` defense against multi-host synchronization conflicts (`*-WORKSTATION-LG*`, `*conflicted copy*`, `* (Kopie)*`, `* (Copy)*`, `*.orig`, `*.rej`), canonical locks (`uv.lock`, `!package-lock.json`), and build caches (`.turbo/`, `.nyc_output/`).
  - Cleaned up Python code hygiene across test suites with strict `zip(..., strict=True)` calls and simplified assertion comparisons.
  - Synchronized documentation badges, `llms.txt` Last-checked timestamp (`2026-09-12`), and bilingual documentation parity.
  - Expanded automated contract test suite (`tests/test_metadata.py`) with dedicated verification gates for CI hardening, PEP 621 license-files, Ruff rule expansion, and multi-host gitignore defense.

## [1.3.0] - 2026-09-11

### Added
- **Discoverability, Marketing & Architecture Audit (Pfad B 2026-09-11):**
  - Created `README_de.md` providing complete bilingual documentation parity with identical 15-point quick navigation.
  - Added dual Mermaid architecture diagrams: 4-tier simulation flowchart and 7-step sequence diagram for curated scientific verification lifecycle.
  - Established Table of 10 Governance & Research Invariants (`INV-DET-01` to `INV-SLA-10`) in both English and German.
  - Created `THIRD_PARTY_LICENSES.md` inventorying scientific stack (NumPy, SciPy, Matplotlib, emcee, CLASS/hi_class, pytest, Ruff) with zero-egress compliance assurances.
  - Created `MARKETING-LOG.txt` detailing 4 target personas, high-intent query keywords (EN/DE), sibling ecosystem matrix (16 repositories), and competitive model comparison.
  - Modernized `SECURITY.md` with bilingual policy, 48-hour acknowledgment SLA, 5-day triage commitment, and official `open-bricks.org` and `research-line.org` contacts.
  - Added comprehensive metadata contract test suite (`tests/test_metadata.py`) verifying navigation parity, badges, invariants, and PEP 621 URLs.
  - Bumped version to `1.3.0` across `pyproject.toml`, test suites, and documentation.
  - Configured `[tool.ruff]` and `[tool.pytest.ini_options]` with `pythonpath = ["."]` in `pyproject.toml`.
  - Updated `llms.txt` with `2026-09-11` timestamp, canonical links, and governance invariants.

## [1.2.4] - 2026-07-30

### Changed
- **Technical Hygiene & Maintenance Audit (2026-07-30):**
  - Updated `llms.txt` Last-checked header timestamp to `2026-07-30` and re-verified 4/4 Pytest unit tests 100% passing.
  - Updated `tests/test_crm_cosmology_structure.py` timestamp and version assertions.
  - Bumped version to `1.2.4` in `pyproject.toml` and test suite.

## [1.2.3] - 2026-07-29

### Changed
- **Technical Hygiene & Maintenance Audit (2026-07-29):**
  - Updated `llms.txt` Last-checked header timestamp to `2026-07-29` and re-verified 4/4 Pytest unit tests 100% passing.
  - Updated `tests/test_crm_cosmology_structure.py` timestamp and version assertions.
  - Bumped version to `1.2.3` in `pyproject.toml` and test suite.

## [1.2.2] - 2026-07-27

### Changed
- **Discoverability & Marketing Audit (2026-07-27):**
  - Updated `llms.txt` Last-checked header date to `2026-07-27` and added 4/4 Pytest test suite verification note.
  - Enhanced README header badges with CI build workflow status and Pytest suite badge.

## [1.2.1] - 2026-07-26

### Added
- **Technical Hygiene & Maintenance Audit (2026-07-26):**
  - Standardized PEP 621 `pyproject.toml` with project metadata, dependencies, and `[tool.pytest.ini_options]`.
  - Added automated GitHub Actions CI workflow (`.github/workflows/ci.yml`).
  - Added repository structure and metadata unit test suite (`tests/test_crm_cosmology_structure.py`).
  - Updated `llms.txt` header timestamp to `2026-07-26`.

### Changed
- **Discoverability & Marketing Audit (2026-07-25):**
  - Added Shields.io status badges for Python versions, Open Science, CC BY 4.0 license, Zenodo DOI, and LLM Indexing.
  - Added AI / LLM Agent Indexing callout note (`> [!NOTE]`) referencing `llms.txt`.
  - Added Mermaid system architecture & pipeline flowchart visualizing the theory-to-data workflow.
  - Standardized `llms.txt` header with `Last-checked: 2026-07-25` and enriched discovery search phrases.

## [1.2.0] - 2026-06-10

### Added
- Zenodo v7.0 record synchronization with DOI `10.5281/zenodo.19233559`.
- CITATION.cff metadata integration for reproducible citation.
- Extension Paper V (The Saturation Theorem) and Paper VI (QG-CRM) draft additions.

## [1.1.0] - 2026-03-16

### Added
- Route-3 scalar-vector successor action rebuild audit for Paper IV.
- SPARC galaxy rotation curve dataset integration.
- MCMC posterior analysis scripts for Pantheon+ SNe Ia and MOND checks.

## [1.0.0] - 2025-11-01

### Added
- Initial public open-science preprint repository release for CRM Papers I-IV.
- `hi_class` patch script `scripts/patch_cfm.py` for generic EFT proxy modeling.
- Planck 2018 TT+TE+EE spectrum comparison scripts and figures.
