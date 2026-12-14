# Installation des Ahnenhelfers (für KI-Assistenten)

[English](INSTALL.md) · **Deutsch** · [Zur Übersicht](README.de.md)

Der Nutzer hat dir dieses Repository gegeben und dich um Installation oder Aktualisierung gebeten. Antworte in der Sprache des Nutzers.

1. **Kein dauerhafter Dateizugriff?** Eine dauerhafte Installation ist nicht möglich. Befolge stattdessen den Text unter der Trennlinie in der [Chat-Fassung](ancestor-helper/references/try-it.de.md).
2. **Python prüfen:** `python3 --version` (Windows: `py -3 --version`). Version 3.9 oder neuer ist erforderlich. Fehlt Python, sage es dem Nutzer; installiere es nicht ungefragt.
3. **Repository abrufen** in einen neuen temporären Ordner: `git clone --depth 1 https://github.com/LifeGood-acc/ancestor-helper`. Zugriff verweigert? Das Repository könnte privat sein; der Nutzer muss bei GitHub mit einem berechtigten Konto angemeldet sein. Frage niemals nach einem Passwort oder Token.
4. **Nur den Ordner `ancestor-helper`** in den persönlichen Skill-Ordner deines Programms kopieren. Claude Code: `~/.claude/skills/`. Bei anderen Programmen prüfe, wo persönliche Skills gespeichert werden.
   - Bereits vorhanden? Vergleiche zuerst. Eigene Änderungen des Nutzers: zeige sie und frage nach. Andernfalls ersetze den Skill.
   - Ein Link auf einen anderen Ordner? Aktualisiere den Zielordner und behalte den Link.
   - Eine ältere Kopie an anderer Stelle, etwa als gleichnamiges Plugin? Informiere den Nutzer und lösche sie nicht.
   - Forschungsordner (`research.db`, `evidence`, `backups`) niemals verändern.
5. **Testen:** `python3 -I <Skill-Ordner>/ancestor-helper/scripts/helper.py --help` muss die Befehle ausgeben. Wenn die Tests im Checkout vorhanden sind, führe `python3 -I -B tests/test_helper.py` im Hauptordner aus, bevor du das temporäre Checkout entfernst.
6. **Dem Nutzer in zwei Sätzen mitteilen:** Der Skill ist installiert (Version: `VERSION` in `helper.py`), und er kann einen neuen Chat öffnen und sagen: „Hilf mir, meine Vorfahren zu finden.“

Beginne noch nicht mit der Forschung und installiere nichts Weiteres.
