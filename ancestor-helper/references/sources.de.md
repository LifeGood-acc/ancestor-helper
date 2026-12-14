# Neue Quellen finden – für jedes Land

[English](sources.md) · **Deutsch** · [Zur Übersicht](../../README.de.md)

1. **Einordnen:** Ort, Jahr, damaliger Staat und Sprache, bekannte Religion. Wer führte Personenverzeichnisse?
2. **Suchen**, in der örtlichen Sprache: Nationalarchiv, Regional- und Stadtarchive, Nationalbibliothek, genealogische Gesellschaften, danach kostenlose Sammlungen. Suche anschließend kleine Webseiten einzelner Dörfer oder Gemeinden; sie enthalten oft vollständige Listen, die in großen Sammlungen fehlen. Suche in der örtlichen Sprache nach Kirchen-, Synagogen- oder Moscheeregistern, Standesamt, Volkszählung, Einwohnerregister, Auswanderung, Grundbüchern, Nachlassakten, Zeitungen und Adressbüchern.
3. **Jede Quelle prüfen** und überspringen, was sich nicht öffnen lässt: Existiert sie? Deckt sie Ort und Jahre ab? Konto, Kosten? Was steht in `robots.txt`? **Was sagen die Nutzungsbedingungen zu automatisiertem Zugriff, Bots, Scraping und KI?** Suche nach Nutzungsbedingungen und API.
4. **Ampel**, mit `source-add --light … --evidence …`:
   - `green`: Du hast die Seite selbst geöffnet, und sie bietet eine offizielle Schnittstelle (`--methods api`) oder erlaubt eindeutig automatisiertes Lesen (`--methods browser`). Nachweis: ihre Adresse. `--terms-read` ist erforderlich. **Eine Suchzusammenfassung genügt nicht.**
   - `yellow`: Bedingungen gelesen, kein Verbot und keine Erlaubnis gefunden. Nachweis: Adresse oder `terms not readable`.
   - `red`: Bots, Skripte, Scraping oder KI sind untersagt. Im Zweifel rot.
   - `unknown`: noch nicht geprüft oder nicht zu öffnen; du weißt nichts darüber. Die Regelprüfung verweigert den Zugriff; nutze den manuellen Weg.
   `--place` Land und Region, `--years`, `--access` (`free`, `free account`, `paid`).
5. **Ausprobieren:** eine kleine Suche über die Regelprüfung. Offizielles Amt vor Gesellschaft vor privatem Stammbaum.
6. **Festhalten:** `source-useful S yes|no --reason …`.

Die Liste im Forschungsbuch ist nur ein Anfang und deckt wenige Länder ab. Das sagt nichts über die Herkunft der Familie des Nutzers aus. Ungeprüftes ist eine Vermutung. Nichts Brauchbares? Sage es und nenne das Amt, das man anschreiben könnte.

Nutzungsbedingungen werden nach 30 Tagen erneut geprüft (`source-light`).
