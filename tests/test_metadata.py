"""Metadata, security, documentation, and Pfad B contract parity tests for crm-cosmology."""

from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_pyproject_toml_structure():
    """Verify that pyproject.toml exists and contains valid metadata and PEP 621 classifiers."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    assert pyproject_path.exists(), "pyproject.toml must exist"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    assert "project" in data
    project = data["project"]
    assert project.get("name") == "crm-cosmology"
    assert project.get("version") == "1.3.2"
    assert "description" in project
    assert project.get("requires-python") == ">=3.10"
    assert "license" in project
    assert project.get("license-files") == ["LICENSE", "NOTICE", "THIRD_PARTY_LICENSES.md", "THIRD_PARTY_LICENSES.txt", "CONTRIBUTING.md"]

    classifiers = project.get("classifiers", [])
    assert "Programming Language :: Python :: 3.12" in classifiers
    assert "Programming Language :: Python :: 3.13" in classifiers
    assert "Operating System :: OS Independent" in classifiers
    assert "Topic :: Scientific/Engineering :: Physics" in classifiers
    assert "Topic :: Scientific/Engineering :: Astronomy" in classifiers

    urls = project.get("urls", {})
    assert "Homepage" in urls
    assert "Repository" in urls
    assert "Documentation" in urls
    assert "Bug Tracker" in urls
    assert "Contributing" in urls
    assert "Changelog" in urls
    assert "Security" in urls
    assert "Parent Organization" in urls
    assert "Umbrella Ecosystem" in urls
    assert "Third-Party Licenses" in urls
    assert "Marketing Log" in urls
    assert "LLM Ready" in urls
    assert "Zenodo DOI" in urls


def test_pep621_ecosystem_urls():
    """Verify that PEP 621 project URLs link to the research-line org, security policy, and open-bricks umbrella."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = data.get("project", {}).get("urls", {})

    assert urls.get("Parent Organization") == "https://github.com/research-line"
    assert urls.get("Umbrella Ecosystem") == "https://github.com/open-bricks"
    assert urls.get("Security") == "https://github.com/research-line/crm-cosmology/blob/main/SECURITY.md"
    assert urls.get("Third-Party Licenses") == "https://github.com/research-line/crm-cosmology/blob/main/THIRD_PARTY_LICENSES.md"
    assert urls.get("Marketing Log") == "https://github.com/research-line/crm-cosmology/blob/main/MARKETING-LOG.txt"
    assert urls.get("LLM Ready") == "https://github.com/research-line/crm-cosmology/blob/main/llms.txt"


def test_llms_txt_structure_and_timestamp():
    """Verify that llms.txt contains required sections, canonical links, and current check timestamp."""
    llms_path = REPO_ROOT / "llms.txt"
    assert llms_path.exists(), "llms.txt must exist in repo root"
    content = llms_path.read_text(encoding="utf-8")

    assert "# Curvature Relaxation Model (CRM)" in content
    assert "## Last-checked: 2026-12-13" in content
    assert "Local release status: v1.3.2" in content
    assert "## Canonical Links" in content
    assert "SECURITY.md" in content
    assert "NOTICE" in content
    assert "THIRD_PARTY_LICENSES.md" in content
    assert "MARKETING-LOG.txt" in content
    assert "README_de.md" in content
    assert "## Summary" in content
    assert "## Interfaces & Reproduction Workflows" in content
    assert "## Safety & Governance Invariants" in content
    assert "## Search Phrases" in content
    assert "INV-DET-01" in content
    assert "INV-LLM-09 (Machine-Readable LLM Parity)**: Structured manifest via llms.txt and 18-point navigation anchors." in content
    assert "INV-SLA-10" in content


def test_readme_and_readme_de_parity():
    """Verify that README.md and README_de.md are present with synchronized badges and cross-links."""
    readme_en = REPO_ROOT / "README.md"
    readme_de = REPO_ROOT / "README_de.md"

    assert readme_en.exists(), "README.md must exist"
    assert readme_de.exists(), "README_de.md must exist"

    en_content = readme_en.read_text(encoding="utf-8")
    de_content = readme_de.read_text(encoding="utf-8")

    # Both must reference each other
    assert "README_de.md" in en_content
    assert "README.md" in de_content

    # Both must link to standard project documents
    for doc in ["llms.txt", "SECURITY.md", "NOTICE", "CHANGELOG.md", "THIRD_PARTY_LICENSES.md", "MARKETING-LOG.txt", "pyproject.toml"]:
        assert doc in en_content, f"Missing {doc} in README.md"
        assert doc in de_content, f"Missing {doc} in README_de.md"

    # Check status badges
    assert "Version-1.3.2-blue.svg" in en_content
    assert "Version-1.3.2-blue.svg" in de_content
    date = (REPO_ROOT / "llms.txt").read_text(encoding="utf-8").splitlines()[0].removeprefix("## Last-checked: ")
    stamp = "LLM--Ready-" + date.replace("-", "--")
    assert stamp in en_content
    assert stamp in de_content
    assert "Attribution-NOTICE" in en_content
    assert "Attribution-NOTICE" in de_content
    assert "Ecosystem-research--line-blue.svg" in en_content
    assert "Ecosystem-research--line-blue.svg" in de_content
    assert "Umbrella-open--bricks-purple.svg" in de_content
    assert "Zero--Egress" in en_content
    assert "Security%20SLA-48h%20Response%20%7C%205d%20Triage" in en_content


