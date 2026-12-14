# Paper V, Fassung 4.5

[Deutsche PDF](Paper5_DE.pdf) · [Deutsche Quelle](Paper5_DE.tex) · [English guide](CRM5_45.md) · [Versionsgeschichte von Paper V](https://doi.org/10.5281/zenodo.19036188)

**Das Sättigungstheorem.** Eine Sättigungskurve allein bestimmt das mikroskopische Gesetz nicht. Das zeigt eine eingeschränkte Familie verlustfreier Zweitore. Verbindet man zwei dieser Systeme, lässt sich die neue vorzeichenbehaftete Amplitude aus den beiden Eingangsamplituden berechnen. Beim Übergang zu Intensitäten gehen die Vorzeichen verloren. Dasselbe Paar von Intensitäten kann dann verschiedene Ergebnisse liefern. Abschnitt II formuliert das genaue Kriterium. Es berücksichtigt auch den Fall, dass die Verknüpfung je nach Wahl der Vertreter zulässig oder unzulässig ist.

Die deutsche und die [englische Einzelausgabe](Paper5_EN.pdf) bilden den Dateisatz für 4.5. Die frühere kombinierte PDF in diesem Verzeichnis gehört zu einer älteren Fassung. Die Versionszählung dieses Artikels ist unabhängig vom Softwarestand und von [Paper I–IV in Fassung 8.5](https://doi.org/10.5281/zenodo.25166700).

## Was sich geändert hat

| Abschnitte | Ergebnis | Geltungsbereich |
|---|---|---|
| II–IV | Eine skalare Verknüpfung verlangt eindeutige projizierte Ergebnisse. Für die exakte Übertragung muss auch die Zulässigkeit eindeutig sein. Unter den Gruppenannahmen für vorzeichenbehaftete Werte ist die glatte Fortsetzung auf dem positiven Quadrat äquivalent zu einer einfachen Nullstelle des Generators bei 1. | Der Generator ist bis zu beiden Endpunkten glatt. An den Ecken mit entgegengesetzten Vorzeichen gibt es keine stetige Fortsetzung. |
| V–VI | Für einen festen Quotienten gelten unter den angegebenen Voraussetzungen die scharfen Schranken $E_b \le D \le 3E_b$ für die gleichmäßigen logarithmischen Fehler. | Übereinstimmung auf einem inneren Quadrat lässt beliebig große globale Fehler zu. |
| VII–VIII | Die Arbeit untersucht Übergangsraten eines Zweizustandssystems, Vergröberung, statische Feldprofile und mögliche Messgrößen der Gravitation getrennt. | Gleiche Kurven liefern weder die mikroskopische Verknüpfung noch einen Beleg für die Vollständigkeit bei hohen Energien. |
| IX | Die thermische Uhr, der Logarithmus des Skalenfaktors und der Skalenfaktor selbst werden unterschieden. Für die verschobene Dichte in Paper I gilt eine andere Differentialgleichung als für die vorzeichenbehaftete Antwort. | Das Vorzeichen von $1+w_X$ setzt eine positive, separat erhaltene Restdichte im angegebenen Hintergrund voraus. |
| X–XI | Zwei exakt kalibrierte Expansionswerte bestimmen in jeder betrachteten Familie höchstens ein zulässiges Parameterpaar. Ein dritter Wert kann die Familien unterscheiden. | Die Eingaben sind synthetisch und exakt. Ein Beobachtungstest bräuchte eine unabhängige Kalibrierung und die Fortpflanzung der Unsicherheiten. |

Die Beispiele und Prüfungen unter `research/crm-v` und `results/paper5` dokumentieren ältere Arbeiten. Insbesondere veranschaulicht eine geodätische Lorentztransformation ein mathematisches Verknüpfungsgesetz. Eine Herleitung aus einem Selberg-Spektrum folgt daraus nicht. Die aktuelle Fassung zieht aus den Schwellenwerten anderer Modelle keinen Beobachtungsschluss.

## Rechnungen wiederholen

Der Referenzlauf verwendete Python 3.12.13, SymPy 1.14.0, mpmath 1.3.0 und python-flint 0.8.0. Die folgenden Befehle sind für eine eigene Python-Umgebung im Stammverzeichnis der hier vorliegenden Repository-Fassung bestimmt.

```sh
python -m pip install sympy==1.14.0 mpmath==1.3.0 python-flint==0.8.0
python scripts/validation/crm5/reproduce.py
```

Das [Startprogramm](../../scripts/validation/crm5/reproduce.py) kopiert für den vollständigen Lauf sechs kleine Programme in einen temporären Ordner. Der Standardlauf verwendet davon die ersten vier und benötigt weder Datendateien noch eine Netzverbindung. Mit `--out checks45` lassen sich die JSON-Ergebnisse in einem neuen Verzeichnis sichern. Die Python-Prüfanweisungen müssen aktiv bleiben.

| Rechnung | Erwartete Prüfung |
|---|---|
| [Symbolik und Grenzwerte](../../scripts/validation/crm5/saturation_checks.py) | 26 symbolische Identitäten, vier Parameterwahlen mit je 49 Paaren zur unteren Schranke und zwei Beispiele, die den oberen Faktor 3 erreichen |
| [Profilumkehr](../../scripts/validation/crm5/calibrated_switches.py) | 72 synthetische Rückrechnungen mit 112 Dezimalstellen. Für 39 Wertepaare gibt es auch im jeweils anderen Profil eine Lösung. Dieser Anteil hängt vom gewählten Gitter ab. |
| [Intervalleinschließungen](../../scripts/validation/crm5/common_pair.py) | Zwölf Prüfungen mit 420 Bit Arbeitsgenauigkeit, darunter der Vorzeichenwechsel für eine Nullstelle im Intervall (2,0588 bis 2,0589) |
| [Koordinaten der Abbildungen](../../scripts/validation/crm5/saturation_coords.py) | Vergleich aller drei gezeichneten Kurven mit den TikZ-Koordinaten beider Quellen |

Im gemeinsamen Beispiel gelten $m=0{,}31$, $r=0$, $k=4$ und $a_c=0{,}45$. Zur Kalibrierung dienen die Rotverschiebungen 0,4 und 1. Bei $z=0{,}72$ ergibt sich für $H/H_0$ rund 1,445757 beim CRM-Profil und 1,447970 bei der durch QCD motivierten exponentiellen Aktivierung. Der relative Abstand liegt bei etwa 0,153 %. Aus diesem Vergleich zweier synthetischer Funktionen folgt weder eine Signifikanz noch eine geforderte Instrumentengenauigkeit.

### Optionale thermische Tabellen

```sh
python -m pip install PyMuPDF==1.26.5
python scripts/validation/crm5/reproduce.py --thermal --out checks45thermal
```

Die [Datenvorbereitung](../../scripts/validation/crm5/fetch_thermal.py) prüft die SHA-256-Werte des [Quellarchivs von Saikawa und Shirai](https://arxiv.org/src/1803.01038v2), der benannten Tabelle und der [HotQCD-Veröffentlichung](https://arxiv.org/pdf/1407.6387v2#page=10). Für einen Lauf ohne Netz werden das Originalarchiv und die PDF als `1803.01038v2.tar.gz` und `hot_1407.6387.pdf` in einem gemeinsamen Ordner benötigt. Dazu dient die Option `--offline VERZEICHNIS` anstelle von `--thermal`. Das Programm liest die Tabelle direkt aus dem Archiv. Die Eingaben sind im Repository nicht enthalten.

Die [Rechnung zu den Uhren](../../scripts/validation/crm5/entropy_clock.py) liest 10.000 Zeilen der Entropietabelle und 35 Zeilen der QCD-Tabelle. Für einen einzelnen Gleichgewichtssektor mit verschwindenden chemischen Potentialen und erhaltener mitbewegter Entropie ist die logarithmische Uhrensteigung gleich $3c_s^2$. Die Zentralwerte für den QCD-Sektor ergeben bei 145 und 150 MeV jeweils 0,432. Die vollständige Standardmodelltabelle beschreibt ein anderes Gemisch. Von 264 benachbarten Paaren zwischen 100 und 400 MeV ergibt das Paar über den Verfahrenswechsel bei 120 MeV die kleinste Steigung von rund 0,492. Bei vier Gitterschritten Abstand verbleiben 261 Paare mit einem Minimum von etwa 0,633. Diese diskreten Tabellenprüfungen begründen weder ein physikalisches Minimum noch eine Vorhersage für die Vakuumenergie im späten Universum.

## Kontinuität der Tests

In neun Testdateien wurden elf Textprüfungen an diese Ausgabe angepasst. Die früheren Prüfungen suchten Passagen über glatte Verformungen und Beispiele aus Streutheorie, Defektfusion, Renormierungsgruppe und Geometrie. Die aktuellen Prüfungen erfassen die skalare Reduktion, den Unterschied zwischen Amplituden und Intensitäten, den multiplikativen Quotienten und seinen additiven Logarithmus, die Regularität des Gesetzes, Gegenbeispiele und die Voraussetzungen einer physikalischen Deutung. Das Selberg-Beispiel bleibt ein historischer Kontrollfall. Die bisherigen Rechentests, Notizen und maschinenlesbaren Ergebnisse bleiben unverändert. Neue Tests vergleichen auch alle 50 abgesetzten Formelblöcke beider Sprachfassungen und prüfen das Gesetz, seine Fehlerschranke und den Wechsel der Uhr.

## Satz und Reichweite der Prüfungen

Vorausgesetzt sind pdfLaTeX mit REVTeX 4.2, Latin Modern, deutscher und englischer Babel-Unterstützung, TikZ und den weiteren Paketen der Präambel. Im Verzeichnis `papers/extensions` wird `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error Paper5_EN.tex` dreimal ausgeführt, anschließend ebenso für `Paper5_DE.tex`. Die Referenzausgaben enthalten 13 und 14 Seiten, jeweils fünf Tabellen, zwei Abbildungen und 23 Literaturangaben. Zeitstempel, Schriften und TeX-Versionen können die Bytes eines neuen Satzlaufs verändern. Die [Repository-Tests](../../tests/test_crm5_revision.py) vergleichen die mitgelieferten Dateien mit dem Prüfverzeichnis der Fassung. Die analytischen Argumente stehen im Artikel. Rechenproben und Softwaretests können die physikalischen Voraussetzungen nicht belegen.
