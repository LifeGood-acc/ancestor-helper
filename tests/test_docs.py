"""Offline checks for the documentation and the installable skill folder."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
# Inline Markdown links and quoted HTML links used in this repository.
LINK = re.compile(r"""\[[^\]\n]*\]\(([^\s)]+)|\b(?:href|src)=["']([^"']+)["']""")


class Documentation(unittest.TestCase):
    def test_local_links(self):
        for page in ROOT.rglob("*.md"):
            for md, html in LINK.findall(page.read_text(encoding="utf-8")):
                url = urlsplit(md or html)
                if url.scheme or url.netloc or not url.path:
                    continue
                with self.subTest(page=page.relative_to(ROOT), link=url.path):
                    path = (page.parent / unquote(url.path)).resolve()
                    self.assertIn(ROOT, [path, *path.parents])
                    self.assertTrue(path.exists(), f"Missing target: {url.path}")

    def test_translated_graphics(self):
        for language, page in (("en", "README.md"), ("de", "README.de.md")):
            text = (ROOT / page).read_text(encoding="utf-8")
            for name in ("hero", "workflow"):
                image = f"docs/{name}-{language}.svg"
                with self.subTest(image=image):
                    self.assertIn(image, text)
                    root = ET.parse(ROOT / image).getroot()
                    self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                    self.assertTrue(root.get("viewBox"))

    def test_standalone_skill(self):
        with tempfile.TemporaryDirectory() as folder:
            skill = shutil.copytree(ROOT / "ancestor-helper", Path(folder) / "ancestor-helper")
            self.assertTrue((skill / "SKILL.md").is_file())
            self.assertTrue((skill / "references" / "sources.json").is_file())
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(skill / "scripts" / "helper.py"), "--help"],
                cwd=folder, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("init", "status", "backup"):
                self.assertIn(name, result.stdout)


if __name__ == "__main__":
    unittest.main()