def test_readme_navigation_18_points_parity():
    """Verify that both READMEs contain all 18 quick navigation points with reciprocal dual anchors."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    expected_anchors = [
        "quick-reference",
        "headline-scientific-results",
        "target-personas--discoverability",
        "comparative-matrix--model-invariants",
        "system-architecture--pipeline",
        "curated-verification-lifecycle",
        "governance--research-invariants",
        "core-papers--theoretical-series",
        "extension-papers--saturation-theorem",
        "mcmc-data-reproduction--datasets",
        "hi_class-patch-documentation",
        "sibling-research--ecosystem-matrix",
        "discovery--llm-context",
        "level-1-sbom--third-party-licenses",
        "repository-structure",
        "testing--reproducibility",
        "security-policy--coordinated-disclosure",
        "license--statutory-liability-limitation",
    ]

    for anchor in expected_anchors:
        assert f"#{anchor}" in en_content, f"Missing anchor #{anchor} in README.md navigation"
        assert f"#{anchor}" in de_content, f"Missing anchor #{anchor} in README_de.md navigation"
        assert f'id="{anchor}"' in en_content, f"Missing anchor id='{anchor}' in README.md body"
        assert f'id="{anchor}"' in de_content, f"Missing anchor id='{anchor}' in README_de.md body"

    # Verify legacy anchors are preserved for backwards compatibility
    assert 'id="third-party-licenses"' in en_content
    assert 'id="third-party-licenses"' in de_content
    assert 'id="security--license"' in en_content
    assert 'id="security--license"' in de_content


def test_dual_mermaid_diagrams_parity():
    """Verify that both READMEs contain the system architecture flowchart and verification sequence diagram."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    # Flowchart diagram
    assert "flowchart TD" in en_content
    assert "flowchart TD" in de_content

    # Sequence diagram with autonumber
    assert "sequenceDiagram" in en_content
    assert "autonumber" in en_content
    assert "sequenceDiagram" in de_content
    assert "autonumber" in de_content


def test_governance_invariants_table_parity():
    """Verify that both READMEs contain the table of 10 Governance & Research Invariants."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    invariants = [
        "INV-DET-01",
        "INV-ZERO-02",
        "INV-USER-03",
        "INV-DATA-04",
        "INV-GATE-05",
        "INV-ARCH-06",
        "INV-PLAT-07",
        "INV-OPEN-08",
        "INV-LLM-09",
        "INV-SLA-10",
    ]

    for inv in invariants:
        assert inv in en_content, f"Missing {inv} in README.md"
        assert inv in de_content, f"Missing {inv} in README_de.md"


def test_sibling_research_matrix_parity():
    """Verify that all 16 sibling repositories are correctly linked in both README files."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    expected_slugs = [
        "abc-hct",
        "functional-stability-theory",
        "fst-nash",
        "prompt-archaeology-casestudy2",
        "connes-cvs",
        "rh-even-dominance",
        "economic-sanctions-coercive-diplomacy",
        "open-bricks",
        "decision-clicker",
        "clip-storyboard-director",
        "system-auditor",
        "safe-start-for-codex",
        "CultureEvolution",
        "WinStorePackager",
        "DokuZen",
        "UniversalDocsGrabber",
    ]

    for slug in expected_slugs:
        assert slug in en_content, f"Missing sibling {slug} in README.md"
        assert slug in de_content, f"Missing sibling {slug} in README_de.md"


def test_security_policy_sla_and_contacts():
    """Verify that SECURITY.md defines supported versions matrix, 48h response SLA, and ecosystem contacts."""
    sec_path = REPO_ROOT / "SECURITY.md"
    assert sec_path.exists(), "SECURITY.md must exist in repo root"
    content = sec_path.read_text(encoding="utf-8")

    assert "# Security Policy / Sicherheitsrichtlinie" in content
    assert "## English" in content
    assert "## Deutsch" in content
    assert "Supported Versions" in content
    assert "1.3.x" in content
    assert "48 hours" in content
    assert "48 Stunden" in content
    assert "5 business days" in content
    assert "5 Werktagen" in content
    assert "security@open-bricks.org" in content
    assert "open-science@research-line.org" in content
    assert "lukas@open-bricks.org" in content


