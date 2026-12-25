# Installing Ancestor Helper (for AI assistants)

**English** · [Deutsch](INSTALL.de.md) · [Overview](README.md)

The user gave you this repository and asked you to install or update it. Answer in the user's language.

1. **No durable file access?** Nothing can be installed persistently. Follow the text below the line in [try-it.md](ancestor-helper/references/try-it.md) instead.
2. **Check Python:** `python3 --version` (Windows: `py -3 --version`). It needs 3.9 or newer. Missing? Tell the user; do not install it unasked.
3. **Choose and fetch the version.** If the user gave no preference, use the current `main` branch. It may include changes released versions do not have yet. Clone into a new temporary directory.
   - Default branch: `git clone --depth 1 --branch main https://github.com/LifeGood-acc/ancestor-helper`
   - For a specific [release](https://github.com/LifeGood-acc/ancestor-helper/releases), replace `main` with its tag, for example `v0.8.4`. If that tag is unavailable, report it and stop instead of switching versions.
   - In the checkout, record the revision with `git rev-parse --short HEAD`. Never ask for a password or token.
4. **Copy only the folder `ancestor-helper`** into the personal skill folder of your program. Claude Code: `~/.claude/skills/`. Other programs: look up where yours keeps personal skills.
   - Already there? Compare first. Own changes of the user: show them and ask. Otherwise replace it.
   - Is it a link to another folder? Update that folder, keep the link.
   - An older copy elsewhere, such as a plugin of the same name? Tell the user, do not delete it.
   - Never touch research folders (`research.db`, `evidence`, `backups`).
5. **Verify the installation.** Run `python3 -I -B "<skill folder>/ancestor-helper/scripts/helper.py" --help` and check for the list of commands. Compare the output of `--version` in the installed copy and the checkout. Before removing the checkout, run its tests from the root (`python3 -I -B tests/test_helper.py` and, if present, `python3 -I -B tests/test_docs.py`). On Windows, use `py -3` in place of `python3`. Report any failures before claiming success.
6. **Report the result.** On success, give the version, branch or tag and short commit in two sentences, including how to start a new chat with “Help me find my ancestors.”

Do not start researching yet, and install nothing else.

