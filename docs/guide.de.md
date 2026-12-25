# Mit dem Ahnenhelfer forschen

[English](guide.md) · **Deutsch** · [Zurück zur README](../README.de.md)

Dieser Leitfaden beschreibt die lokale Version. In der [Chat-Fassung](../ancestor-helper/references/try-it.de.md) kannst du die Suchmethode ohne dauerhaftes Forschungsbuch ausprobieren.

## Wie beginne ich?

Wähle **Standard**, wenn der Assistent nur eindeutig erlaubte Zugänge nutzen soll. Er verfolgt gute und unsichere Hinweise, bittet dich bei Bedarf um einzelne Handgriffe und schlägt eine Anfrage an ein Amt erst vor, wenn andere Wege ausgeschöpft sind. Eine Runde dauert 15 Minuten, ohne Seitenkontingent und in menschlichem Lesetempo. Der Standard erteilt keine weiteren Archivfreigaben.

Mit **eigenen Einstellungen** bestimmst du Suchumfang, Quellenfreigaben, Stärke der Hinweise und deinen eigenen Aufwand. Du kannst zum Beispiel die Suche auf die Eltern begrenzen und Anfragen ausschließen. Der Assistent fragt fehlende Entscheidungen vor dem Start ab.

## Wie läuft die Suche ab?

1. **Bekanntes festhalten.** Namen, Daten, Orte, Familienerzählungen und die Forschungsfrage.
2. **Passende Quellen finden.** Historische Grenzen, Namensvarianten, Sprachen, Geschwister und andere Verwandte berücksichtigen.
3. **Prüfen, was der Eintrag tatsächlich belegt.** Unabhängige Merkmale vergleichen und Widersprüche festhalten.
4. **Arbeit dokumentieren.** Treffer, ergebnislose Suchen, unlesbare Seiten, fehlende Bände, Belege und nächste Schritte festhalten.

Die KI recherchiert und interpretiert die Unterlagen. Das lokale Python-Skript speichert Daten, prüft Regeln und unterstützt die Bewertung. Es ersetzt keinen professionellen Genealogen und garantiert nicht, dass benötigte Archivunterlagen verfügbar sind.

## Funktionen

| Bereich | Was der Helfer unterstützt |
| --- | --- |
| Quellensuche | Archive, Register, Zeitungen, Ortschroniken und Zweitschriften |
| Namen und Orte | Historische Ortsnamen, mehrsprachige Einträge und Schreibvarianten |
| Forschungsbuch | Personen, Beziehungen, Fragen, Quellen, ergebnislose Suchen und Hypothesen |
| Warnung vor Wiederholungen | Warnt vor dem Lesen, wenn Bilder eines Films oder Bandes schon gelesen sind, auch zu einer anderen Frage, und nennt die damals gesuchten Familiennamen. Für einen zweiten Blick genügt ein Grund |
| Belegbewertung | Originale, dokumentierte Registerindizes/Transkriptionen, kopierte Stammbäume und unklare Hinweise unterscheiden |
| Veröffentlichungsprüfung | Unbelegte Angaben, klare zeitliche Widersprüche und unsichere Lesungen erkennen |
| Vorhandene Stammbäume | GEDCOM-Vorschau und Import, auch mit Heiraten. Verschiedene Personen getrennt halten |
| Ahnenliste | Nummerierte Vorfahren mit gestützten und erschlossenen Verbindungen sowie offenen Enden |
| Schwache Stellen | Unbelegte Verbindungen, sortiert nach der Zahl der Vorfahren dahinter |
| Weniger Rückfragen | Alle fehlenden Zustimmungen einmal vor dem Start. Ein Ja kann für mehrere oder alle unklaren Archive gelten |
| Mehrere Hilfsagenten | Jeder arbeitet in einer Kopie des Forschungsbuchs, `merge` führt alles ohne Überschreiben zusammen und zeigt, was zu prüfen ist und welche Bilder doppelt gelesen wurden |
| Deine Daten | Lokales SQLite-Forschungsbuch, Backups, CSV-Export, HTML-Übersicht und GEDCOM-Export für andere Stammbaumprogramme (nur gestützte Einträge oder alles mit markierten Hinweisen) |

## Belege und verantwortungsvolle Forschung

| Fund | Wie er eingeordnet wird |
| --- | --- |
| Originaleintrag | Stärkster Beleg, wenn gelesen, zitiert und eine Kopie gesichert wurde, soweit erlaubt |
| Konkreter Registerindex oder Transkription | Dokumentierte Information aus zweiter Hand. Entsprechend kennzeichnen und Original suchen |
| Kopierter Stammbaum, Bandsignatur oder unbekannter Index | Hinweis, der weitere Belege braucht |
| Familienerzählung | Festhalten, von wem sie stammt. Vom Archivbeleg unterscheiden |
| Widerspruch oder unsichere Beziehung | Im Forschungsbuch behalten. Vor Veröffentlichung klären |

Ein Eintrag zu einer Person belegt nicht automatisch alle ihre Angaben. Prüfe die konkrete Beziehung, das Datum oder den Ort vor der Veröffentlichung. Zeitprüfungen erkennen klare Widersprüche in eindeutig angegebenen Jahren, etwa eine Mutter, die vor der Geburt starb. Andere Fehler können unentdeckt bleiben.

## Was wurde schon geprüft?