def test_third_party_licenses_inventory():
    """Verify that THIRD_PARTY_LICENSES.md lists core libraries and zero-egress compliance."""
    lic_path = REPO_ROOT / "THIRD_PARTY_LICENSES.md"
    assert lic_path.exists(), "THIRD_PARTY_LICENSES.md must exist in repo root"
    content = lic_path.read_text(encoding="utf-8")

    assert "NumPy" in content
    assert "SciPy" in content
    assert "Matplotlib" in content
    assert "emcee" in content
    assert "CLASS / hi_class" in content
    assert "pytest" in content
    assert "Ruff" in content
    assert "Zero-Egress" in content
    assert "RunAsInvoker" in content


def test_marketing_log_audit_and_personas():
    """Verify that MARKETING-LOG.txt exists and contains the 4 personas, search keywords, and invariants."""
    mkt_path = REPO_ROOT / "MARKETING-LOG.txt"
    assert mkt_path.exists(), "MARKETING-LOG.txt must exist in repo root"
    content = mkt_path.read_text(encoding="utf-8")

    assert "crm-cosmology -- Marketing, Discoverability & Architecture Audit" in content
    assert "1. EXECUTIVE SUMMARY & VALUE PROPOSITION" in content
    assert "2. TARGET AUDIENCES & PERSONAS" in content
    assert "3. SEARCH PHRASES & DISCOVERABILITY KEYWORDS" in content
    assert "4. SIBLING ECOSYSTEM & PARTNER NETWORK MATRIX" in content
    assert "5. COMPETITIVE & MODEL COMPARISON MATRIX" in content
    assert "6. GOVERNANCE & RESEARCH INVARIANTS" in content
    assert "8. PFAD B DISCOVERABILITY, VISUAL ARCHITECTURE & 18-POINT NAV PARITY" in content
    assert "INV-DET-01" in content
    assert "INV-SLA-10" in content


def test_gitignore_hygiene_patterns():
    """Verify that .gitignore excludes synchronization conflicts, lockfiles, and raw data."""
    gi_path = REPO_ROOT / ".gitignore"
    assert gi_path.exists(), ".gitignore must exist"
    content = gi_path.read_text(encoding="utf-8")

    assert "data/raw/" in content
    assert "*-conflict-*" in content
    assert "*.sync-conflict-*" in content
    assert "*-WORKSTATION*" in content
    assert "*-ASUS-GEI*" in content
    assert "LOCK" in content
    assert ".ruff_cache/" in content
    assert ".pytest_cache/" in content
    assert "build/" in content
    assert "*.egg-info/" in content


def test_changelog_recent_pfad_b_entry():
    """Verify that CHANGELOG.md contains release 1.3.0 with Pfad B additions."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    assert cl_path.exists(), "CHANGELOG.md must exist"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [1.3.0] - 2026-09-11" in content
    assert "Discoverability, Marketing & Architecture Audit" in content
    assert "README_de.md" in content
    assert "THIRD_PARTY_LICENSES.md" in content
    assert "MARKETING-LOG.txt" in content


def test_ci_workflow_hardening():
    """Verify that CI workflow has timeout-minutes, concurrency, Python 3.13, and Ruff linting."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_path.exists(), "ci.yml must exist"
    content = ci_path.read_text(encoding="utf-8")

    assert "timeout-minutes: 15" in content
    assert "concurrency:" in content
    assert "cancel-in-progress: true" in content
    assert '"3.13"' in content
    assert "Lint with Ruff" in content
    assert "python -m ruff check ." in content
    assert "python -m pytest -ra -v" in content


