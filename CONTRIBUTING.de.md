# Zum Ahnenhelfer beitragen

[English](CONTRIBUTING.md) · **Deutsch** · [Zur Übersicht](README.de.md)

Danke, dass du zur Verbesserung eines quelloffenen Begleiters für die Ahnenforschung beiträgst.

## Erste Schritte

- Lies die [deutsche README](README.de.md) oder die [englische README](README.md).
- Lies die [Forschungsmethode](ancestor-helper/references/method.de.md) und die [deutsche Übersicht der Skill-Anweisungen](ancestor-helper/references/skill.de.md), bevor du das Forschungsverhalten änderst.
- Verwende für Änderungen einen separaten Branch und erstelle einen Pull-Request. Halte Änderungen überschaubar und erkläre das erwartete Verhalten.

## Tests

Python 3.9 oder neuer ist erforderlich. Es gibt keine externen Laufzeitabhängigkeiten.

```sh
python3 -I -B tests/test_docs.py
python3 -I -B tests/test_helper.py
```

Verwende erfundene Personen, reservierte Beispiel-URLs, temporäre Forschungsbücher und simulierte Netzwerkantworten. Verwende niemals echte Familienunterlagen, Zugangsdaten, private Informationen oder Datenbanksicherungen in einem Issue, Testdatensatz oder Pull-Request.

Ergänze Regressionstests für geändertes Verhalten, bei Bedarf auch für ältere Forschungsbücher. Halte die Anweisungen des Assistenten, die Chat-Fassung und beide READMEs konsistent. Prüfe, dass Änderungen nicht unbemerkt neue Quellenfreigaben erteilen oder den Datenschutz schwächen.

## Ein Problem melden

Nenne Python-Version, Betriebssystem, Helper-Version, Schritte mit einem erfundenen Beispiel und erwartetes sowie tatsächliches Ergebnis. Entferne vorher Namen, Kennungen, private Archiv-URLs und lokale Pfade.

## Dokumentationsgrafiken

Die SVG-Dateien in `docs/` sind eigene Illustrationen. Bearbeite die deutschen und englischen Fassungen zusammen. Halte die Texte auch auf schmalen Bildschirmen lesbar und beschreibe jede Grafik in der jeweiligen README mit einem Alternativtext. Prüfe bei Funktionsänderungen auch den [Leitfaden](docs/guide.de.md) und seine englische Fassung.
