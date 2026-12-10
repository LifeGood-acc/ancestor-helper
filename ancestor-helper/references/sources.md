# Finding new sources, for any country

1. **Place it:** place, year, state and language of the time, religion if known. Who kept lists of people?
2. **Look,** in the local language: national archive, regional and city archives, national library, genealogical societies, then free collections. Then look for small sites of one village or parish: they often hold complete lists that no large collection has. Ask in the local language for: church, synagogue or mosque registers, civil registration, census, population register, emigration, land, probate, newspapers, address books.
3. **Check each one** and skip what you cannot open: Does it exist? Does it cover place and years? Account, cost? What does `robots.txt` say? **What do the terms say about automated access, robots, scraping, AI?** Look for "terms of use" and "API".
4. **Light,** with `source-add --light … --evidence …`:
   - `green`: you opened the page yourself and it offers an official interface (`--methods api`) or clearly allows automated reading (`--methods browser`). Evidence: its address. Needs `--terms-read`. **A search summary is not enough.**
   - `yellow`: terms read, no ban and no permission found. Evidence: the address, or `terms not readable`.
   - `red`: bots, scripts, scraping or AI are banned. If in doubt, red.
   - `unknown`: not checked yet, or the page would not open and you know nothing. The gate refuses it; use the hand round.
   `--place` country and region, `--years`, `--access` ("free", "free account", "paid").
5. **Try** one small search through the gate. Official office before society before someone's family tree.
6. **Remember:** `source-useful S yes|no --reason …`.

The list in the research book is only a start and covers few countries; that says nothing about where the user's family comes from. Anything not checked is called a guess. Nothing usable? Say so and name the office one could write to.

Terms are checked again after 30 days (`source-light`).