def test_pep621_license_files_and_ruff_rules():
    """Verify PEP 621 license-files and comprehensive Ruff ruleset."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    assert data.get("project", {}).get("license-files") == ["LICENSE", "NOTICE", "THIRD_PARTY_LICENSES.md", "THIRD_PARTY_LICENSES.txt", "CONTRIBUTING.md"]
    ruff_select = data.get("tool", {}).get("ruff", {}).get("lint", {}).get("select", [])
    for rule in ["E", "F", "W", "B", "SIM", "C4", "RUF"]:
        assert rule in ruff_select, f"Missing {rule} in tool.ruff.lint.select"


def test_gitignore_multi_host_defense():
    """Verify that .gitignore guards against Workstation/Laptop conflict files, canonical locks, and build caches."""
    gi_path = REPO_ROOT / ".gitignore"
    content = gi_path.read_text(encoding="utf-8")

    assert "*-WORKSTATION-LG*" in content
    assert "*conflicted copy*" in content
    assert "* (Kopie)*" in content
    assert "* (Copy)*" in content
    assert "*.orig" in content
    assert "*.rej" in content
    assert "!package-lock.json" in content
    assert ".turbo/" in content
    assert ".nyc_output/" in content


def test_changelog_v131_pfad_a_entry():
    """Verify that CHANGELOG.md contains release 1.3.1 with Pfad A technical hygiene."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [1.3.1] - 2026-09-12" in content
    assert "Technical Hygiene, CI Hardening & Metadata Modernization" in content


def test_target_personas_and_high_intent_queries():
    """Verify that both READMEs contain the 4 personas and high-intent queries."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    for persona in ["[PERSONA-01]", "[PERSONA-02]", "[PERSONA-03]", "[PERSONA-04]"]:
        assert persona in en_content, f"Missing {persona} in README.md"
        assert persona in de_content, f"Missing {persona} in README_de.md"

    assert "curvature relaxation model CRM cosmology" in en_content
    assert "Modell der Krümmungsrelaxation geometrische Kosmologie" in de_content


def test_comparative_matrix_ten_dimensions():
    """Verify that both READMEs contain the 10-dimension comparative matrix."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    alternatives = ["Standard $\\Lambda\\text{CDM}$", "MOND / TeVeS / RMOND", "Curvature Relaxation Model (CRM)"]
    for alt in alternatives:
        assert alt in en_content, f"Missing {alt} in README.md comparative matrix"

    for inv in ["INV-DET-01", "INV-ZERO-02", "INV-USER-03", "INV-DATA-04", "INV-GATE-05", "INV-ARCH-06", "INV-PLAT-07", "INV-OPEN-08", "INV-LLM-09", "INV-SLA-10"]:
        assert inv in en_content, f"Missing {inv} in README.md comparative matrix"
        assert inv in de_content, f"Missing {inv} in README_de.md comparative matrix"


