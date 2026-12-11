# Ahnenhelfer (Ancestor Helper)

Ein Skill, der für jeden Nutzer nach Vorfahren sucht, in jeder Sprache und für jedes Land. Version 0.2.1, Vorabfassung, nicht veröffentlicht.

## Ausprobieren ohne Installation

Den Text unter der Linie in [try-it.md](ancestor-helper/references/try-it.md) in einen KI-Chat kopieren.

## Vollversion

1. Den Ordner `ancestor-helper` in den Skill-Ordner des KI-Programms kopieren (bei Claude Code: `~/.claude/skills/`). Nötig ist Python ab 3.9.
2. Sagen: „Hilf mir, meine Vorfahren zu finden.“

## Was der Helfer darf

| Stufe | Sucht selbst |
|---|---|
| Schnuppern | öffentliche Websuche, speichert keine Dateien |
| Standard | erlaubte Archive |
| Experte | dazu Grauzonen, je Archiv nach Bestätigung |

FamilySearch, MyHeritage, Ancestry, Geni und Matricula verbieten Programme. Normal bleibt das Handarbeit: Der Helfer gibt vorbereitete Links. Der Nutzer kann je Seite selbst anders entscheiden und trägt dann das Risiko einer Kontosperre. Sperrt eine Seite den Helfer aus, ist dort Schluss.

**Grenze:** Das Skript prüft die Regeln vor jedem Seitenaufruf, kann eine KI aber nicht technisch daran hindern, es zu übergehen.

## Testen

    python3 -I -B -W ignore tests/test_helper.py
