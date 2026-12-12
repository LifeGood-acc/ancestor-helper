<p align="center"><img src="docs/banner.svg" alt="Ancestor Helper" width="100%"></p>

<p align="center"><b>English</b> · <a href="README.de.md">Deutsch</a></p>

**Ancestor Helper turns your AI assistant into a family researcher.** You tell it who you are looking for. It searches archives, reads old records, keeps a research book and shows you what is proven and what is only a guess.

It is not made for one nationality, religion or archive. You talk to it in your own language, and it searches in the language of the records.

> Preview version 0.5.1 · free, MIT license

## Install: just give your AI the link

You do not have to copy any folders. Paste this into an AI program that can work with files on your computer, such as Claude Code or Codex:

```text
Install this skill: https://github.com/LifeGood-acc/ancestor-helper
```

Then start a new chat and say:

```text
Help me find my ancestors.
```

- **Update:** `Update the ancestor helper: https://github.com/LifeGood-acc/ancestor-helper`
- **Needed:** Python 3.9 or newer, nothing else. Your AI checks this.
- **Only an ordinary chat?** Copy the text from the [chat version](ancestor-helper/references/try-it.md). It searches the public web and stores nothing.

*AI assistants: follow [INSTALL.md](INSTALL.md).*

## What it does

| | |
|---|---|
| 🔎 **Searches by itself** | Looks for archives, registers, newspapers and village websites that fit the place and time |
| 🌍 **Knows that names change** | Tries other spellings, languages and scripts, and old and new place names |
| 👨‍👩‍👧‍👦 **Follows the whole family** | Brothers, sisters, children and godparents often lead to the missing parents |
| 📖 **Keeps a research book** | Remembers what was searched, also without success, so nothing is searched twice |
| 📷 **Says how sure each find is** | Best proof: the original read and a picture kept. A concrete register entry with person and date also counts as documented, but as second hand, not as an original read. A volume number alone stays a lead |
| 🌳 **Reads your family tree** | Imports GEDCOM files, the usual format of family tree programs |

## How it works

```mermaid
flowchart LR
    A["You tell what you know"] --> B["It searches"]
    B --> C["It finds a hint"]
    C --> D{"Original readable?"}
    D -->|yes| E["Read it, keep a picture, you confirm"]
    D -->|no| F["Entry with person and date: documented, second hand. Only a volume number: a lead"]
    E --> G["On to the next generation"]
    B -->|nothing found| H["Other names, places, relatives"]
    H --> B
```

Before it starts, it asks six short questions, such as how far back to go and which websites it may use. After that it works on its own.

## For families from anywhere

Borders, languages and offices changed, and every region kept different records. So the helper first asks: **who wrote down people there, at that time?** A few examples of what it can look for:

| Region | Typical records and special points |
|---|---|
| Germany, Austria, Switzerland | Church books, civil registers, family registers, old German handwriting |
| Central and Eastern Europe | Parish books in Latin, Polish, German or Cyrillic, changing borders, resettlement files |
| Italy, Spain, Portugal | Civil registers, parish books, two surnames in Spain |
| Scandinavia | Parish books, household lists, names that change with each generation |
| Great Britain and Ireland | Parish registers, census, probate |
| North America, Australia | Census, passenger lists, naturalisation, newspapers |
| Latin America | Parish books, civil registers, immigration |
| Jewish families | Community and civil registers, Hebrew and Yiddish names, memorial books |
| Turkey and the Middle East | Population registers, older scripts and calendars |
| East and South Asia | Clan and family books, household registers, pilgrimage records |
| Africa | Oral family history, mission and colonial records |

**What to expect:** The helper brings a method, not a database of all archives. How much it finds depends on what is online and open in that country. So far it has been tried mainly on European families.

## What it may and may not do

| Websites | What the helper does |
|---|---|
| 🟢 Clearly allowed | Searches by itself |
| 🟡 Rules are unclear | Searches only if you agree |
| 🔴 Programs forbidden, such as FamilySearch, Ancestry, MyHeritage, Geni or Matricula | Prepares links for you. You can decide otherwise for a single site, at your own risk: it may close your account |

- **Living people:** It does not search for people who may be alive without your yes, and never for addresses, phone numbers or social networks.
- **Passwords and captchas:** It never asks for a password. You log in and solve captchas yourself.
- **Limit:** The script checks these rules, but it cannot force an AI to follow them.

## Your data

The research book stays in a folder on your computer. What you write or send in the chat goes to your AI provider, so please leave out ID and bank papers.

## For developers

| | |
|---|---|
| [`ancestor-helper/SKILL.md`](ancestor-helper/SKILL.md) | Instructions for the AI |
| [`ancestor-helper/references/`](ancestor-helper/references) | Search method, sources, chat version |
| [`ancestor-helper/scripts/helper.py`](ancestor-helper/scripts/helper.py) | Research book and rule check, Python standard library only |
| [`tests/`](tests) | `python3 -I -B -W ignore tests/test_helper.py` |

License: [MIT](LICENSE)
