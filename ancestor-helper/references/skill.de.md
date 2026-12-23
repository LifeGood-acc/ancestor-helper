# Skill-Anweisungen des Ahnenhelfers – deutsche Übersicht

**Deutsch** · [Englisches technisches Original](../SKILL.md) · [Zur Übersicht](../../README.de.md)

Diese Seite erläutert die zentralen Arbeitsregeln auf Deutsch. Die vollständige, von KI-Programmen verwendete technische Skill-Datei ist `ancestor-helper/SKILL.md`; sie bleibt unverändert und ist im englischen Original verlinkt.

## 1. Einstellungen klären, dann recherchieren
Erfasse zu Beginn die gesuchte Person und bereits bekannte Informationen. Wähle gemeinsam mit dem Nutzer die Standard- oder benutzerdefinierten Einstellungen. Beachte die gewählten Quellenfreigaben und die Zustimmung zur Forschung an möglicherweise lebenden Personen. Bereits beantwortete Fragen werden nicht wiederholt. `preflight` zeigt vor dem Start alle noch fehlenden Zustimmungen auf einmal; ein einziges Ja (`setting new_sources all`) gilt für alle Archive, die Programme weder erlauben noch verbieten, auch für später gefundene. Es gelten nur die gespeicherten Grenzen: Der Assistent erfindet keine eigenen.

## 2. Quellen suchen und prüfen
Suche in zulässigen genealogischen Quellen nach historischen Ortsnamen, Namensvarianten, Verwandten, Registereinträgen und unabhängigen Belegen. Halte Quellen, unklare Lesungen, erfolglose Suchen und Widersprüche im lokalen Forschungsbuch getrennt fest. Prüfe das tatsächliche Beweisstück, nicht bloß den Namen. `weak-links` zeigt, an welchen unbelegten Verbindungen die meisten Vorfahren hängen; dort lohnt sich die Arbeit zuerst. Arbeiten mehrere Hilfsagenten, übernimmt `merge` ihre Forschungsbücher in einem Schritt.

## 3. Manuelle Hilfe nur bei offenen Fragen
Nutze erlaubte Alternativen und Quellen zuerst. Falls danach eine Anfrage an ein Amt oder Archiv sinnvoll und vom Nutzer gewünscht ist, formuliere sie möglichst einfach und gezielt. Beachte Kosten, Zugangsvoraussetzungen und Archivregeln; Passwörter und Captchas bleiben beim Nutzer.

## 4. Ergebnisse berichten
Nenne neue Erkenntnisse und ihre tatsächliche Beleglage verständlich. Kennzeichne schwache Hinweise ausdrücklich als Hypothesen und stelle widersprüchliche Informationen nebeneinander. Richtig gelesen ist noch nicht bewiesen: Nennt ein Eintrag die Verbindung nicht selbst, wird sie mit `relation-proof --inferred` als erschlossen gekennzeichnet. Behalte offene Fragen bei, statt ungesicherte Daten als Tatsachen zu veröffentlichen. `ancestors` zeigt die bekannten Vorfahren und die Lücken; `gedcom-export` schreibt eine Stammbaumdatei mit den gestützten Einträgen. Mit `--all` kommen auch Hinweise hinein, markiert als unbewiesen und nur für das eigene Programm.

## Feste Regeln
Das lokale Python-Programm unterstützt die Regelprüfung und das Forschungsbuch. Es ersetzt weder die Prüfung der Quellen noch die Verantwortung des Assistenten. Respektiere die Nutzungsbedingungen, Freigaben und Datenschutzgrenzen; suche nicht nach heutigen Kontaktinformationen lebender Personen.

## Weiterlesen

- [Installation und Aktualisierung](../../INSTALL.de.md)
- [Forschungsmethode](method.de.md)
- [Neue Quellen finden](sources.de.md)
- [Chat-Fassung zum Kopieren](try-it.de.md)
