# Skill-Anweisungen des Ahnenhelfers – deutsche Übersicht

**Deutsch** · [Englisches technisches Original](../SKILL.md) · [Zur Übersicht](../../README.de.md)

Diese Seite erläutert die zentralen Arbeitsregeln auf Deutsch. Vollständig und für KI-Programme verbindlich ist das englische Original `ancestor-helper/SKILL.md`.

## 1. Einstellungen klären, dann recherchieren
Erfasse zu Beginn die gesuchte Person und bereits bekannte Informationen. Wähle gemeinsam mit dem Nutzer die Standard- oder benutzerdefinierten Einstellungen. Beachte die gewählten Quellenfreigaben und die Zustimmung zur Forschung an möglicherweise lebenden Personen. Bereits beantwortete Fragen werden nicht wiederholt. `preflight` zeigt vor dem Start alle noch fehlenden Zustimmungen auf einmal; ein einziges Ja (`setting new_sources all`) gilt für alle Archive, die Programme weder erlauben noch verbieten, auch für später gefundene. Es gelten nur die gespeicherten Grenzen: Der Assistent erfindet keine eigenen. Die Standardrunde dauert 15 Minuten. Ein Seitenkontingent gibt es nicht; geblättert wird in menschlichem Tempo. Eine Seitenzahl setzt nur, wer sie ausdrücklich will.

## 2. Quellen suchen und prüfen
Suche in zulässigen genealogischen Quellen nach historischen Ortsnamen, Namensvarianten, Verwandten, Registereinträgen und unabhängigen Belegen. Halte Quellen, unklare Lesungen, erfolglose Suchen und Widersprüche im lokalen Forschungsbuch getrennt fest. Prüfe das tatsächliche Beweisstück, nicht bloß den Namen. Zu jeder Lesung gehören Band oder Film, Bilder und die gesuchten Familiennamen (`--volume`, `--images`, `--names`). Dann warnt `gate` vor dem Lesen, wenn dieselben Bilder schon gelesen sind, auch zu einer anderen Frage; `seen` zeigt dasselbe ohne Freigabeprüfung. Das ist eine Warnung, kein Verbot: Mit `--again` und einem Grund geht es weiter, und ein Blick auf andere Familiennamen gilt nicht als Wiederholung. `weak-links` zeigt, an welchen unbelegten Verbindungen die meisten Vorfahren hängen; dort lohnt sich die Arbeit zuerst. Arbeiten mehrere Hilfsagenten, übernimmt `merge` ihre Forschungsbücher in einem Schritt und zeigt, was noch zu prüfen ist und welche Bilder doppelt gelesen wurden.

## 3. Manuelle Hilfe nur bei offenen Fragen
Nutze erlaubte Alternativen und Quellen zuerst. Falls danach eine Anfrage an ein Amt oder Archiv sinnvoll und vom Nutzer gewünscht ist, formuliere sie möglichst einfach und gezielt. Beachte Kosten, Zugangsvoraussetzungen und Archivregeln; Passwörter und Captchas bleiben beim Nutzer.

## 4. Ergebnisse berichten
Nenne neue Erkenntnisse und ihre tatsächliche Beleglage verständlich. Kennzeichne schwache Hinweise ausdrücklich als Hypothesen und stelle widersprüchliche Informationen nebeneinander. Richtig gelesen ist noch nicht bewiesen: Nennt ein Eintrag die Verbindung nicht selbst, wird sie mit `relation-proof --inferred` als erschlossen gekennzeichnet. Am Ende einer Sitzung nennen `status` und `backup` offene Fragen mit Fund und noch nicht bestätigte Funde; geschlossen oder bestätigt wird nur mit dem Nutzer. Behalte offene Fragen bei, statt ungesicherte Daten als Tatsachen zu veröffentlichen. `ancestors` zeigt die bekannten Vorfahren und die Lücken; `gedcom-export` schreibt eine Stammbaumdatei mit den gestützten Einträgen. Mit `--all` kommen auch Hinweise hinein, markiert als unbewiesen und nur für das eigene Programm.

## Feste Regeln
Das lokale Python-Programm unterstützt die Regelprüfung und das Forschungsbuch. Es ersetzt weder die Prüfung der Quellen noch die Verantwortung des Assistenten. Respektiere die Nutzungsbedingungen, Freigaben und Datenschutzgrenzen; suche nicht nach heutigen Kontaktinformationen lebender Personen. Gilt jemand als vielleicht lebend, nennt die Meldung die fehlende Angabe. Ein belegtes Ereignis, etwa die Heirat eines Kindes 1858, lässt sich mit `person-event` als späteste mögliche Geburt eintragen; sie bleibt als erschlossen gekennzeichnet. Die Grenze von 95 Jahren bleibt. Das Alter der Eltern allein hebt den Schutz eines Kindes ohne Geburtsdatum nicht auf. Beim Einlesen einer Stammbaumdatei bleiben die Geburtsdaten vielleicht Lebender im Buch, werden aber nicht angezeigt. Wurde die Datei mit einer Fassung vor 0.8.0 eingelesen, trägt erneutes Einlesen die damals weggelassenen Daten nach. Bei einer Zweitsicherung erhält jedes Buch unter `ancestor-helper-backup` einen eigenen Ordner für Datenbank und Belege. Nach einem Umzug oder einer Kopie an einen anderen Pfad beginnt ein eigener Sicherungsordner. Ältere Sicherungen bleiben erhalten. Für Kopien am gleichen Pfad auf verschiedenen Rechnern verwende getrennte Zielordner.

Erlaubt ein Ordner kein Löschen, kann das Forschungsbuch dort nicht schreiben (`NO_DELETE`). Erlaube das Löschen für diesen Ordner oder wähle einen anderen. `research.db` und `research.db-journal` immer zusammen lassen.

## Weiterlesen

- [Installation und Aktualisierung](../../INSTALL.de.md)
- [Forschungsmethode](method.de.md)
- [Neue Quellen finden](sources.de.md)
- [Chat-Fassung zum Kopieren](try-it.de.md)
