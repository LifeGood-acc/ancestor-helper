<p align="center">
  <img src="docs/hero-de.png" alt="Ancestor Helper — Ahnenforschung mit KI: Quellen, Forschungsbuch und Nachweise" width="100%">
</p>

<p align="center"><a href="README.md">English</a> · <b>Deutsch</b></p>
<p align="center">Python 3.9+ · Nur Standardbibliothek · <a href="LICENSE">MIT-Lizenz</a> · Vorabversion</p>

# Ahnenhelfer

Der Ahnenhelfer macht deine KI zum Begleiter bei der Familienforschung. Du erzählst, wen du suchst. Er hilft, historische Unterlagen zu finden, Funde zu bewerten und ein lokales Forschungsbuch zu führen. Belegte Einträge, Hinweise, Familienerzählungen und Widersprüche bleiben unterscheidbar.

## Schnellstart

**Du nutzt ein KI-Programm mit dauerhaftem lokalem Dateizugriff** (zum Beispiel Codex oder Claude Code)? Gib ihm diesen Satz:

```text
Installiere diesen Skill: https://github.com/LifeGood-acc/ancestor-helper
```

Öffne anschließend einen neuen Chat:

```text
Hilf mir, meine Vorfahren zu finden.
```

Nenne einen Namen und ein ungefähres Jahr oder einen Ort. Wähle **Standard**, um schnell zu starten, oder passe Suchumfang, Quellenfreigaben, Stärke der verfolgten Hinweise und deinen eigenen Aufwand an. Der Standardmodus erteilt keine zusätzlichen Archivfreigaben.

- Zum Aktualisieren: `Aktualisiere den Ahnenhelfer: https://github.com/LifeGood-acc/ancestor-helper`
- Das lokale Forschungsbuch benötigt Python ab Version 3.9. Siehe [Installationsanleitung](INSTALL.de.md).
- Nur ein Chat ohne dauerhaft verfügbaren Dateizugriff? Kopiere die [Chat-Fassung](ancestor-helper/references/try-it.de.md) in ein neues Gespräch. Sie unterstützt die öffentliche Websuche, führt aber keine dauerhafte lokale Datenbank.

## So funktioniert die Forschung

![Forschungsablauf: Ausgangspunkt, Quellen finden, Belege bewerten, Ergebnisse dokumentieren](docs/workflow-de.png)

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
| Nichts doppelt lesen | Warnt vor dem Lesen, wenn Bilder eines Films oder Bandes schon gelesen sind, auch zu einer anderen Frage, und nennt die damals gesuchten Familiennamen; für einen zweiten Blick genügt ein Grund |
| Belegbewertung | Originale, dokumentierte Registerindizes/Transkriptionen, kopierte Stammbäume und unklare Hinweise unterscheiden |
| Veröffentlichungsprüfung | Unbelegte Angaben, klare zeitliche Widersprüche und unsichere Lesungen erkennen |
| Vorhandene Stammbäume | GEDCOM-Vorschau und Import, auch mit Heiraten; verschiedene Personen getrennt halten |
| Ahnenliste | Nummerierte Vorfahren einer Person: welche Verbindungen gestützt oder nur erschlossen sind und wo der Stammbaum noch endet |
| Schwache Stellen | Unbelegte Verbindungen, sortiert nach der Zahl der Vorfahren dahinter |
| Weniger Rückfragen | Alle fehlenden Zustimmungen einmal vor dem Start; ein Ja kann für mehrere oder alle unklaren Archive gelten |
| Mehrere Hilfsagenten | Jeder arbeitet in einer Kopie des Forschungsbuchs, `merge` führt alles ohne Überschreiben zusammen und zeigt, was zu prüfen ist und welche Bilder doppelt gelesen wurden |
| Deine Daten | Lokales SQLite-Forschungsbuch, Backups, CSV-Export, HTML-Übersicht und GEDCOM-Export für andere Stammbaumprogramme (nur gestützte Einträge oder alles mit markierten Hinweisen) |

## Belege und verantwortungsvolle Forschung

