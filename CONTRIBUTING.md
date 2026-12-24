# Contributing to Ancestor Helper

**English** · [Deutsch](CONTRIBUTING.de.md) · [Overview](README.md)

Thanks for helping improve an open-source genealogy research companion.

## First steps

- Check the English [README](README.md) or [German README](README.de.md).
- Read [the research method](ancestor-helper/references/method.md) and the [skill instructions](ancestor-helper/SKILL.md) before changing research behaviour.
- Use a separate branch and submit a pull request. Keep changes focused and explain the expected behaviour.

## Testing

Python 3.9+ is required. There are no third-party runtime dependencies.

```sh
python3 -I -B tests/test_docs.py
python3 -I -B tests/test_helper.py
```

Use fictional people, reserved example URLs, temporary research books and mocked network responses. Never include actual family records, credentials, private information or database backups in an issue, fixture or pull request.

Add regression tests for changed behaviour, including older research books where relevant. Ensure the assistant's instructions, the chat-only version, and both READMEs remain consistent. Check that changes do not silently grant new source permissions or weaken privacy protections.

## Report a problem

Include the Python version, OS, helper version, steps using a fictional example, and expected versus actual output. Remove names, identifiers, private archive URLs and local paths before sharing.

## Documentation graphics

The SVG files in `docs/` are original project illustrations. Edit the English and German versions together. Keep the text readable on narrow screens and provide descriptive alt text in each README. When changing a feature, also review the [guide](docs/guide.md) and its German version.
