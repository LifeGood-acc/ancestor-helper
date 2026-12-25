# Researching with Ancestor Helper

**English** · [Deutsch](guide.de.md) · [Back to the README](../README.md)

This guide covers the local version. Try the [chat instructions](../ancestor-helper/references/try-it.md) to use the research method without a persistent research book.

## How do I start?

Choose **standard settings** to use clearly permitted access only. The assistant follows strong and uncertain leads, may ask you for a few manual steps and proposes contacting an office only as a last resort. A round lasts 15 minutes, with no page quota and a human reading pace. Standard settings grant no extra archive permissions.

With **custom settings** you choose the scope, source permissions, strength of leads and how much you want to do yourself. For example, you can limit the search to the parents and rule out requests to offices. The assistant asks for missing decisions before starting.

## How does a search work?

1. **Start with known facts.** Record names, dates, places, family accounts and your question.
2. **Find relevant sources.** Consider historical borders, spelling variants, languages, siblings and other relatives.
3. **Assess what the record actually shows.** Compare independent details and record contradictions before linking two records to the same person.
4. **Keep track of the work.** Log both successful and unsuccessful searches, unreadable pages, missing volumes, citations and next steps.

The AI assistant performs the research and interprets records. The local Python script stores data, applies rules and helps check findings. It does not replace a professional genealogist or guarantee an archive has the records you need.

## Features

| Research | What it supports |
| --- | --- |
| Source discovery | Archives, registers, newspapers, local histories and duplicates |
| Name and place variants | Historical place names, multilingual records and alternate spellings |
| Research log | People, relationships, questions, source citations, negative searches and hypotheses |
| Repeat reading warning | Warns before reading when images of a film or volume were read before, for any question, and for which surnames. A second look needs only a reason |
| Evidence review | Separate original records, documented indexes/transcriptions, copied trees and unclassified leads |
| Publication check | Flags unsupported claims, chronological contradictions and uncertain readings |
| Existing trees | GEDCOM preview and import, including marriages. Keeps different people separate |
| Ancestor list | Numbered ancestors of a person, showing which links are supported or inferred, and where the tree still ends |
| Weak links | Unproven links, sorted by the number of ancestors behind them |
| Fewer questions | Every missing permission once, before the start. One yes can cover several or all grey-zone archives |
| Several helper agents | Each works in a copy of the research log. `merge` brings everything together without overwriting and lists what to check, including images read twice |
| Your data | Local SQLite research log, backups, CSV export, a local HTML overview, and GEDCOM export for other tree programs (supported entries only, or everything with leads marked) |

## Evidence and responsible research

| Finding | How to treat it |
| --- | --- |
| Original record | Strongest evidence when read, cited and a copy is kept where allowed |
| Specific register index or transcription | Documented second-hand information. Label it accordingly and seek the original |
| Copied tree, catalog reference or unknown index | A lead that needs further evidence |
| Family account | Record who provided it. Distinguish it from archival evidence |
| Contradiction or uncertain relationship | Keep it in the research log. Resolve before publication |

A record linked to a person is not automatically proof of every fact about that person. Confirm the actual relationship, date or place before sharing it. Chronological checks flag clear contradictions in exact years, such as a mother dying before the birth. Other errors may go undetected.

## Which pages have I already checked?

The assistant can check the volume, image range and surnames against earlier searches. A warning can refer to a different research question. To take a second look, the assistant can give a reason, such as a newly discovered spelling.

## Which sources can the AI read?

The [source guide](../ancestor-helper/references/sources.md) explains how the assistant checks access rules. A [catalog entry](../ancestor-helper/references/sources.json) does not guarantee a built-in connection. For example, the helper directs you to the US National Archives Catalog website.

- When an archive neither permits nor forbids automated access, the assistant asks for your consent first. You can decide for several such archives together.
- When a site prohibits automated access, the default is to prepare links for you. The local setting for individual exceptions cannot change a provider’s terms. Respect blocks, login requirements and access limits. Handle passwords and CAPTCHAs yourself.
- The script can check only actions that pass through it. When in doubt, check the original source and its terms.

## Whose information stays protected?

People with insufficient dates are treated as possibly alive. A parent’s age alone cannot lift a child’s protection. A documented event such as a child marrying in 1858 can help establish the age of **the parents**. The inference stays marked as such.

You decide whether to research potentially living people in permitted genealogy sources. The assistant does not seek current addresses, contact details or social profiles. The research book stays in your local folder. Your AI provider may process what you send. Do not send identity or banking documents.

## How do I back up the research book?

The local database backup excludes files from `evidence/`. Back up that folder too. For a second backup, choose an existing folder outside the research folder. Ask the assistant to set it as a second destination and run a backup.

Each book gets its own folder under `ancestor-helper-backup/` for daily database copies and evidence files. The helper reports it as `second_folder`. Changing the book’s path starts a separate backup folder. Keep earlier copies. If the second destination is disconnected, the local copy remains and the helper reports `SECOND_MISSING`. Use separate destinations for copies at the same path on different computers. If you see `SECOND_NEEDS_UPDATE`, the local backup succeeded. Allow the book to be updated and repeat the backup.

## Research anywhere

The method starts with the place, year, historical jurisdiction and who kept records there. Sources vary significantly between countries and communities.

| Region | Typical starting points |
| --- | --- |
| Germany, Austria, Switzerland | Parish and civil registers, family registers, historical scripts |
| Central and Eastern Europe | Multilingual parish records, border changes, migration records |
| Southern Europe | Civil and church records, local naming customs |
| Nordic countries | Parish registers, household rolls and patronymics |
| UK, Ireland, North America, Australia | Census records, parish registers, probate, immigration records |
| Latin America | Parish and civil records, migration and family histories |
| Other regions and communities | Genealogical books, oral histories and locally relevant record systems |

The method is international. Real-world testing has primarily involved European family research. Records may be offline, private, unavailable or incomplete.

## Project layout

| Path | Purpose |
| --- | --- |
| [`ancestor-helper/SKILL.md`](../ancestor-helper/SKILL.md) | Instructions for the AI assistant |
| [`ancestor-helper/scripts/helper.py`](../ancestor-helper/scripts/helper.py) | Local research log and rule checks |
| [`ancestor-helper/references/`](../ancestor-helper/references) | Research method, source guidance and chat-only version |
| [`tests/`](../tests) | Automated offline tests with invented test data |
| [`docs/`](../docs) | Guides and graphics |
| [`INSTALL.md`](../INSTALL.md) | Installation and updates |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | Development and contributions |
