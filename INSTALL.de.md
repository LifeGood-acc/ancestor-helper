# Installation des Ahnenhelfers (für KI-Assistenten)

[English](INSTALL.md) · **Deutsch** · [Zur Übersicht](README.de.md)

Der Nutzer hat dir dieses Repository gegeben und dich um Installation oder Aktualisierung gebeten. Antworte in der Sprache des Nutzers.

1. **Kein dauerhafter Dateizugriff?** Eine dauerhafte Installation ist nicht möglich. Befolge stattdessen den Text unter der Trennlinie in der [Chat-Fassung](ancestor-helper/references/try-it.de.md).
2. **Python prüfen:** `python3 --version` (Windows: `py -3 --version`). Version 3.9 oder neuer ist erforderlich. Fehlt Python, sage es dem Nutzer; installiere es nicht ungefragt.
3. **Version auswählen und abrufen.** Ohne Versionswunsch verwende den aktuellen Hauptzweig `main`. Er kann bereits Änderungen enthalten, die im letzten [Release](https://github.com/LifeGood-acc/ancestor-helper/releases) fehlen. Klone das Repository in einem neuen temporären Ordner.
   - Hauptzweig: `git clone --depth 1 --branch main https://github.com/LifeGood-acc/ancestor-helper`
   - Für ein bestimmtes Release ersetze `main` durch den gewünschten Tag, zum Beispiel `v0.8.0`. Ist der Tag nicht verfügbar, melde das und wechsle nicht selbstständig auf eine andere Version.
   - Halte im geklonten Repository den Stand mit `git rev-parse --short HEAD` fest. Frage nie nach einem Passwort oder Token.
4. **Nur den Ordner `ancestor-helper`** in den persönlichen Skill-Ordner deines Programms kopieren. Claude Code: `~/.claude/skills/`. Bei anderen Programmen prüfe, wo persönliche Skills gespeichert werden.
   - Bereits vorhanden? Vergleiche zuerst. Eigene Änderungen des Nutzers: zeige sie und frage nach. Andernfalls ersetze den Skill.
   - Ein Link auf einen anderen Ordner? Aktualisiere den Zielordner und behalte den Link.
   - Eine ältere Kopie an anderer Stelle, etwa als gleichnamiges Plugin? Informiere den Nutzer und lösche sie nicht.
   - Forschungsordner (`research.db`, `evidence`, `backups`) niemals verändern.
5. **Installation prüfen.** Führe `python3 -I -B "<Skill-Ordner>/ancestor-helper/scripts/helper.py" --help` aus. Die Ausgabe muss die Befehle enthalten. Vergleiche die Ausgabe von `--version` im installierten Skill mit der im Checkout. Führe im Hauptordner des Checkouts vor dessen Entfernen die vorhandenen Tests aus (`python3 -I -B tests/test_helper.py` und, falls vorhanden, `python3 -I -B tests/test_docs.py`). Verwende unter Windows jeweils `py -3` anstelle von `python3`. Melde Fehler, bevor du die Installation als erfolgreich bezeichnest.
6. **Ergebnis mitteilen.** Nenne bei Erfolg in zwei Sätzen Version, Zweig oder Tag und kurzen Commit sowie den Einstieg im neuen Chat mit „Hilf mir, meine Vorfahren zu finden.“

Beginne noch nicht mit der Forschung und installiere nichts Weiteres.
