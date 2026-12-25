[English](README.md) · **Deutsch** · [Leitfaden](docs/guide.de.md) · [Installation](INSTALL.de.md) · [MIT](LICENSE)

# Ancestor Helper

Mit dem Ahnenhelfer kann dein KI-Assistent historische Quellen zur Familiengeschichte suchen und Einträge vergleichen. Mit der lokalen Version kannst du Fundstellen, Hinweise und offene Fragen in einem Forschungsbuch festhalten.

![Ancestor Helper – Ahnenforschung mit KI](docs/hero-de.svg)

## Ausprobieren

**Im Chat mit Websuche** kopierst du die [Chat-Fassung](ancestor-helper/references/try-it.de.md) ab der Trennlinie in ein neues Gespräch. So kannst du die Methode ohne Installation ausprobieren. Es entsteht kein dauerhaftes Forschungsbuch.

**Mit lokalem Forschungsbuch** brauchst du ein KI-Programm mit dauerhaftem Dateizugriff und der Möglichkeit, Python ab 3.9 auszuführen. Das Skript nutzt nur die Python-Standardbibliothek. Gib deinem Assistenten diesen Auftrag.

```text
Installiere den Skill aus https://github.com/LifeGood-acc/ancestor-helper gemäß INSTALL.de.md.
```

Öffne danach einen neuen Chat. Ersetze die Platzhalter. Zusätzlich zum Namen reicht ein Ort oder ein ungefähres Jahr.

> Ich suche die Eltern von [Name] aus [Ort], geboren um [Jahr]. Starte mit Standard.

Im Standardmodus verfolgt der Assistent gute und unsichere Hinweise. Er nutzt eindeutig erlaubte Zugänge und kann dich um einzelne Handgriffe bitten. Anfragen an Ämter kommen erst infrage, wenn andere Wege ausgeschöpft sind. Eine Runde dauert 15 Minuten. Ein Seitenkontingent gibt es nicht: geblättert wird in menschlichem Tempo, ein paar Seiten in wenigen Sekunden. Du kannst die Einstellungen anpassen.

## So funktioniert die lokale Version

![Wer waren die Eltern meiner Urgroßmutter? Nenne ihren Namen und einen Ort oder ein ungefähres Geburtsjahr. Die KI sucht Geburts- oder Taufeinträge und prüft die Angaben. Quellen, Widersprüche und offene Fragen bleiben im lokalen Forschungsbuch.](docs/workflow-de.svg)

Ein Name im Register ist ein Hinweis. Ob der Eintrag zu deiner Familie gehört, muss geprüft werden. Der Assistent kann dazu Ort, Zeit und Angehörige vergleichen und Widersprüche festhalten.

## Mit vorhandenen Daten weiterarbeiten

- **Stammbaum vorhanden?** Lass dir eine GEDCOM-Datei vor dem Import als Vorschau zeigen. Prüfe anschließend, welche unsichere Verbindung besonders viele Vorfahren betrifft.
- **Forschung fortsetzen?** Das lokale Forschungsbuch speichert Personen, Fragen, Fundstellen und Widersprüche in SQLite. Vor erneutem Lesen sieht der Assistent, welche Bilder bereits geprüft wurden.
- **Ergebnisse weitergeben?** Prüfe zuerst offene Belege und möglicherweise lebende Personen. Du kannst eine HTML-Übersicht, CSV-Dateien oder einen GEDCOM-Export erstellen. Sichere neben der Datenbank auch den Ordner `evidence/`.

Im [Leitfaden](docs/guide.de.md) findest du Beispiele für Quellen, die Bewertung von Belegen und die Sicherung deines Forschungsbuchs.

## Grenzen und Privatsphäre

Die KI sucht und liest. Das Python-Skript verwaltet das Buch und prüft Regeln. Die Suchmöglichkeiten hängen von deinem Programm und dem Archiv ab. Die [Methode](ancestor-helper/references/method.de.md) berücksichtigt historische Grenzen und Sprachen. Erprobt wurde sie vor allem in Europa.

Das Buch liegt lokal. Dein KI-Anbieter kann Inhalte verarbeiten, die du ihm schickst. Teile möglichst wenige Angaben zu lebenden Personen und keine Ausweise oder Bankunterlagen. Passwörter und Captchas bleiben bei dir. Beachte die [Zugangsregeln der Quellen](ancestor-helper/references/sources.de.md). Bei gesperrtem automatischem Zugriff nutze den manuellen Weg.

## Zum Projekt

[Installation und Updates](INSTALL.de.md) · [Deutsche Referenz](ancestor-helper/references/README.de.md) · [Beiträge und Tests](CONTRIBUTING.de.md) · [Lizenzen](LICENSES.md) · [Drittprojekte](THIRD-PARTY.de.md)

Melde Fehler mit erfundenen Beispielen. Die [Offline-Tests](CONTRIBUTING.de.md) prüfen die Dokumentation, den kopierten Skill und das Forschungsbuch.