Der Assistent kann anhand von Band, Bildbereich und Familiennamen prüfen, ob du dieselben Seiten schon einmal gelesen hast. Eine Warnung kann auch zu einer anderen Forschungsfrage erscheinen. Für einen zweiten Blick kann der Assistent den Grund angeben, etwa eine neue Schreibweise des Namens.

## Welche Quellen darf die KI lesen?

Die [Quellenübersicht](../ancestor-helper/references/sources.de.md) erklärt, wie der Assistent die Zugangsregeln einordnet. Ein Eintrag im [Katalog](../ancestor-helper/references/sources.json) bedeutet noch keinen integrierten Zugriff. Beim US National Archives Catalog etwa verweist der Helfer auf die Website.

- Wenn ein Archiv automatisches Lesen weder ausdrücklich erlaubt noch verbietet, fragt der Assistent vorab nach deiner Zustimmung. Du kannst für mehrere solcher Archive zusammen entscheiden.
- Verbietet eine Seite automatisierte Zugriffe, sieht die Standardeinstellung vorbereitete Links für dich vor. Die lokale Einstellung für Ausnahmen pro Website ändert die Bedingungen des Anbieters nicht. Beachte Sperren, Anmeldepflichten und Zugriffslimits. Passwörter und Captchas bleiben bei dir.
- Die lokale Regelprüfung erfasst nur Vorgänge, die über das Skript laufen. Prüfe bei Zweifeln die Originalquelle und ihre Bedingungen.

## Welche Angaben bleiben geschützt?

Ohne ausreichende Daten gilt eine Person als möglicherweise lebend. Das Alter eines Elternteils allein hebt den Schutz eines Kindes nicht auf. Ein belegtes Ereignis wie die Heirat eines Kindes im Jahr 1858 kann dagegen etwas über das Alter **der Eltern** aussagen. Die Schlussfolgerung bleibt als solche gekennzeichnet.

Du entscheidest über die Forschung zu möglicherweise lebenden Personen in zulässigen genealogischen Quellen. Der Assistent sucht keine aktuellen Adressen, Kontaktdaten oder sozialen Profile. Das Forschungsbuch liegt in deinem lokalen Ordner. Dein KI-Anbieter kann übermittelte Inhalte verarbeiten. Schicke keine Ausweise oder Bankunterlagen.

## Wie sichere ich das Forschungsbuch?

Die lokale Datenbanksicherung enthält die Belegdateien aus `evidence/` nicht. Sichere diesen Ordner mit. Für eine Zweitsicherung wählst du einen vorhandenen Ordner außerhalb des Forschungsordners. Bitte den Assistenten, ihn als Zweitziel einzurichten und eine Sicherung auszuführen.

Unter `ancestor-helper-backup/` erhält jedes Buch einen eigenen Unterordner für Tageskopien der Datenbank und Belegdateien. Der Helfer meldet ihn als `second_folder`. Bei einem Wechsel des Buchpfads beginnt ein neuer Sicherungsordner. Bewahre frühere Kopien auf. Ist das Zweitziel nicht angeschlossen, bleibt die lokale Kopie erhalten und der Helfer meldet `SECOND_MISSING`. Verwende für Kopien am gleichen Pfad auf verschiedenen Rechnern getrennte Zweitziele. Bei `SECOND_NEEDS_UPDATE` liegt die lokale Sicherung vor. Mach das Buch für die Aktualisierung beschreibbar und wiederhole die Sicherung.

## Familienforschung weltweit

Die Methode beginnt mit dem Ort, dem Jahr, der damaligen Zuständigkeit und der Frage, wer dort Unterlagen geführt hat. Quellen unterscheiden sich erheblich zwischen Ländern und Gemeinschaften.

| Region | Typische Ausgangspunkte |
| --- | --- |
| Deutschland, Österreich, Schweiz | Kirchenbücher, Standesamt, Familienregister, alte Schriften |
| Mittel- und Osteuropa | Mehrsprachige Kirchenbücher, Grenzänderungen, Umsiedlungsakten |
| Südeuropa | Standes- und Kirchenregister, regionale Namensregeln |
| Nordeuropa | Kirchenbücher, Haushaltslisten, Patronyme |
| Großbritannien, Irland, Nordamerika, Australien | Volkszählungen, Kirchenbücher, Testamente, Einwanderungsakten |
| Lateinamerika | Kirchen- und Standesregister, Migration und Familienbücher |
| Weitere Regionen und Gemeinschaften | Sippenbücher, mündliche Überlieferung und regional relevante Unterlagen |

Die Methode ist international. In der Praxis wurde sie bisher vorwiegend an europäischen Familien erprobt. Unterlagen können offline, privat, nicht verfügbar oder unvollständig sein.

## Projektstruktur

| Pfad | Zweck |
| --- | --- |
| [Skill-Anweisungen](../ancestor-helper/references/skill.de.md) | Deutsche Übersicht der Anweisungen für die KI mit Link zum technischen Original |
| [`ancestor-helper/scripts/helper.py`](../ancestor-helper/scripts/helper.py) | Lokales Forschungsbuch und Regelprüfung |
| [Referenzmaterial auf Deutsch](../ancestor-helper/references/README.de.md) | Suchmethode, Quellen und Chat-Fassung |
| [`tests/`](../tests) | Automatisierte Offline-Tests mit erfundenen Testdaten |
| [`docs/`](../docs) | Leitfäden und Grafiken |
| [`INSTALL.de.md`](../INSTALL.de.md) | Installation und Updates |
| [`CONTRIBUTING.de.md`](../CONTRIBUTING.de.md) | Entwicklung und Beiträge |
