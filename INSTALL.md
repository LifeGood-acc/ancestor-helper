# Installing Ancestor Helper (for AI assistants)

The user gave you this repository and asked you to install or update it. Answer in the user's language.

1. **No access to files on the user's computer?** Nothing can be installed. Follow the text below the line in [try-it.md](ancestor-helper/references/try-it.md) instead.
2. **Check Python:** `python3 --version` (Windows: `py -3 --version`). It needs 3.9 or newer. Missing? Tell the user; do not install it unasked.
3. **Get the repository** into a new temporary folder: `git clone --depth 1 https://github.com/LifeGood-acc/ancestor-helper`. Access refused? The repository may be private: the user must be logged in to GitHub with an account that may see it. Never ask for a password or token.
4. **Copy only the folder `ancestor-helper`** into the personal skill folder of your program. Claude Code: `~/.claude/skills/`. Other programs: look up where yours keeps personal skills.
   - Already there? Compare first. Own changes of the user: show them and ask. Otherwise replace it.
   - Is it a link to another folder? Update that folder, keep the link.
   - An older copy elsewhere, such as a plugin of the same name? Tell the user, do not delete it.
   - Never touch research folders (`research.db`, `evidence`, `backups`).
5. **Test:** `python3 -I <skill folder>/ancestor-helper/scripts/helper.py --help` must print the commands. Then delete the temporary folder.
6. **Tell the user** in two sentences: it is installed (version: `VERSION` in `helper.py`), and they can open a new chat and say "Help me find my ancestors."

Do not start researching yet, and install nothing else.