def test_third_party_licenses_sbom_and_run_as_invoker():
    """Verify Level 1 SBOM, Invariant Cross-Reference Matrix, and RunAsInvoker guarantee in THIRD_PARTY_LICENSES.md."""
    content = (REPO_ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")

    assert "Level 1 Software Bill of Materials (SBOM)" in content
    assert "Level 1 SBOM Invariant Cross-Reference Matrix" in content
    assert "INV-DET-01" in content
    assert "Unprivileged Non-Elevation (`RunAsInvoker`)" in content
    assert "Zero-Copyleft Isolation Guarantee" in content


def test_statutory_bgb_notice_in_readmes():
    """Verify German statutory limitation of liability pursuant to Section 521 BGB in both READMEs."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "§ 521 BGB" in en_content
    assert "§ 521 BGB" in de_content
    assert "Vorsatz und grobe Fahrlässigkeit" in en_content
    assert "Vorsatz und grobe Fahrlässigkeit" in de_content


def test_changelog_v132_pfad_b_entry():
    """Verify that CHANGELOG.md contains release 1.3.2 with Pfad B additions."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [1.3.2] - 2026-09-20" in content
    assert "Pfad B Discoverability, Visual Architecture & 18-Point Navigation Parity" in content
    assert "Level 1 Software Bill of Materials (SBOM)" in content
    assert "Target Personas & Discoverability" in content
    assert "Comparative Matrix & Model Invariants" in content


def test_ci_bytecode_compilation_gate():
    """Verify that CI workflow has an explicit bytecode compilation gate."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_path.exists(), "ci.yml must exist"
    content = ci_path.read_text(encoding="utf-8")

    assert "Bytecode compilation gate" in content
    assert "python -m compileall -q scripts tests" in content


def test_lifecycle_workflows_guardrails():
    """Verify that lifecycle workflows (stale, welcome) have concurrency and bounded timeouts."""
    stale_path = REPO_ROOT / ".github" / "workflows" / "stale.yml"
    welcome_path = REPO_ROOT / ".github" / "workflows" / "welcome.yml"
    assert stale_path.exists(), "stale.yml must exist"
    assert welcome_path.exists(), "welcome.yml must exist"

    stale_content = stale_path.read_text(encoding="utf-8")
    welcome_content = welcome_path.read_text(encoding="utf-8")

    assert "timeout-minutes: 10" in stale_content
    assert "cancel-in-progress: true" in stale_content
    assert "operations-per-run: 30" in stale_content

    assert "timeout-minutes: 5" in welcome_content
    assert "cancel-in-progress: true" in welcome_content


def test_pyproject_pytest_norecursedirs():
    """Verify that pyproject.toml defines pytest norecursedirs guardrails."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    norecurse = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("norecursedirs", [])
    assert ".git" in norecurse
    assert ".pytest_cache" in norecurse
    assert ".ruff_cache" in norecurse
    assert "data/raw" in norecurse
    assert "scripts" in norecurse


def test_extended_canonical_lock_defense():
    """Verify that .gitignore guards against canonical lock patterns."""
    gi_path = REPO_ROOT / ".gitignore"
    content = gi_path.read_text(encoding="utf-8")

    assert "LOCK.user.*" in content
    assert "LOCK.until.*" in content
    assert "LOCK.condition.*" in content


def test_changelog_unreleased_hygiene_entry():
    """Verify that CHANGELOG.md contains Unreleased Pfad A hygiene documentation while keeping v1.3.2."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [Unreleased]" in content
    assert "Technical Hygiene & Lifecycle Workflow Hardening" in content
    assert "Pfad A 2026-09-22" in content


def test_pep621_notice_url_and_saturated_keywords():
    """Verify PEP 621 project URLs contains Notice and keywords are saturated with 20 topics."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    urls = data.get("project", {}).get("urls", {})
    assert urls.get("Notice") == "https://github.com/research-line/crm-cosmology/blob/main/NOTICE"

    keywords = data.get("project", {}).get("keywords", [])
    assert len(keywords) == 20
    for kw in ["cosmology", "dark-energy", "mond", "mcmc", "planck-2018", "zero-egress", "horndeski", "sparc"]:
        assert kw in keywords, f"Missing expected keyword {kw}"


def test_notice_attribution_and_organization():
    """Verify that NOTICE file exists and declares Lukas Geiger, research-line, and open-bricks attribution."""
    notice_path = REPO_ROOT / "NOTICE"
    assert notice_path.exists(), "NOTICE must exist in repo root"
    content = notice_path.read_text(encoding="utf-8")

    assert "Lukas Geiger" in content
    assert "research-line" in content
    assert "open-bricks" in content
    assert "CC BY 4.0" in content


def test_gitignore_comprehensive_host_and_cache_defense():
    """Verify that .gitignore excludes laptop/Mac tokens, automation lock, and test caches."""
    gi_path = REPO_ROOT / ".gitignore"
    content = gi_path.read_text(encoding="utf-8")

    for pattern in ["*-LAPTOP*", "*-Mac Studio*", "*-MacBook*", "*-IDEAPAD*", ".automation-lock", ".pytest_temp/", ".hypothesis/"]:
        assert pattern in content, f"Missing pattern {pattern} in .gitignore"


def test_pyproject_extended_norecursedirs():
    """Verify that pyproject.toml norecursedirs includes .pytest_temp and .hypothesis."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    norecurse = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("norecursedirs", [])
    assert ".pytest_temp" in norecurse
    assert ".hypothesis" in norecurse


def test_third_party_licenses_audit_recency_and_notice():
    """Verify that THIRD_PARTY_LICENSES.md has recent audit timestamp and references NOTICE."""
    lic_path = REPO_ROOT / "THIRD_PARTY_LICENSES.md"
    content = lic_path.read_text(encoding="utf-8")

    assert ("Last updated: **2026-10-30**" in content or "Last updated: **2026-10-03**" in content or "Last updated: **2026-09-29**" in content or "Last updated: **2026-09-26**" in content or "Last updated: **2026-09-20**" in content)
    assert "[`NOTICE`](NOTICE)" in content or "NOTICE" in content


def test_changelog_unreleased_pfad_a_20260926():
    """Verify that CHANGELOG.md Unreleased section documents the 2026-09-26 Pfad A technical hygiene run."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [Unreleased]" in content
    assert "Pfad A 2026-09-26" in content
    assert "T-20260920-167562623" in content


def test_bilateral_sec_navigation_anchors():
    """Verify that both READMEs implement bilateral 18-point dual anchors (sec-01 to sec-18)."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    for i in range(1, 19):
        sec_tag = f"sec-{i:02d}"
        # Check anchor tag in section heading
        assert f'<a id="{sec_tag}"></a>' in en_content, f"Missing <a id=\"{sec_tag}\"></a> in README.md"
        assert f'<a id="{sec_tag}"></a>' in de_content, f"Missing <a id=\"{sec_tag}\"></a> in README_de.md"
        # Check nav table link
        assert f"[`#{sec_tag}`](#{sec_tag})" in en_content, f"Missing nav link [`#{sec_tag}`](#{sec_tag}) in README.md"
        assert f"[`#{sec_tag}`](#{sec_tag})" in de_content, f"Missing nav link [`#{sec_tag}`](#{sec_tag}) in README_de.md"


def test_ascii_four_view_topology_projection():
    """Verify that Section 05 in both READMEs includes the 4-View Architectural ASCII Topology."""
    en_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_content = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    # English README Four Views
    assert "VIEW 1: CLI HARNESSES & REPRODUCIBILITY CONTROLS" in en_content
    assert "VIEW 2: GEOMETRIC COSMOLOGY & BOLTZMANN INTEGRATION CORE" in en_content
    assert "VIEW 3: MCMC CHAINS, OBSERVATIONAL DATA & NUMERICAL SENSITIVITY" in en_content
    assert "VIEW 4: OPEN-SCIENCE LEDGER, PROOF GATES & CITATION ARCHIVE" in en_content

    # German README Four Views
    assert "SICHT 1: CLI-TREIBER & REPRODUZIERBARKEITS-STEUERUNG" in de_content
    assert "SICHT 2: GEOMETRISCHE KOSMOLOGIE & BOLTZMANN-INTEGRATIONSKERN" in de_content
    assert "SICHT 3: MCMC-KETTEN, BEOBACHTUNGSDATEN & NUMERISCHE SENSITIVITÄT" in de_content
    assert "SICHT 4: OPEN-SCIENCE-PROOF-LEDGER, GATES & ZITATIONSARCHIV" in de_content

    # Both must project the 10 invariants
    for inv in [
        "INV-DET-01", "INV-ZERO-02", "INV-USER-03", "INV-DATA-04", "INV-GATE-05",
        "INV-ARCH-06", "INV-PLAT-07", "INV-OPEN-08", "INV-LLM-09", "INV-SLA-10"
    ]:
        assert inv in en_content, f"Missing invariant {inv} in README.md"
        assert inv in de_content, f"Missing invariant {inv} in README_de.md"


def test_level1_sbom_plaintext_companion_contract():
    """Verify presence, format, and invariant adherence of THIRD_PARTY_LICENSES.txt companion."""
    sbom_txt_path = REPO_ROOT / "THIRD_PARTY_LICENSES.txt"
    assert sbom_txt_path.exists(), "THIRD_PARTY_LICENSES.txt must exist in repo root"
    content = sbom_txt_path.read_text(encoding="utf-8")

    assert "Third-Party Licenses & Software Inventory" in content
    assert "Level 1 SBOM" in content
    assert "INV-USER-03" in content
    assert "RunAsInvoker" in content
    assert "Zero-Copyleft Isolation" in content
    assert "Zero-Egress Offline Guarantee" in content
    for pkg in ["NumPy", "SciPy", "Matplotlib", "emcee", "CLASS / hi_class", "pytest", "ruff"]:
        assert pkg in content, f"Missing package {pkg} in THIRD_PARTY_LICENSES.txt"
    for inv in [
        "INV-DET-01", "INV-ZERO-02", "INV-USER-03", "INV-DATA-04", "INV-GATE-05",
        "INV-ARCH-06", "INV-PLAT-07", "INV-OPEN-08", "INV-LLM-09", "INV-SLA-10"
    ]:
        assert inv in content, f"Missing invariant {inv} in THIRD_PARTY_LICENSES.txt"
    assert "All 10 invariants: VERIFIED." in content


def test_pep621_extended_companion_urls():
    """Verify that PEP 621 project URLs declare Level 1 SBOM and plain-text license companion links."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = data.get("project", {}).get("urls", {})

    assert "Level 1 SBOM" in urls
    assert urls["Level 1 SBOM"] == "https://github.com/research-line/crm-cosmology/blob/main/THIRD_PARTY_LICENSES.md"
    assert "Third-Party Licenses (Text)" in urls
    assert urls["Third-Party Licenses (Text)"] == "https://github.com/research-line/crm-cosmology/blob/main/THIRD_PARTY_LICENSES.txt"
    assert "Plain-Text License" in urls
    assert urls["Plain-Text License"] == "https://github.com/research-line/crm-cosmology/blob/main/LICENSE"


def test_marketing_log_pfad_b_audit_20260929():
    """Verify that MARKETING-LOG.txt documents the Pfad B 2026-09-29 discoverability and visual architecture run."""
    log_path = REPO_ROOT / "MARKETING-LOG.txt"
    content = log_path.read_text(encoding="utf-8")

    assert "11. PFAD B DISCOVERABILITY, VISUAL ARCHITECTURE & LEVEL 1 SBOM PLAIN-TEXT COMPANION (Pfad B: 2026-09-29)" in content
    assert "T-20260920-167562623" in content
    assert "THIRD_PARTY_LICENSES.txt" in content
    assert "Four-View Architectural Topology" in content or "Four-View ASCII Topology" in content


def test_changelog_unreleased_pfad_b_20260929():
    """Verify that CHANGELOG.md Unreleased section documents the 2026-09-29 Pfad B discoverability run."""
    cl_path = REPO_ROOT / "CHANGELOG.md"
    content = cl_path.read_text(encoding="utf-8")

    assert "## [Unreleased]" in content
    assert "Pfad B Discoverability, Visual Architecture & Level 1 SBOM Plain-Text Companion (2026-09-29)" in content
    assert "T-20260920-167562623" in content


def test_contributing_bilingual_guidelines_and_invariants():
    """Verify that CONTRIBUTING.md exists with bilingual sections, 10 invariants, RunAsInvoker, Plan D, § 521 BGB, and 48h SLA."""
    contrib_path = REPO_ROOT / "CONTRIBUTING.md"
    assert contrib_path.exists(), "CONTRIBUTING.md must exist in repo root"
    content = contrib_path.read_text(encoding="utf-8")

    assert "# Contributing to crm-cosmology / Mitwirken an crm-cosmology" in content
    assert '<a id="english"></a>' in content
    assert '<a id="deutsch"></a>' in content
    assert "Plan D Local Development Workflow" in content
    assert "C:\\_Local_DEV\\repos\\crm-cosmology" in content
    assert "RunAsInvoker" in content
    assert "INV-USER-03" in content
    assert "T-20260920-167562623" in content
    assert "1.3.2" in content
    assert "§ 521 BGB" in content
    assert "48-Hour Security Response" in content or "48-Hour" in content or "48 hours" in content
    assert "open-science@research-line.org" in content

    # All 10 invariants must be present in CONTRIBUTING.md
    for inv in [
        "INV-DET-01", "INV-ZERO-02", "INV-USER-03", "INV-DATA-04", "INV-GATE-05",
        "INV-ARCH-06", "INV-PLAT-07", "INV-OPEN-08", "INV-LLM-09", "INV-SLA-10"
    ]:
        assert inv in content, f"Missing invariant {inv} in CONTRIBUTING.md"


def test_ci_lifecycle_workflows_and_labels_hygiene():
    """Verify presence and configuration of CI auto-assign, label-sync, and standard governance labels."""
    workflows_dir = REPO_ROOT / ".github" / "workflows"
    auto_assign = workflows_dir / "auto-assign.yml"
    label_sync = workflows_dir / "label-sync.yml"
    labels_file = REPO_ROOT / ".github" / "labels.yml"

    assert auto_assign.exists(), ".github/workflows/auto-assign.yml must exist"
    assert label_sync.exists(), ".github/workflows/label-sync.yml must exist"
    assert labels_file.exists(), ".github/labels.yml must exist"

    auto_content = auto_assign.read_text(encoding="utf-8")
    assert "actions/github-script@v7" in auto_content
    assert "timeout-minutes: 5" in auto_content
    assert "cancel-in-progress: true" in auto_content
    assert "pull_request_target" in auto_content

    sync_content = label_sync.read_text(encoding="utf-8")
    assert "EndBug/label-sync@v2" in sync_content
    assert "timeout-minutes: 5" in sync_content
    assert ".github/labels.yml" in sync_content

    labels_content = labels_file.read_text(encoding="utf-8")
    for lbl in ["bug", "enhancement", "good first issue", "help wanted", "documentation",
                "duplicate", "wontfix", "priority: high", "priority: low", "needs-triage", "stale"]:
        assert f"name: {lbl}" in labels_content or f"name: '{lbl}'" in labels_content, f"Missing label {lbl}"


def test_pep621_contributing_url_and_license_files():
    """Verify that pyproject.toml registers Contributing URL and includes CONTRIBUTING.md in license-files."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    license_files = data.get("project", {}).get("license-files", [])
    assert "CONTRIBUTING.md" in license_files
    assert "THIRD_PARTY_LICENSES.txt" in license_files

    urls = data.get("project", {}).get("urls", {})
    assert "Contributing" in urls
    assert urls["Contributing"] == "https://github.com/research-line/crm-cosmology/blob/main/CONTRIBUTING.md"

    addopts = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("addopts", "")
    assert "--basetemp=.pytest_temp" in addopts


def test_extended_lock_and_host_gitignore_defense():
    """Verify that .gitignore defends against host tokens, desktop artifacts, taskplans, and canonical locks."""
    gi_path = REPO_ROOT / ".gitignore"
    content = gi_path.read_text(encoding="utf-8")

    for pattern in [
        "*-ASUS-GEI.*", "*-IDEAPAD-GEI.*", "*-WORKSTATION-LG.*",
        "TASKPLAN_*.md", "*-TASKPLAN*", "Desktop.ini", "desktop.ini", "ehthumbs.db",
        "*.swo", "LOCK.dev.*", "LOCK.antigravity.*", "LOCK.bugsearch.*"
    ]:
        assert pattern in content, f"Missing pattern {pattern} in .gitignore"


def test_changelog_and_marketing_log_pfad_a_recency_20261003():
    """Verify that CHANGELOG.md and MARKETING-LOG.txt record the 2026-10-03 Pfad A repository hygiene run."""
    cl_content = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [Unreleased]" in cl_content
    assert "Pfad A: 2026-10-03" in cl_content
    assert "T-20260920-167562623" in cl_content

    ml_content = (REPO_ROOT / "MARKETING-LOG.txt").read_text(encoding="utf-8")
    assert "12. REPOSITORY HYGIENE, CI WORKFLOWS, CONTRIBUTING GUIDELINES & CONTRACT SUITE (Pfad A: 2026-10-03)" in ml_content
    assert "T-20260920-167562623" in ml_content
    assert "CONTRIBUTING.md" in ml_content

def test_changelog_and_marketing_log_pfad_b_recency_20261030():
    """Verify that CHANGELOG.md and MARKETING-LOG.txt record the 2026-10-30 Pfad B discoverability run."""
    cl_content = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [Unreleased]" in cl_content
    assert "Pfad B: 2026-10-30" in cl_content
    assert "T-20260920-167562623" in cl_content

    ml_content = (REPO_ROOT / "MARKETING-LOG.txt").read_text(encoding="utf-8")
    assert "13. PFAD B DISCOVERABILITY, VISUAL ARCHITECTURE & LLM PARITY AUDIT (Pfad B: 2026-10-30)" in ml_content
    assert "T-20260920-167562623" in ml_content

    # Check sequence diagram boundary notes parity in READMEs
    en_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    de_readme = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")
    assert "INV-ZERO-02" in en_readme
    assert "INV-ZERO-02" in de_readme
    assert "INV-USER-03" in en_readme
    assert "INV-USER-03" in de_readme
    assert "Verified-2026--10--30" in en_readme
    assert "Verified-2026--10--30" in de_readme

def test_pyproject_pep639_packaging_contract():
    """Verify PEP 639 license standardization, build backend requirements, and package discovery."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    project = data["project"]
    # PEP 639 packaging contract: SPDX license string
    assert project.get("license") == "CC-BY-4.0"
    assert "setuptools>=77" in data["build-system"]["requires"]

    # Obsolete classifier removed per PEP 639
    classifiers = project.get("classifiers", [])
    assert not any(c.startswith("License ::") for c in classifiers)

    # Package discovery configured for flat layout
    setuptools_find = data.get("tool", {}).get("setuptools", {}).get("packages", {}).get("find", {})
    assert setuptools_find.get("where") == ["."]
    assert setuptools_find.get("include") == ["scripts*"]


def test_changelog_unreleased_pfad_a_20261101():
    """Verify that CHANGELOG.md records the 2026-11-01 Pfad A technical hygiene run."""
    cl_content = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [Unreleased]" in cl_content
    assert "Pfad A: 2026-11-01" in cl_content
    assert "T-20260920-167562623" in cl_content
    assert "PEP 639" in cl_content

def test_preprint_and_software_versions_are_distinct():
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["version"] == "1.3.2"
    assert project["urls"]["Zenodo DOI"] == "https://doi.org/10.5281/zenodo.21946248"
    citation = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert "doi: 10.5281/zenodo.21946248" in citation
    assert 'version: "8.4"' in citation
    for name in ("README.md", "README_de.md", "llms.txt"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "v1.3.2" in text
        for version, number in (("8.4", 21946248), ("4.4", 21318729), ("1.2", 21849066), ("1.1", 21874366)):
            assert any(f"v{version}" in line and f"doi.org/10.5281/zenodo.{number}" in line for line in text.splitlines())


def test_documented_data_access_and_bilingual_pdf_ci():
    for name in ("README.md", "README_de.md", "llms.txt", "SECURITY.md",
                 "THIRD_PARTY_LICENSES.md", "THIRD_PARTY_LICENSES.txt"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "Planck" in text and "Pantheon+" in text
        assert "100% offline" not in text.lower()
        assert "100% locally and offline" not in text.lower()
        assert "100% lokal und offline" not in text.lower()
    workflow = (REPO_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "pypdf>=6.0" in workflow
