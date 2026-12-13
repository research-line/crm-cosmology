# CRM I–IV, Ausgabe 8.5 nachrechnen

[English](README.md) · [Manuskripte](../../../papers/) · [Prüfsummen der Ausgabe](papers.json) · [Zielwerte](reference.json)

Prüfe zuerst die vorgegebenen Parameterpunkte. So lassen sich Fehler der Distanzrechnung von Änderungen bei der Anpassung unterscheiden. Die längeren Läufe prüfen, wie sich Parametergrenzen, Startwerte und Datenauswahl auswirken. Die Beispiele verwenden eine POSIX-Shell und CPython 3.12. Die numerischen Verfahren wurden auf Apple Silicon getestet.

## 1. Eine frische Arbeitskopie anlegen

Beginne im Stamm eines vollständigen Klons dieser Ausgabe. Verwende LF-Zeilenenden und behalte die Shell geöffnet. Der separate historische Klon fixiert das ursprüngliche Verfahren in `scripts/paper3/cfm_enhanced_analysis.py` samt Zeilenenden. Die korrigierten Skripte kopierst du aus diesem Verzeichnis. Sie lesen und schreiben im aktuellen Ordner. Jeder Durchlauf braucht einen frischen Ausgabeordner. Die Prüfungen setzen aktive Zusicherungen voraus. Verwende daher kein `python -O`.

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

## 2. Daten und Schnellprüfung

Beschaffe die in [data_sources.json](data_sources.json) aufgeführten Dateien separat. Speichere sie unter den dort genannten lokalen Namen unverändert in `run`. Das Verzeichnis enthält die URLs und SHA-256-Prüfsummen. Die Analyse liest lokale Dateien. Die Bedingungen der jeweiligen Quellen gelten weiter. Für `mgs85.txt` übernimm ausschließlich die unveränderte Datei `chid_MGSconsensus.dat` aus dem angegebenen arXiv-Quellarchiv. Das SPARC-ZIP bleibt gepackt.

| Gruppe | Eingabe | Verwendung |
|---|---|---|
| `distances` | Je zwei Dateien von Pantheon+ und DESI DR2 | 1.701 Lichtkurven, nach `zHD > 0.01` noch 1.590. Dreizehn korrelierte BAO-Werte |
| `mgs` | Tabelliertes Profil von SDSS-MGS | Beitrag bei z = 0,15 |
| `sparc` | Rotmod-Archiv und zwei Tabellen | SPARC-Daten für 175 Galaxien |
| `cmb` | Drei ungruppierte Planck-Spektren R3.01 | Diagonale Diagnose für TT, TE und EE bei hohen Multipolen |

```sh
python quick_check.py distances mgs
python quick_check.py
```

Der erste Befehl prüft die Eingaben. Der zweite braucht beide Gruppen und sollte mit `FIXED_POINTS_OK` enden. Er berechnet 16 Distanzwerte mit einer separaten Gauß-Legendre-Quadratur, wiederholt 36 Auswertungen komprimierter Daten mit derselben Modellfunktion und prüft die Skalarfeldgrenzen. Die Rechnung passt einen gemeinsamen Helligkeitsnullpunkt und im gemeinsamen Fit eine freie BAO-Skala an. Im Integral steht `zHD`, im Vorfaktor der Leuchtkraftentfernung `1 + zHEL`. Nach Prüfung der geringen Asymmetrie wird die vollständige statistische und systematische Kovarianz symmetrisiert. Für die historische Rekonstruktion dienen auch die Referenztabellen [ohne](joint_bao_full.json) und [mit Unterdrückung](joint_bao_suppr.json).

## 3. Die Distanzdaten neu anpassen

```sh
python fetch_sn.py
python fit.py
python verify.py
python joint.py
python verify_sn.py
python paper2.py
python stretch.py
```

