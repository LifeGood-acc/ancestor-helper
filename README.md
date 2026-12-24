<p align="center">
  <img src="docs/hero-en.png" alt="Ancestor Helper — AI-assisted genealogy: sources, research log and evidence" width="100%">
</p>

<p align="center"><b>English</b> · <a href="README.de.md">Deutsch</a></p>
<p align="center">Python 3.9+ · Standard library only · <a href="LICENSE">MIT license</a> · Preview release</p>

# Ancestor Helper

Ancestor Helper turns an AI assistant into a genealogy research companion. Tell it who you are looking for, and it helps locate historical records, evaluate findings, and maintain a local research log. It distinguishes documented records from clues, family accounts, and contradictions.

## Get started

**Using an AI program with durable local file access** (such as Codex or Claude Code)? Ask it:

```text
Install this skill: https://github.com/LifeGood-acc/ancestor-helper
```

Then start a new conversation:

```text
Help me find my ancestors.
```

Tell the assistant a name and an approximate year or place. Choose **standard settings** for a quick start, or customize the scope, source permissions, clue strength and amount of manual work. The standard setup does not grant additional archive permissions.

- To update, ask: `Update Ancestor Helper: https://github.com/LifeGood-acc/ancestor-helper`
- Python 3.9 or newer is required for the local research log. See [installation instructions](INSTALL.md).
- Using a chat without durable file access? Copy the [chat-only version](ancestor-helper/references/try-it.md) into a new conversation. It can guide public-web research but has no persistent local database.

## How research works

![Research workflow: starting point, find sources, assess evidence, document findings](docs/workflow-en.png)

1. **Start with known facts.** Record names, dates, places, family accounts and your question.
2. **Find relevant sources.** Consider historical borders, spelling variants, languages, siblings and other relatives.
3. **Assess what the record actually shows.** Compare independent details and record contradictions rather than silently merging people.
4. **Keep track of the work.** Log both successful and unsuccessful searches, unreadable pages, missing volumes, citations and next steps.

The AI assistant performs the research and interprets records; the local Python script stores data, applies rules and helps check findings. It does not replace a professional genealogist or guarantee an archive has the records you need.

## Features

| Research | What it supports |
| --- | --- |
| Source discovery | Archives, registers, newspapers, local histories and duplicates |
| Name and place variants | Historical place names, multilingual records and alternate spellings |
| Research log | People, relationships, questions, source citations, negative searches and hypotheses |
| No double reading | Warns before reading when images of a film or volume were read before, for any question, and for which surnames; a second look needs only a reason |
| Evidence review | Separate original records, documented indexes/transcriptions, copied trees and unclassified leads |
| Publication check | Flags unsupported claims, chronological contradictions and uncertain readings |
| Existing trees | GEDCOM preview and import, including marriages; keeps different people separate |
| Ancestor list | Numbered ancestors of a person, showing which links are supported or only concluded, and where the tree still ends |
| Weak links | Unproven links, sorted by the number of ancestors behind them |
| Fewer questions | Every missing permission once, before the start; one yes can cover several or all grey-zone archives |
| Several helper agents | Each works in a copy of the research log; `merge` brings everything together without overwriting and lists what to check, including images read twice |
| Your data | Local SQLite research log, backups, CSV export, a local HTML overview, and GEDCOM export for other tree programs (supported entries only, or everything with leads marked) |

## Evidence and responsible research

| Finding | How to treat it |
| --- | --- |
| Original record | Strongest evidence when read, cited and a copy is kept where allowed |
| Specific register index or transcription | Documented second-hand information; label it accordingly and seek the original |
| Copied tree, catalog reference or unknown index | A lead, not publication-ready evidence |
| Family account | Record who provided it; distinguish it from archival evidence |
| Contradiction or uncertain relationship | Keep it in the research log; resolve before publication |

A record linked to a person is not automatically proof of every fact about that person. Confirm the actual relationship, date or place before sharing it. Chronological checks flag clear contradictions in recorded exact years (for example a mother who died before the birth), not all possible genealogical errors.

### What the helper will and will not do

- It prioritizes sources with clearly permitted access and respects archive restrictions, rate limits, sign-in requirements and blocks.
- Archives that neither allow nor forbid programs are searched only after your yes. Sites that forbid them (such as FamilySearch, Ancestry or MyHeritage) stay with you as prepared links, unless you allow a site by name at your own risk.
- You set the limits, such as pages per day. The assistant is told not to invent others.
- Someone without dates counts as possibly alive. The helper then says which fact would settle it; a documented event such as a child's marriage in 1858 is enough, and stays marked as concluded.
- It does not seek current contact details, addresses or social profiles of living people.
- The user decides whether potentially living people may be researched within permitted family-history sources. Passwords and CAPTCHAs are handled by the user.
- The script is a local rule gate, not an enforcement mechanism for every action the AI may take. The assistant remains responsible for staying within source and privacy rules.
- The research log stays in the local folder you choose. Material you share with your AI provider may be processed by that provider. Do not send identity documents or banking information.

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

The method is international; real-world testing has primarily involved European family research. Records may be offline, private, unavailable or incomplete.

## Project layout

| Path | Purpose |
| --- | --- |
| [`ancestor-helper/SKILL.md`](ancestor-helper/SKILL.md) | Instructions for the AI assistant |
| [`ancestor-helper/scripts/helper.py`](ancestor-helper/scripts/helper.py) | Local research log and rule checks |
| [`ancestor-helper/references/`](ancestor-helper/references) | Research method, source guidance and chat-only version |
| [`tests/`](tests) | Automated offline tests with invented test data |
| [`docs/`](docs) | Documentation graphics |
| [`INSTALL.md`](INSTALL.md) | Installation and updates |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Development and contributions |

## Development

From the repository root:

```sh
python3 -I -B tests/test_helper.py
```

The project uses only Python's standard library. The test suite runs without live archive requests.

Found a problem or missing research scenario? Open an issue with a small **fictional** example and the expected behaviour.

[Installation](INSTALL.md) · [Research methods](ancestor-helper/references/method.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Third-party notices](THIRD-PARTY.md)
