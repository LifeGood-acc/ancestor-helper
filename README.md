**English** · [Deutsch](README.de.md) · [Guide](docs/guide.md) · [Installation](INSTALL.md) · [MIT](LICENSE)

# Ancestor Helper

With Ancestor Helper, your AI assistant can search historical sources for your family and compare records. The local version lets you keep citations, leads and open questions in a research book.

![Ancestor Helper – AI-assisted genealogy](docs/hero-en.svg)

## Try it

**In a chat with web search**, copy the [chat instructions](ancestor-helper/references/try-it.md) below the divider into a new conversation. You can try the method without installing anything. This version has no permanent research book.

**For a local research book**, use an AI assistant that can keep files on your device and run Python 3.9 or later. The script uses only the Python standard library. Give your assistant this prompt.

```text
Install the skill from https://github.com/LifeGood-acc/ancestor-helper following INSTALL.md.
```

Open a new chat. Replace the placeholders. A name plus a place or approximate year is enough.

> Find the parents of [name] from [place], born around [year]. Use standard settings.

With standard settings, the assistant follows strong and uncertain leads using sources that clearly allow access. The assistant may ask you to do a few things by hand. Requests to offices are a last resort. A round lasts 15 minutes. There is no page quota: the assistant may turn pages at a human pace, a few within a few seconds. You can adjust the settings.

## How the local version works

![Who were my great-grandmother’s parents? Give her name and a place or approximate birth year. The AI looks for birth or baptism records and checks the details. The local log keeps sources, conflicting facts and open questions.](docs/workflow-en.svg)

A name in a register is a lead. To check whether the entry belongs to your family, the assistant can compare places, dates and relatives and record conflicting details.

## Continue your research

- **Already have a tree?** Preview a GEDCOM file before importing it. Then check which uncertain link affects the most ancestors.
- **Returning to a question?** The local SQLite book keeps people, questions, citations and conflicting evidence together. The assistant can check which images you have already read.
- **Ready to share?** Review missing evidence and information about people who may be alive. Create an HTML overview or export CSV or GEDCOM files. Back up the database and the `evidence/` folder.

See the [guide](docs/guide.md) for examples of sources, how to assess evidence and how to back up your research book.

## Limits and privacy

The AI searches and interprets records. The Python script manages the book and checks rules. Access depends on your assistant and the archives. The [method](ancestor-helper/references/method.md) accounts for historical borders and languages. Most practical experience comes from European research.

The book stays on your device. Your AI provider may process content you send. Share as little as possible about living people. Do not send identity or banking documents. Handle passwords and captchas yourself. Check the [source access rules](ancestor-helper/references/sources.md) and use manual access where automation is prohibited.

## Project resources

[Install and update](INSTALL.md) · [Skill instructions](ancestor-helper/SKILL.md) · [Contributing and tests](CONTRIBUTING.md) · [Licenses](LICENSES.md) · [Third-party credits](THIRD-PARTY.md)

Use fictional examples in bug reports. The [offline tests](CONTRIBUTING.md) cover the documentation, a standalone copy of the skill and the research book.