Mit der korrigierten Integration ergibt sich bei den Supernovae ein χ² von rund 1402,919 für flaches ΛCDM und 1399,134 für CRM I. Die Steilheit erreicht die gesetzte Obergrenze von 50. Die übliche AIC-Strafe ergibt für CRM I ΔAIC ≈ +0,21. Zusammen mit DESI sind es 1416,139 und 1410,065 bei ΔAIC ≈ −2,07. Beachte die Grenzen der jeweiligen Rechnung. Für den explorativen Mischansatz weiter unten ist der Parameterbereich enger. Ein kleineres χ² in den angepassten Daten allein belegt noch keine bessere Vorhersage.

### Veränderlicher Exponent und komprimierte Größen des frühen Universums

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

Mit `old` prüfst du die frühere Näherung und mit `tab_corr` die korrigierte tabellierte Variante. Die Kombinationen `ee`, `ep`, `pe`, `pp` variieren die Konventionen für die baryonische Last und den Verschiebungsparameter. Ordne H₀ in km s⁻¹ Mpc⁻¹ und den Schallhorizont zur Widerstandsepoche in Mpc immer derselben Variante zu. Beim historischen Vergleich von acht gegen zwei Parameter betragen die nominalen Differenzen +1,71 im AIC und +33,98 im BIC. Die Kompression ersetzt keine volle Likelihood des frühen Universums.

### Skalarfeldrekonstruktion und Ströme

```sh
python formen.py ../crm_base_lf
python skalar85.py
python skalar85check.py
python brown85.py
python gravity85.py
python r3test85.py
```

Diese Rechnungen prüfen Formeln, Identitäten zum Energie-Impuls-Tensor, vorgegebene Expansionsverläufe und einzelne Beispiele. Für den gemeinsamen Zielverlauf beträgt die kanonische Staubgrenze etwa 0,27328. Das Argument zur gleichmäßigen Approximation steht in Paper III. Es gilt für einen festen kontinuierlichen Verlauf auf dem angegebenen Intervall.

## 4. Stichproben, Vorhersagen und der QCD-inspirierte Test

Führe diese Abschnitte nach den Distanzfits aus. Sie brauchen erheblich mehr Zeit und Arbeitsspeicher. Verwende die vorgegebenen Startwerte der Zufallsfolgen und einen BLAS-Thread je Prozess. Die JSON-Dateien enthalten Einstellungen, Parameterbereiche und Ergebnisse. Vergleiche die Zielfunktionswerte und die numerischen Diagnosen. Zeitstempel, Laufzeiten und einzelne angepasste Koordinaten können abweichen.

```sh
python posterior_x.py I
python posterior_x.py II
for m in I II fixed; do python sobol.py "$m"; done
```

Der nächste Block wiederholt die frühere Aufteilung der Zeilen, gruppiert Mehrfachbeobachtungen derselben Supernova und trennt davon einen nach Rotverschiebung geordneten Belastungstest. Die volle Kovarianz bleibt fest. Bei der gruppierten Vorhersage gehen die Residuen der Trainingsdaten in die bedingte Verteilung des Prüfblocks ein. Die Sensitivitätsläufe verwenden lineare oder logarithmische Parametermaße. Vergleiche jeweils Läufe mit übereinstimmenden Messgrößen, Auswahlregeln und Priorannahmen.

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

Es folgen zusätzliche Kontrollen für den Nullpunkt, die freie und die festgelegte Potenz aus Paper II sowie zwei Parameterbereiche für CPL.

```sh
python cv_pred.py ../crm_base_lf 15
python cv_offset.py ../crm_base_lf 15
for m in C C_beta3; do python cv_ii.py ../crm_base_lf "$m" 17; done
for m in CPL_DESI CPL_BOX; do python cv_cpl.py ../crm_base_lf "$m" 17; done
```

### CRQCM und die Kontrolle mit einer Konstante

