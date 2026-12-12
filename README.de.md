<p align="center"><img src="docs/banner.svg" alt="Ancestor Helper (Ahnenhelfer)" width="100%"></p>

<p align="center"><a href="README.md">English</a> · <b>Deutsch</b></p>

**Der Ahnenhelfer macht aus deiner KI einen Familienforscher.** Du sagst, wen du suchst. Er durchsucht Archive, liest alte Einträge, führt ein Forschungsbuch und zeigt dir, was belegt ist und was nur eine Vermutung.

Er ist nicht auf eine Nationalität, eine Religion oder ein Archiv festgelegt. Du sprichst mit ihm in deiner Sprache, und er sucht in der Sprache der Unterlagen.

> Vorabversion 0.5.1 · kostenlos, MIT-Lizenz

## Installieren: einfach der KI den Link geben

Du musst keine Ordner kopieren. Gib diesen Satz einem KI-Programm, das mit Dateien auf deinem Computer arbeiten kann, zum Beispiel Claude Code oder Codex:

```text
Installiere diesen Skill: https://github.com/LifeGood-acc/ancestor-helper
```

Danach einen neuen Chat öffnen und sagen:

```text
Hilf mir, meine Vorfahren zu finden.
```

- **Aktualisieren:** `Aktualisiere den Ahnenhelfer: https://github.com/LifeGood-acc/ancestor-helper`
- **Nötig:** Python ab Version 3.9, sonst nichts. Das prüft deine KI.
- **Nur ein normaler Chat?** Dann den Text der [Chat-Fassung](ancestor-helper/references/try-it.md) hineinkopieren. Sie ist auf Englisch, antwortet aber in deiner Sprache. Sie sucht im öffentlichen Internet und speichert nichts.

*Für KI-Programme: Bitte [INSTALL.md](INSTALL.md) befolgen.*

## Was er kann

| | |
|---|---|
| 🔎 **Sucht selbst** | Findet Archive, Register, Zeitungen und Dorfseiten, die zu Ort und Zeit passen |
| 🌍 **Weiß, dass Namen sich ändern** | Probiert andere Schreibweisen, Sprachen und Schriften, alte und neue Ortsnamen |
| 👨‍👩‍👧‍👦 **Sucht die ganze Familie ab** | Geschwister, Kinder und Paten führen oft zu den fehlenden Eltern |
| 📖 **Führt ein Forschungsbuch** | Merkt sich alles Gesuchte, auch ohne Treffer, damit nichts doppelt gesucht wird |
| 📷 **Sagt, wie sicher ein Fund ist** | Bester Beleg: Original gelesen und Bild gespeichert. Ein konkreter Registereintrag mit Person und Datum gilt auch ohne Scan als dokumentiert, aber als zweite Hand, nicht als selbst gelesenes Original. Eine bloße Bandsignatur bleibt eine Spur |
| 🌳 **Liest deinen Stammbaum** | Übernimmt GEDCOM-Dateien, das übliche Format von Stammbaumprogrammen |

## So arbeitet er

```mermaid
flowchart LR
    A["Du erzählst, was du weißt"] --> B["Er sucht"]
    B --> C["Er findet einen Hinweis"]
    C --> D{"Original lesbar?"}
    D -->|ja| E["Lesen, Bild sichern, du bestätigst"]
    D -->|nein| F["Eintrag mit Person und Datum: dokumentiert, zweite Hand. Nur Bandsignatur: eine Spur"]
    E --> G["Weiter zur nächsten Generation"]
    B -->|nichts gefunden| H["Andere Namen, Orte, Verwandte"]
    H --> B
```

Am Anfang stellt er sechs kurze Fragen, zum Beispiel wie weit er zurückgehen und welche Webseiten er benutzen darf. Danach arbeitet er allein.

## Für Familien von überall

Grenzen, Sprachen und Ämter haben sich geändert, und jede Gegend hat andere Unterlagen. Darum fragt der Helfer zuerst: **Wer hat dort zu dieser Zeit Menschen aufgeschrieben?** Einige Beispiele, wonach er suchen kann:

| Region | Typische Unterlagen und Besonderheiten |
|---|---|
| Deutschland, Österreich, Schweiz | Kirchenbücher, Standesamt, Familienregister, alte deutsche Schrift |
| Mittel- und Osteuropa | Kirchenbücher auf Latein, Polnisch, Deutsch oder Kyrillisch, wechselnde Grenzen, Umsiedlungsakten |
| Italien, Spanien, Portugal | Standesregister, Kirchenbücher, zwei Nachnamen in Spanien |
| Skandinavien | Kirchenbücher, Haushaltslisten, Namen, die mit jeder Generation wechseln |
| Großbritannien und Irland | Kirchenbücher, Volkszählungen, Testamente |
| Nordamerika, Australien | Volkszählungen, Passagierlisten, Einbürgerungen, Zeitungen |
| Lateinamerika | Kirchenbücher, Standesregister, Einwanderung |
| Jüdische Familien | Gemeinde- und Standesregister, hebräische und jiddische Namen, Gedenkbücher |
| Türkei und Naher Osten | Einwohnerregister, ältere Schriften und Kalender |
| Ost- und Südasien | Sippen- und Familienbücher, Haushaltsregister, Pilgerbücher |
| Afrika | Mündliche Überlieferung, Missions- und Kolonialakten |

**Was du erwarten kannst:** Der Helfer bringt eine Suchmethode mit, keine Datenbank aller Archive. Wie viel er findet, hängt davon ab, was in dem Land online und frei zugänglich ist. Erprobt ist er bisher vor allem an europäischen Familien.

## Was er darf und was nicht

| Webseiten | Was der Helfer tut |
|---|---|
| 🟢 Klar erlaubt | Sucht selbst |
| 🟡 Regeln unklar | Sucht nur, wenn du zustimmst |
| 🔴 Programme verboten, etwa FamilySearch, Ancestry, MyHeritage, Geni oder Matricula | Bereitet Links für dich vor. Du kannst für eine einzelne Seite anders entscheiden, auf eigenes Risiko: Sie kann dein Konto sperren |

- **Lebende Personen:** Ohne dein Ja sucht er nicht nach Menschen, die noch leben könnten, und nie nach Adressen, Telefonnummern oder sozialen Netzwerken.
- **Passwörter und Captchas:** Er fragt nie nach einem Passwort. Anmelden und Captchas lösen machst du selbst.
- **Grenze:** Das Skript prüft diese Regeln, kann eine KI aber nicht zwingen, sich daran zu halten.

## Deine Daten

Das Forschungsbuch bleibt in einem Ordner auf deinem Computer. Was du im Chat schreibst oder schickst, geht an deinen KI-Anbieter. Bitte keine Ausweise oder Bankunterlagen.

## Für Entwickler

| | |
|---|---|
| [`ancestor-helper/SKILL.md`](ancestor-helper/SKILL.md) | Anweisungen für die KI |
| [`ancestor-helper/references/`](ancestor-helper/references) | Suchmethode, Quellen, Chat-Fassung |
| [`ancestor-helper/scripts/helper.py`](ancestor-helper/scripts/helper.py) | Forschungsbuch und Regelprüfung, nur Python-Standardbibliothek |
| [`tests/`](tests) | `python3 -I -B -W ignore tests/test_helper.py` |

Lizenz: [MIT](LICENSE)