| Fund | Wie er eingeordnet wird |
| --- | --- |
| Originaleintrag | Stärkster Beleg, wenn gelesen, zitiert und eine Kopie gesichert wurde, soweit erlaubt |
| Konkreter Registerindex oder Transkription | Dokumentierte Information aus zweiter Hand; entsprechend kennzeichnen und Original suchen |
| Kopierter Stammbaum, Bandsignatur oder unbekannter Index | Hinweis, keine veröffentlichungsreife Angabe |
| Familienerzählung | Festhalten, von wem sie stammt; vom Archivbeleg unterscheiden |
| Widerspruch oder unsichere Beziehung | Im Forschungsbuch behalten; vor Veröffentlichung klären |

Ein Eintrag zu einer Person belegt nicht automatisch alle ihre Angaben. Prüfe die konkrete Beziehung, das Datum oder den Ort vor der Veröffentlichung. Zeitprüfungen erkennen klare Widersprüche in eindeutig angegebenen Jahren (zum Beispiel eine Mutter, die vor der Geburt starb), nicht sämtliche genealogischen Fehler.

### Was der Helfer darf und was nicht

- Er bevorzugt Quellen mit eindeutig erlaubtem Zugriff und respektiert Archivregeln, Zugriffslimits, Anmeldeanforderungen und Sperren.
- Archive, die Programme weder erlauben noch verbieten, durchsucht er nur nach deinem Ja. Seiten, die Programme verbieten (etwa FamilySearch, Ancestry oder MyHeritage), bekommst du als vorbereitete Links, außer du erlaubst eine Seite ausdrücklich auf eigenes Risiko.
- Grenzen wie Seiten pro Tag legst du fest. Der Assistent soll keine eigenen erfinden.
- Wer keine Daten hat, gilt als vielleicht lebend. Der Helfer nennt dann die Angabe, die das klärt; ein belegtes Ereignis wie die Heirat eines Kindes 1858 genügt und bleibt als erschlossen gekennzeichnet.
- Er sucht nicht nach aktuellen Kontaktdaten, Adressen oder Social-Media-Profilen lebender Personen.
- Der Nutzer entscheidet über die Forschung zu möglicherweise lebenden Personen im Rahmen erlaubter genealogischer Quellen. Passwörter und Captchas bleiben beim Nutzer.
- Das Skript prüft lokale Regeln, kann eine KI aber nicht bei jeder Handlung dazu zwingen. Der Assistent bleibt für die Einhaltung der Quellen- und Datenschutzregeln verantwortlich.
- Das Forschungsbuch bleibt im gewählten lokalen Ordner. Inhalte, die du deinem KI-Anbieter sendest, können dort verarbeitet werden. Bitte keine Ausweise oder Bankunterlagen übermitteln.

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

Die Methode ist international; in der Praxis wurde sie bisher vorwiegend an europäischen Familien erprobt. Unterlagen können offline, privat, nicht verfügbar oder unvollständig sein.

## Projektstruktur

| Pfad | Zweck |
| --- | --- |
| [Skill-Anweisungen](ancestor-helper/references/skill.de.md) | Deutsche Übersicht der Anweisungen für die KI; technisches Original verlinkt |
| [`ancestor-helper/scripts/helper.py`](ancestor-helper/scripts/helper.py) | Lokales Forschungsbuch und Regelprüfung |
| [Referenzmaterial auf Deutsch](ancestor-helper/references/README.de.md) | Suchmethode, Quellen und Chat-Fassung |
| [`tests/`](tests) | Automatisierte Offline-Tests mit erfundenen Testdaten |
| [`docs/`](docs) | Dokumentationsgrafiken |
| [`INSTALL.de.md`](INSTALL.de.md) | Installation und Updates |
| [`CONTRIBUTING.de.md`](CONTRIBUTING.de.md) | Entwicklung und Beiträge |

## Entwicklung

Im Hauptordner des Repositorys:

```sh
python3 -I -B tests/test_helper.py
```

Das Projekt nutzt ausschließlich die Python-Standardbibliothek. Die Tests laufen ohne echte Archivzugriffe.

Du hast ein Problem oder einen fehlenden Forschungsfall gefunden? Erstelle ein Issue mit einem kleinen **erfundenen** Beispiel und dem erwarteten Verhalten.

[Installation](INSTALL.de.md) · [Forschungsmethode](ancestor-helper/references/method.de.md) · [Mitwirken](CONTRIBUTING.de.md) · [MIT-Lizenz](LICENSE) · [Fremde Projekte](THIRD-PARTY.de.md)