Die nächsten Befehle brauchen `cv_v3.json`, `mar_LCDM.json` und `cv_vier_CRM_I_17.json` aus der vorigen Rechnung. Berechne insbesondere die bedingten Vorhersagen für CRM I vor dem Aufruf von `verify_crq.py`. Die Optionen `carbon` und `carbon_end` binden Zentrum und Breite des Übergangs über `q = 1 − t` und `d = 1/(2k)`. Bei der Konstantenkontrolle `eg` wird der direkt addierte CRM-Term auf eins gesetzt. Der H-abhängige Term behält ein unabhängiges Zentrum und eine eigene Breite.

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

Die Referenzwerte von χ² betragen 1406,201 für sechs Formparameter und 1406,491 für vier in der Konstantenkontrolle. Die Differenz beträgt rund 0,29. Der angepasste Anteil der Mischung verschiebt sich von etwa 0,24 auf 0,89, wenn die Steilheitsgrenze von 12 auf 50 steigt. Weder der Anteil noch der Anpassungsgewinn identifizieren einen mikroskopischen QCD-Mechanismus. Die Likelihood-Mittelwerte integrieren über die angegebenen Bereiche und verwenden die explizite EXP-Konvention für die Breite.

## 5. SPARC-Vergleiche

Dieser Zweig benötigt nur die SPARC-Gruppe und die erste Python-Umgebung. Vergleiche die Gütemaße bei verschiedenen stellaren Masse-Leuchtkraft-Verhältnissen stets an denselben Radien. Die Einheit der angepassten Beschleunigung ist 10⁻¹⁰ m s⁻². Die gemeinsame Stichprobe enthält 171 Galaxien mit 3.365 Radien, die Qualitätsauswahl 140 mit 2.684. In den 933 Rechnungen mit jeweils einer ausgelassenen Galaxie werden deren stellare Normierungen weiterhin angepasst. Die Auswertung vernachlässigt radiale Kovarianzen.

```sh
python quick_check.py sparc
python sparc85replayb.py
python sparc85fit.py
python sparc85checks.py
python sparc85loo.py
python sparc85masks.py
```

## 6. Optionaler CMB-Löser mit nativer Übersetzung

Verwende eine separate Umgebung mit `make`, Git, einer C/C++-Werkzeugkette und den Python-Entwicklungsdateien. Die Anleitung setzt eine POSIX-Plattform mit `.so`-Erweiterungsmodulen und ein frisches Arbeitsverzeichnis wie in Schritt 1 voraus. Prüfe vor dem Bau die externe Quelle und ihre Lizenz. `prepare_solver.py` verwendet eine neue Kopie von hi_class beim Stand `50f447c4085f90f220c84e5a257bf57f9eb631ca`, wendet den historischen CRM-Patch an, kontrolliert die geänderten Dateien und ersetzt für den Bau zwei Importe durch solche aus setuptools. Die ursprünglichen Quellverzeichnisse bleiben unverändert.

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

Der ausgegebene Modulpfad muss unter `cfm85_base/python` liegen. Das historische Ersatzmodell erzwingt eine quasistatische Behandlung. Von 42 Gitterläufen ergaben im Referenzlauf 37 verwertbare Werte. Fehlversuche und Zeitüberschreitungen bleiben fehlende Werte. Der kinetische Vergleich ergab sieben vollständig dynamische Ergebnisse und sechs auswertbare Paare. Für die fünf aufwendigen automatischen Läufe ohne Änderung der Kinetizität rufe vor dem Deaktivieren der Umgebung `python cs85auto.py` mit ausgewähltem Basismodul auf. Die Referenzläufe erreichten jeweils die Zeitgrenze von 155 Sekunden. Vergleiche nur erfolgreiche Fälle. Die diagonale Statistik über 6.405 Punkte lässt die Kovarianz der Multipole und die Modellierung von Störgrößen aus. Sie trägt keinen Nachweis.

Gib bei der Weitergabe einer Rechnung [Paper-DOI und PDF-Prüfsummen](papers.json), den Software-Commit, die Prüfsummen der Eingaben, die Parametergrenzen und die numerische Umgebung an. Bewahre fremde Daten, übersetzte Programme und erzeugte Ausgaben außerhalb des Klons auf.
