"""Run: python3 -I -B tests/test_helper.py   (invented people only, no network)"""
from pathlib import Path
import contextlib, datetime as dt, importlib.util, io, json, multiprocessing, os, sqlite3, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "ancestor-helper", "scripts", "helper.py")
spec = importlib.util.spec_from_file_location("helper", SCRIPT)
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
REAL = H.http_json
T0 = dt.datetime(2026, 12, 10, 12, 0, 0)


def writer(args):
    folder, n = args
    return sum(subprocess.run([sys.executable, "-I", SCRIPT, "--dir", folder, "person-add", "--name", f"W{n}-{i}", "--origin", "t"],
                              capture_output=True).returncode == 0 for i in range(10))


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self.t.name, "b")
        self.clock = T0
        H.now = lambda: self.clock
        self.run_("init")
        self.run_("setting", "leads", "fair")
        self.run_("setting", "setup", "done")

    def tearDown(self):
        self.t.cleanup()

    def run_(self, *a, ok=True):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            H.main(["--dir", self.dir, *map(str, a)])
        r = json.loads(out.getvalue())
        if ok is not None:
            self.assertEqual(r["ok"], ok, r)
        return r

    def code(self, *a):
        return self.run_(*a, ok=False)["code"]

    def later(self, **k):
        self.clock += dt.timedelta(**k)

    def case(self, birth="1850"):
        p = self.run_("person-add", "--name", "Anna Muster", "--origin", "user", "--birth", birth)["id"]
        return self.run_("question-add", "--person", p, "--text", "parents?")["id"]

    def yellow(self, url="https://archive.example/x"):
        return self.run_("source-add", "--name", "Y", "--url", url, "--light", "yellow", "--evidence", "terms not readable")["id"]

    def gate(self, s, q, m="browser"):
        return self.run_("gate", "--source", s, "--question", q, "--method", m, ok=None)

    def expert(self, s):
        self.run_("setting", "mode", "expert", "--user-said-yes")
        self.run_("source-confirm", s, "--user-said-yes")


class Gate(Base):
    def test_red_never(self):
        q = self.case()
        self.run_("setting", "mode", "expert", "--user-said-yes")
        for i, host in enumerate(("www.familysearch.org", "ancestors.familysearch.org", "www.ancestry.de", "www.ancestry.co.uk", "search.ancestry.com", "myheritage.at", "www.geni.com", "data.matricula-online.eu", "FAMILYSEARCH.ORG.", "familysearch.org:443")):
            s = self.run_("source-add", "--name", "x", "--url", f"https://{host}/p{i}", "--light", "green", "--evidence", "https://e.example/", "--terms-read")
            self.assertEqual(s["light"], "red", host)
            self.run_("source-light", s["id"], "green", "--evidence", "https://e.example/", "--terms-read", "--user-said-yes")
            for m in ("api", "browser", "computer"):
                self.assertEqual(self.gate(s["id"], q, m)["code"], "RED", host)
            self.assertEqual(self.code("source-confirm", s["id"], "--user-said-yes"), "NOT_YELLOW")

    def test_yellow_steps(self):
        self.run_("setting", "delay_seconds", 10)
        q, s = self.case(), self.yellow()
        self.assertEqual(self.gate(s, q)["code"], "EXPERT_ONLY")
        self.run_("setting", "mode", "expert", "--user-said-yes")
        self.assertEqual(self.gate(s, q)["code"], "CONFIRM")
        self.assertEqual(self.code("source-confirm", s), "ASK_USER")
        self.run_("source-confirm", s, "--user-said-yes")
        self.assertEqual(self.gate(s, q, "api")["code"], "BROWSER_ONLY")
        self.assertTrue(self.gate(s, q)["ok"])
        self.assertEqual(self.gate(s, q)["code"], "WAIT")
        self.later(seconds=10)
        self.assertTrue(self.gate(s, q)["ok"])
        self.run_("source-revoke", s)
        self.later(seconds=10)
        self.assertEqual(self.gate(s, q)["code"], "CONFIRM")

    def test_unknown_and_recheck(self):
        q = self.case()
        u = self.run_("source-add", "--name", "U", "--url", "https://u.example/")["id"]
        self.assertEqual(self.gate(u, q)["code"], "UNKNOWN")
        s = self.yellow(); self.expert(s)
        self.later(days=31)
        self.assertEqual(self.gate(s, q)["code"], "RECHECK")

    def test_same_site_shares_limits(self):
        self.run_("setting", "delay_seconds", 10)
        q, a, b = self.case(), self.yellow(), self.yellow("https://archive.example/other")
        self.expert(a); self.expert(b)
        self.assertTrue(self.gate(a, q)["ok"])
        self.assertEqual(self.gate(b, q)["code"], "WAIT")
        self.run_("blocked", "--source", a, "--kind", "403")
        self.later(days=1)
        self.assertEqual(self.gate(b, q)["code"], "REFUSED_ONCE")

    def test_day_limit(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("setting", "pages_per_day", 3)
        for _ in range(3):
            self.assertTrue(self.gate(s, q)["ok"]); self.later(seconds=10)
        self.assertEqual(self.gate(s, q)["code"], "DAY_LIMIT")
        self.later(days=1)
        self.assertTrue(self.gate(s, q)["ok"])

    def test_no_day_limit(self):
        self.run_("setting", "delay_seconds", 10)
        q, s = self.case(), self.yellow(); self.expert(s)
        self.assertTrue(self.run_("setting", "pages_per_day", "none")["ok"])
        self.assertEqual(self.code("setting", "delay_seconds", "none"), "BAD_VALUE")
        for _ in range(8):
            self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 10)["pages"], 10)
            self.assertEqual(self.gate(s, q)["code"], "WAIT")
            self.later(seconds=100)
        self.run_("blocked", "--source", s, "--kind", "429")
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")

    def test_429(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.assertEqual(self.run_("blocked", "--source", s, "--kind", "429")["until"], "2026-12-10T12:30:00")
        self.later(minutes=5)
        self.run_("blocked", "--source", s, "--kind", "error")      # must not shorten the pause
        self.later(minutes=20)
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")
        self.later(minutes=6)
        self.assertTrue(self.gate(s, q)["ok"])
        self.assertEqual(self.run_("blocked", "--source", s, "--kind", "429")["until"], "2026-12-11T00:00:00")
        self.assertEqual(self.run_("blocked", "--source", s, "--kind", "429", "--retry-after", 172800)["until"][:10], "2026-12-12")

    def test_captcha(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("blocked", "--source", s, "--kind", "captcha")
        self.later(days=3)
        self.run_("source-light", s, "yellow", "--evidence", "terms not readable")
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")
        self.assertEqual(self.code("captcha-solved", "--source", s), "ASK_USER")
        self.run_("captcha-solved", "--source", s, "--user-said-yes")
        self.assertTrue(self.gate(s, q)["ok"])

    def test_living(self):
        for birth in ("1950", "", "unknown", "BET 1900 AND 1932", "1932", "AFT 1880", "1800s", "1445 AH", "@#DHEBREW@ 1800", "<1800", "nach 1800"):
            q = self.case(birth)
            s = self.yellow(); self.expert(s)
            self.assertEqual(self.gate(s, q)["code"], "LIVING", birth)
            self.assertEqual(self.code("handround", "--question", q, "--sources", s), "LIVING")
        p = self.run_("person-add", "--name", "D", "--origin", "user", "--birth", "1950", "--deceased", "--user-said-yes")["id"]
        q = self.run_("question-add", "--person", p, "--text", "x")["id"]
        self.assertTrue(self.gate(s, q)["ok"])

    def test_normal_dates(self):
        for d in ("Sept 1850", "3 März 1850", "janvier 1850", "b. 1850", "geb. 1850", "1850 or 1851", "FROM 1850 TO 1860", "@#DJULIAN@ 3 MAR 1700", "AD 1850", "05.03.1850", "1850-03-05", "c. 1850", "~1850", "1905 (Meiji 38)"):
            self.assertTrue(H.year_max(d), d)
        for d in ("FROM 1850", "AFT 1850", "1850+", "Muharram 1850"):
            self.assertIsNone(H.year_max(d), d)

    def test_user_says_alive(self):
        q, s = self.case("1925"), self.yellow(); self.expert(s)
        self.run_("person-set", 1, "--field", "deceased", "--value", "-1", "--reason", "alive")
        self.assertEqual(self.gate(s, q)["code"], "LIVING")
        self.assertEqual(self.code("person-set", 1, "--field", "deceased", "--value", "0", "--reason", "x"), "ASK_USER")

    def test_recheck_keeps_methods(self):
        q = self.case()
        s = self.run_("source-add", "--name", "g", "--url", "https://g.example/", "--light", "green", "--evidence", "https://e.example/", "--terms-read", "--methods", "browser")["id"]
        self.run_("source-light", s, "green", "--evidence", "https://e.example/", "--terms-read")
        self.assertTrue(self.gate(s, q)["ok"])

    def test_other_version(self):
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.execute("PRAGMA user_version=9"); db.commit(); db.close()
        self.assertEqual(self.code("status"), "OTHER_VERSION")

    def test_release(self):
        q, s = self.case("1950"), self.yellow(); self.expert(s)
        self.assertEqual(self.code("release", 1, "--reason", "only clue"), "ASK_USER")
        self.run_("release", 1, "--reason", "only clue", "--user-said-yes")
        self.assertTrue(self.gate(s, q)["ok"])
        self.assertEqual(self.run_("find", "anna muster")["hits"][0]["birth"], "1950")
        self.assertNotIn("Anna", Path(self.run_("overview")["file"]).read_text("utf-8"))
        self.assertNotIn("Anna", Path(self.run_("export")["files"][0]).read_text("utf-8-sig"))
        self.run_("release", 1, "--reason", "changed mind", "--undo")
        self.later(seconds=10)
        self.assertEqual(self.gate(s, q)["code"], "LIVING")
        self.run_("person-set", 1, "--field", "birth", "--value", "2015", "--reason", "x")
        self.assertEqual(self.code("release", 1, "--reason", "x", "--user-said-yes"), "MINOR")
        self.run_("person-set", 1, "--field", "deceased", "--value", "-1", "--reason", "x")
        self.assertEqual(self.code("release", 1, "--reason", "x", "--user-said-yes"), "ALIVE")

    def test_95_years(self):
        for birth, alive in (("1931", False), ("1930", False), ("1932", True)):
            self.assertEqual(H.may_be_living(dict(deceased=0, birth=birth, death=None)), alive)

    def test_no_pause_by_default(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        for _ in range(5):
            self.assertTrue(self.gate(s, q)["ok"])
        self.run_("session")                        # search time with no pause: no division by zero
        r = self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 20)
        self.assertEqual(r["pages"], 20)
        self.assertNotIn("seconds apart", r["message"])
        self.assertTrue(self.gate(s, q)["ok"])
        for kind in ("429", "captcha"):             # the site itself still stops the helper
            self.run_("blocked", "--source", s, "--kind", kind)
            self.assertEqual(self.gate(s, q)["code"], "PAUSED")

    def test_pause_is_a_choice(self):
        for v in ("-1", "x", "none"):
            self.assertEqual(self.code("setting", "delay_seconds", "--", v), "BAD_VALUE")
        for v in (0, 1, 10):
            self.run_("setting", "delay_seconds", v)


class Log(Base):
    def test_duplicates(self):
        q, s = self.case(), self.yellow()
        for i in range(20):
            args = ("log", "--question", q, "--source", s, "--result", "not_found", "--years", f"18{i:02}", "--spellings", "Muster, Mustr")
            self.run_(*args)
            args = args[:-1] + ("mustr;MUSTER",)
            self.assertEqual(self.code(*args), "DUPLICATE")
        self.run_(*args, "--again", "new scan")
        self.run_("log", "--question", q, "--source", s, "--result", "unreadable", "--pages", "9")
        self.run_("log", "--question", q, "--source", s, "--result", "not_found", "--pages", "9")

    def test_proof(self):
        q, s = self.case(), self.yellow()
        base = ("log", "--question", q, "--source", s)
        self.assertEqual(self.code(*base, "--result", "found", "--note", "trust me"), "NO_PROOF")
        self.assertEqual(self.code(*base, "--result", "not_found"), "NO_SCOPE")
        self.assertEqual(self.code(*base, "--result", "found", "--link", "javascript:alert(1)"), "BAD_URL")
        link = (*base, "--result", "found", "--link", "https://archive.example/p1")
        self.assertEqual(self.code(*link), "SEEN")
        self.assertEqual(self.code(*link, "--seen", "original"), "NO_IMAGE")
        self.assertEqual(self.code(*link, "--seen", "original", "--why", " "), "NO_IMAGE")
        self.assertEqual(self.code(*link, "--seen", "original", "--why", "x" * (H.NOTE_MAX + 1)), "TOO_LONG")
        self.assertEqual(self.run_("done", "--question", q)["total"], 0)
        out = self.run_(*link, "--seen", "index")
        i = out["id"]
        self.assertIn(f"original {i}", out["message"])
        self.assertEqual(self.run_("status")["leads"], 1)
        self.assertEqual(self.run_("status")["originals_to_read"], {"total": 1, "finds": [i]})
        self.assertEqual(self.run_("done", "--question", q)["searches"][0]["seen"], "index")
        self.assertEqual(self.code("confirm", i), "ASK_USER")
        self.assertEqual(self.code("confirm", i, "--user-said-yes"), "ORIGINAL_FIRST")
        self.assertEqual(self.code("question-close", q, "--answer", "x"), "ORIGINAL_FIRST")
        self.run_("overview"), self.run_("export")
        p = self.png()
        self.assertEqual(self.code("original", i), "NO_IMAGE")
        self.assertEqual(self.code("original", i, "--image", p, "--seen", "index"), "BAD_VALUE")
        self.assertEqual(self.run_("original", i, "--image", p, "--link", "https://archive.example/scan")["level"], "original")
        self.assertEqual(self.code("original", i, "--why", "locked"), "EXISTS")
        self.assertEqual(self.run_("originals")["finds"], [])
        self.assertNotIn("originals_to_read", self.run_("status"))
        self.run_("confirm", i, "--user-said-yes")
        self.assertEqual(self.run_("status")["confirmed"], 1)

    def png(self):
        p = os.path.join(self.t.name, "entry.png")
        Path(p).write_bytes(b"\x89PNG\r\n\x1a\n" + b"x" * 50)
        return p

    def test_original_impossible(self):
        q, s = self.case(), self.yellow()
        base = ("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/p1", "--seen")
        a = self.run_(*base, "index", "--years", "1850")["id"]
        self.assertEqual(self.code("original", a, "--why", "not tried"), "BAD_REASON")
        self.assertEqual(self.code(*base, "index", "--why", "lockedish"), "BAD_REASON")
        self.assertEqual(self.run_("original", a, "--why", "locked")["level"], "index")
        out = self.run_("originals")
        self.assertEqual((out["to_read"], out["finds"][0]["why"]), (0, "locked"))
        self.run_("question-close", q, "--answer", "maybe")
        self.run_("question-reopen", q, "--reason", "x")
        self.assertEqual(self.code("confirm", a, "--user-said-yes"), "ORIGINAL_FIRST")
        b = self.run_(*base, "original", "--why", "forbidden: no pictures", "--years", "1851")["id"]
        self.assertEqual(self.run_("originals")["finds"][1]["level"], "read")
        self.assertEqual(self.run_("original", b, "--image", self.png())["level"], "original")
        c = self.run_(*base, "index", "--years", "1852")["id"]
        self.run_("refute", "search", c, "--reason", "the record says something else")
        self.assertEqual(self.run_("originals")["to_read"], 0)
        self.assertEqual(self.code("original", c, "--why", "locked"), "NOT_FOUND_ENTRY")
        self.assertEqual(self.code("confirm", c, "--user-said-yes"), "REFUTED")
        d = self.run_(*base, "index", "--years", "1853", "--image", self.png())["id"]        # a picture of the index proves nothing
        self.assertEqual(self.code("original", d, "--seen", "original", "--why", "locked"), "NO_IMAGE")
        self.assertEqual(self.code("confirm", d, "--user-said-yes"), "ORIGINAL_FIRST")

    def test_family_and_older_finds(self):
        q, s = self.case(), self.yellow()
        home = next(x["id"] for x in self.run_("source-list", "Family papers")["sources"] if x["name"].startswith("Family papers"))
        a = self.run_("log", "--question", q, "--source", home, "--result", "found", "--note", "aunt says so")["id"]
        self.run_("confirm", a, "--user-said-yes")
        self.assertEqual(self.code("original", a, "--why", "locked"), "BAD_VALUE")
        b = self.run_("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/p", "--seen", "index", "--why", "locked")["id"]
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.execute("DROP TABLE proof"), db.commit(), db.close()
        self.assertEqual(self.run_("status")["originals_to_read"], {"total": 1, "finds": [b]})     # made by an older version: still to be read
        self.assertEqual(self.run_("original", b, "--image", self.png())["level"], "original")

    def test_image_once(self):
        q, s = self.case(), self.yellow()
        p = os.path.join(self.t.name, "a.png")
        Path(p).write_bytes(b"\x89PNG\r\n\x1a\n" + b"x" * 50)
        for page in "12":
            self.run_("log", "--question", q, "--source", s, "--result", "found", "--pages", page, "--image", p, "--seen", "original")
        self.assertEqual(len(os.listdir(os.path.join(self.dir, "evidence"))), 1)
        Path(p).write_bytes(b"\x89PNG\r\n\x1a\n" + b"x" * 1100000)
        self.assertEqual(self.code("log", "--question", q, "--source", s, "--result", "found", "--image", p), "IMAGE_TOO_BIG")

    def test_handround_five(self):
        q = self.case()
        ids = [self.run_("source-add", "--name", f"s{i}", "--url", f"https://s{i}.example/")["id"] for i in range(8)]
        self.run_("log", "--question", q, "--source", ids[0], "--result", "not_found", "--years", "1850")
        r = self.run_("handround", "--question", q, "--sources", *ids)
        self.assertEqual(r["links"][0]["read_before"][0]["years"], "1850")
        self.assertEqual((len(r["links"]), r["left_out"], r["links"][0]["source"]), (5, 3, ids[0]))

    def test_limits_and_history(self):
        q = self.case()
        self.assertEqual(self.code("person-set", 1, "--field", "note", "--value", "x" * (H.NOTE_MAX + 1), "--reason", "t"), "TOO_LONG")
        self.run_("person-set", 1, "--field", "birth", "--value", "1851", "--reason", "read again")
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        self.assertEqual(db.execute("SELECT old,reason FROM history WHERE field='birth'").fetchone(), ("1850", "read again"))
        db.close()
        self.assertEqual(self.code("relate", "parent", 1, 1, "--origin", "x"), "SAME_PERSON")
        b = self.run_("person-add", "--name", "B", "--origin", "x")["id"]
        self.run_("relate", "parent", 1, b, "--origin", "x")
        self.assertEqual(self.code("relate", "parent", b, 1, "--origin", "x"), "CIRCLE")

    def test_output_small(self):
        for i in range(30):
            self.run_("person-add", "--name", f"Same {i}", "--origin", "t")
        r = self.run_("find", "same")
        self.assertEqual((r["total"], len(r["hits"])), (30, 20))

    def test_overview_escapes_and_stays_short(self):
        for i in range(30):
            p = self.run_("person-add", "--name", f"<script>{i}", "--origin", "t", "--birth", "1800")["id"]
            self.run_("question-add", "--person", p, "--text", f"<img src=x>{i}")
        page = Path(self.run_("overview")["file"]).read_text("utf-8")
        self.assertNotIn("<script", page); self.assertNotIn("<img", page); self.assertLess(len(page), 4000)

    def test_csv_formula(self):
        self.run_("person-add", "--name", "=HYPERLINK(1)", "--origin", "t", "--birth", "1800")
        files = self.run_("export")["files"]
        self.assertIn("'=HYPERLINK", Path(files[0]).read_text("utf-8-sig"))


class Files(Base):
    def test_prune(self):
        days = [(dt.date(2026, 12, 10) - dt.timedelta(days=i)).isoformat() for i in range(800)]
        left = sorted(set(days) - set(H.prune(days)), reverse=True)
        self.assertEqual(left[:7], days[:7])
        self.assertLessEqual(len(left), 23)
        self.assertEqual(len({d[:7] for d in left}), 12)

    def test_backup_restore(self):
        self.case()
        self.run_("backup")
        name = [b for b in self.run_("backups")["backups"] if b.startswith("manual")][0]
        self.run_("person-add", "--name", "later", "--origin", "t")
        self.assertEqual(self.code("restore", name), "ASK_USER")
        r = self.run_("restore", name, "--user-said-yes")
        self.assertEqual(self.run_("find", "later")["total"], 0)
        self.run_("restore", r["safety_copy"], "--user-said-yes")
        self.assertEqual(self.run_("find", "later")["total"], 1)

    def test_broken_backup_refused(self):
        bad = os.path.join(self.dir, "backups", "manual-bad.db")
        Path(bad).write_text("no database")
        self.assertEqual(self.code("restore", "manual-bad.db", "--user-said-yes"), "BAD_BACKUP")

    def test_two_writers(self):
        with multiprocessing.get_context("spawn").Pool(6) as pool:
            good = sum(pool.map(writer, [(self.dir, n) for n in range(6)]))
        self.assertEqual(good, 60)
        self.assertEqual(self.run_("status")["persons"], 60)

    def test_interrupted_write(self):
        with self.assertRaises(KeyboardInterrupt):
            with H.Book(self.dir).write() as db:
                H.add_person(db, "half", "t")
                raise KeyboardInterrupt
        self.assertEqual(self.run_("status")["persons"], 0)

    def test_ten_thousand(self):
        q, s = self.case(), self.yellow()
        with H.Book(self.dir).write() as db:
            db.executemany("INSERT INTO search(question,source,scope_key,years,result,at) VALUES(?,?,?,?,?,?)", [(q, s, f"y{i}", f"y{i}", "not_found", "x") for i in range(10000)])
        self.assertEqual(self.run_("status")["searches"], 10000)
        self.assertLess(len(json.dumps(self.run_("done", "--question", q))), 10000)

    def test_gedcom(self):
        p = os.path.join(self.t.name, "t.ged")
        Path(p).write_bytes(("﻿0 HEAD\r\n1 CHAR UTF-8\r\n0 @I1@ INDI\r\n1 NAME Väinö /Mäkelä/\r\n1 BIRT\r\n2 DATE 3 MAR 1880\r\n2 PLAC Grünfeld, Württemberg\r\n"
            "0 @I2@ INDI\r\n1 NAME Liv /Ing/\r\n1 BIRT\r\n2 DATE 1990\r\n2 PLAC Oslo\r\n0 @I3@ INDI\r\n1 NAME Dead /One/\r\n1 DEAT Y\r\n0 @F1@ FAM\r\n1 HUSB @I1@\r\n1 CHIL @I2@\r\n0 TRLR\r\n").encode())
        self.assertEqual(self.run_("gedcom", p)["maybe_living"], 1)
        self.assertEqual(self.run_("status")["persons"], 0)
        for _ in range(2):
            self.run_("gedcom", p, "--save")
        self.assertEqual(self.run_("status")["persons"], 3)
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        self.assertEqual(db.execute("SELECT name,birth,birth_place,deceased FROM person ORDER BY id").fetchall(),
                         [("Väinö Mäkelä", "3 MAR 1880", "Grünfeld, Württemberg", 0), ("Liv Ing", "1990", "Oslo", 0), ("Dead One", None, None, 1)])
        self.assertEqual(db.execute("SELECT kind,a,b FROM relation").fetchall(), [("parent", 1, 2)])
        db.close()
        self.assertTrue(self.run_("family", 1)["children"][0]["maybe_living"])


class Review(Base):
    """One test per finding of the independent review."""
    GED = "0 HEAD\n1 CHAR UTF-8\n{}0 TRLR\n"

    def ged(self, body, name="t.ged", enc="utf-8"):
        p = os.path.join(self.t.name, name)
        with open(p, "wb") as f:
            f.write(self.GED.format(body).encode(enc))
        return p

    def rows(self, sql):
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        try:
            return db.execute(sql).fetchall()
        finally:
            db.close()

    def test_gedcom_death_flags(self):
        body = ""
        for i, (tail, birth) in enumerate((("1 DEAT N", "1995"), ("1 DEAT", "1988"), ("1 BURI", "1990"), ("1 DEAT Y", "1992"), ("1 RESN privacy", "1800"), ("1 DEAT\n2 DATE AFT 1900", "1990"))):
            body += f"0 @I{i}@ INDI\n1 NAME N{i} /X/\n{tail}\n1 BIRT\n2 DATE {birth}\n2 PLAC Home\n"
        self.run_("gedcom", self.ged(body), "--save")
        self.assertEqual(self.rows("SELECT birth,birth_place,death,deceased FROM person ORDER BY id"),
                         [(y, "Home", None, 0) for y in ("1995", "1988", "1990", "1992")] + [(None, None, None, 0), ("1990", "Home", None, 0)])      # the fifth is marked as private in the file
        body = "0 @A@ INDI\n1 NAME A /X/\n1 BIRT\n2 DATE 1950\n1 DEAT\n2 DATE 2001\n0 @B@ INDI\n1 NAME B /X/\n1 CHR\n2 DATE 3 FEB 1741\n2 PLAC Kirche, Ort\n"
        self.run_("gedcom", self.ged(body, "u.ged"), "--save", "--as-new")
        self.assertEqual(self.rows("SELECT birth,birth_place FROM person WHERE name IN('A X','B X')"), [("1950", None), ("3 FEB 1741", "Kirche, Ort")])

    def test_gedcom_new_version(self):
        one = "0 @I1@ INDI\n1 NAME A /X/\n1 BIRT\n2 DATE 1800\n"
        self.run_("gedcom", self.ged(one), "--save")
        r = self.run_("gedcom", self.ged(one.replace("1800", "1801") + "0 @I2@ INDI\n1 NAME B /X/\n"), "--save")
        self.assertEqual((r["new"], r["differs"]), (1, [{"id": 1, "name": "A X"}]))
        self.assertEqual(self.rows("SELECT name,birth FROM person"), [("A X", "1800"), ("B X", None)])

    def test_parents_of_old_people_are_dead(self):
        c = self.run_("person-add", "--name", "Kid", "--origin", "u", "--birth", "1932", "--death", "2016", "--user-said-yes")["id"]
        f = self.run_("person-add", "--name", "Father", "--origin", "u")["id"]
        g = self.run_("person-add", "--name", "Grandfather", "--origin", "u")["id"]
        y = self.run_("person-add", "--name", "Young", "--origin", "u", "--birth", "1980")["id"]
        m = self.run_("person-add", "--name", "Young mother", "--origin", "u")["id"]
        for a, b in ((g, f), (f, c), (m, y)):
            self.assertIn("id", self.run_("relate", "parent", a, b, "--origin", "u"))
        alive = {h["name"]: h["maybe_living"] for n in ("father", "young") for h in self.run_("find", n)["hits"]}
        self.assertEqual(alive, {"Father": False, "Grandfather": False, "Young": True, "Young mother": True})
        self.run_("refute", "relation", self.run_("family", f)["relations"][0]["id"], "--reason", "x")
        self.run_("refute", "relation", 2, "--reason", "x", ok=None)
        self.assertTrue([h for h in self.run_("find", "father")["hits"] if h["id"] == f][0]["maybe_living"])

    def test_children_of_old_people_are_dead(self):
        f = self.run_("person-add", "--name", "Cantor", "--origin", "u", "--birth", "1664", "--death", "1743")["id"]
        c = self.run_("person-add", "--name", "Brother", "--origin", "u")["id"]
        self.run_("relate", "parent", f, c, "--origin", "u")
        self.assertFalse(self.run_("find", "brother")["hits"][0]["maybe_living"])

    def test_gedcom_two_trees(self):
        one = "0 @I1@ INDI\n1 NAME A /X/\n1 BIRT\n2 DATE 1800\n"
        self.run_("gedcom", self.ged(one), "--save")
        p = self.ged(one.replace("A /X/", "Z /Y/"))
        self.assertEqual(self.code("gedcom", p, "--save"), "TREE_EXISTS")
        self.run_("gedcom", p, "--save", "--as-new")
        self.assertEqual(self.run_("status")["persons"], 2)

    def test_gedcom_letters(self):
        body = "0 @I1@ INDI\n1 NAME Jörg /Müller/\n"
        self.assertEqual(self.code("gedcom", self.ged(body, enc="cp1252"), "--save"), "BROKEN_LETTERS")
        p = self.ged(body, enc="cp1252")
        with open(p, "rb+") as f:
            data = f.read().replace(b"UTF-8", b"ANSI"); f.seek(0); f.write(data); f.truncate()
        self.run_("gedcom", p, "--save")
        self.assertEqual(self.rows("SELECT name FROM person"), [("Jörg Müller",)])

    def test_user_must_agree(self):
        self.assertEqual(self.code("setting", "mode", "expert"), "ASK_USER")
        self.assertTrue(self.run_("setting", "pages_per_day", 31)["ok"])
        self.assertEqual(self.code("person-add", "--name", "x", "--origin", "u", "--birth", "1990", "--deceased"), "ASK_USER")
        self.assertEqual(self.code("person-add", "--name", "x", "--origin", "u", "--birth", "1990", "--death", "2000"), "ASK_USER")
        p = self.run_("person-add", "--name", "x", "--origin", "u", "--birth", "1990")["id"]
        for f, v in (("deceased", "1"), ("birth", "1800"), ("death", "2000")):
            self.assertEqual(self.code("person-set", p, "--field", f, "--value", v, "--reason", "t"), "ASK_USER")
        self.assertEqual(self.rows("SELECT birth,death,deceased FROM person"), [("1990", None, 0)])
        s = self.run_("source-add", "--name", "r", "--url", "https://r.example/", "--light", "red")["id"]
        self.assertEqual(self.code("source-light", s, "green", "--evidence", "https://e.example/", "--terms-read"), "ASK_USER")
        self.assertEqual(self.code("source-add", "--name", "g", "--url", "https://g.example/", "--light", "green", "--evidence", "https://e.example/"), "TERMS_NOT_READ")

    def test_death_year(self):
        for death, ok in (("2000", True), ("2050", False), ("AFT 1960", False), ("1940", False)):
            self.assertEqual(not H.may_be_living(dict(deceased=0, birth="1950", death=death)), ok, death)

    def test_green_methods(self):
        q = self.case()
        for m, code in (("api", "API_ONLY"), ("browser", None)):
            s = self.run_("source-add", "--name", m, "--url", f"https://{m}.example/", "--light", "green", "--evidence", "https://e.example/", "--terms-read", "--methods", m)["id"]
            self.assertEqual(self.gate(s, q).get("code"), code)
        self.later(days=31)
        self.assertTrue(self.gate(s, q)["ok"])
        self.later(days=366)
        self.assertEqual(self.gate(s, q)["code"], "RECHECK")

    def test_family_papers(self):
        q = self.case()
        s = self.run_("source-list", "papers")["sources"][0]["id"]
        self.run_("log", "--question", q, "--source", s, "--result", "found", "--note", "Death certificate names father")
        self.assertEqual(self.code("log", "--question", q, "--source", s, "--result", "found"), "NO_PROOF")

    def test_other_entry_red(self):
        q, a, b = self.case(), self.yellow(), self.yellow("https://archive.example/2")
        self.expert(a)
        self.run_("source-light", b, "red")
        self.assertEqual(self.gate(a, q)["code"], "RED")

    def test_refuted_person(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("refute", "person", 1, "--reason", "wrong")
        self.assertEqual(self.gate(s, q)["code"], "REFUTED")
        self.run_("refute", "person", 1, "--reason", "right", "--undo")
        self.assertTrue(self.gate(s, q)["ok"])

    def test_restore_keeps_blocks(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        name = os.path.basename(self.run_("backup")["file"])
        self.gate(s, q)
        self.run_("blocked", "--source", s, "--kind", "403")
        self.run_("restore", name, "--user-said-yes")
        self.assertEqual(self.gate(s, q)["code"], "REFUSED_ONCE")
        self.run_("unblock", "--source", s, "--reason", "x", "--user-said-yes")
        self.run_("restore", name, "--user-said-yes")
        self.run_("blocked", "--source", s, "--kind", "403")        # the first refusal is not forgotten
        self.assertEqual(self.gate(s, q)["code"], "RED")
        self.assertEqual(self.rows("SELECT count(*) FROM visit"), [(1,)])
        self.assertEqual(self.run_("status")["settings"]["mode"], "standard")
        self.assertEqual(self.rows("SELECT count(*) FROM source WHERE confirmed IS NOT NULL"), [(0,)])

    def test_unblock(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("blocked", "--source", s, "--kind", "403")
        self.assertEqual(self.code("unblock", "--source", s, "--reason", "login had ended"), "ASK_USER")
        self.run_("unblock", "--source", s, "--reason", "login had ended", "--user-said-yes")
        self.assertTrue(self.gate(s, q)["ok"])
        self.run_("blocked", "--source", s, "--kind", "403")
        self.assertEqual(self.gate(s, q)["code"], "RED")
        self.assertEqual(self.code("unblock", "--source", s, "--reason", "archive wrote"), "ASK_USER")
        self.run_("unblock", "--source", s, "--reason", "archive wrote", "--user-said-yes")
        self.assertEqual(self.gate(s, q)["code"], "UNKNOWN")
        self.assertEqual(self.code("unblock", "--source", 5, "--reason", "x", "--user-said-yes"), "RED")

    def test_captcha_keeps_pause(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("blocked", "--source", s, "--kind", "429", "--retry-after", 7200)
        self.run_("blocked", "--source", s, "--kind", "captcha")
        self.run_("captcha-solved", "--source", s, "--user-said-yes")
        self.later(minutes=90)
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")

    def test_second_backup(self):
        two = os.path.join(self.t.name, "usb")
        os.mkdir(two)
        Path(two, "2020-01-01.db").write_text("not ours")
        self.case()
        self.run_("setting", "second_backup", two)
        r = self.run_("backup")
        self.assertTrue(r["second"])
        self.assertEqual(sorted(os.listdir(two)), ["2020-01-01.db", "ancestor-helper-backup"])
        self.assertIn("2026-12-10.db", os.listdir(r["second_folder"]))
        self.assertNotIn("reminder", self.run_("status"))
        self.later(days=31)
        self.assertEqual(self.run_("status")["reminder"], "SECOND_BACKUP_OLD")
        os.rename(two, two + "x")
        r = self.run_("backup")
        self.assertEqual(r["warning"], "SECOND_MISSING")
        self.assertTrue(os.path.exists(r["file"]))
        self.run_("setting", "second_backup", "none")
        self.assertEqual(self.run_("status")["reminder"], "NO_SECOND_BACKUP")

    def test_shared_backup_destination_keeps_each_book_and_its_evidence(self):
        import shutil
        target = Path(self.t.name, "shared")
        legacy = target / "ancestor-helper-backup" / "2026-12-10.db"
        legacy.parent.mkdir(parents=True)
        legacy.write_bytes(b"old")
        first = self.dir
        self.run_("setting", "second_backup", target)
        clone = shutil.copytree(first, Path(self.t.name, "copy"))
        separate = Path(self.t.name, "other")
        folders = {}
        for folder, name in [(first, "One"), (clone, "Two"), (separate, "Three")]:
            self.dir = str(folder)
            if folder == separate:
                self.run_("init")
                self.run_("setting", "second_backup", target)
            self.run_("person-add", "--name", name, "--origin", "test")
            Path(folder, "evidence", "same.txt").write_text(name)
            folders[name] = Path(self.run_("backup")["second_folder"])
        self.dir = first
        self.assertEqual(self.run_("backup")["second_folder"], str(folders["One"]))
        self.assertEqual(legacy.read_bytes(), b"old")
        for name, folder in folders.items():
            self.assertEqual(folder.parent, legacy.parent)
            self.assertEqual((folder / "evidence" / "same.txt").read_text(), name)
            db = sqlite3.connect(folder / legacy.name)
            try:
                self.assertEqual(db.execute("SELECT name FROM person").fetchall(), [(name,)])
            finally:
                db.close()

    def test_daily_and_weekly(self):
        self.case()
        self.assertIn("2026-12-10.db", self.run_("backups")["backups"])
        days = [(dt.date(2026, 12, 10) - dt.timedelta(days=i)).isoformat() for i in range(25)]
        left = set(days) - set(H.prune(days))
        self.assertEqual(len({dt.date.fromisoformat(d).isocalendar()[1] for d in left}), 4)

    def test_manual_backups_limited(self):
        for _ in range(14):
            self.run_("backup")
        self.assertEqual(len([b for b in self.run_("backups")["backups"] if b.startswith("manual")]), 10)

    def test_living_hidden(self):
        p = self.run_("person-add", "--name", "Tina Neu", "--origin", "u", "--birth", "3 MAR 1990", "--birth-place", "Kiel")["id"]
        q = self.run_("question-add", "--person", p, "--text", "Tina 1990 parents")["id"]
        self.run_("log", "--question", q, "--source", 1, "--result", "found", "--link", "https://x.example/", "--note", "Tina Neu 1990 Kiel")
        again = self.run_("person-add", "--name", "tina neu", "--origin", "u")
        self.run_("person-set", p, "--field", "birth_place", "--value", "Bonn", "--reason", "t")
        seen = json.dumps(again) + json.dumps(self.run_("find", "tina neu"))
        with open(self.run_("overview")["file"], encoding="utf-8") as f:
            seen += f.read()
        for x in self.run_("export")["files"]:
            with open(x, encoding="utf-8-sig") as f:
                seen += f.read()
        for secret in ("1990", "Kiel", "Bonn"):
            self.assertNotIn(secret, seen)
        self.assertEqual(self.code("export", "--with-living"), "ASK_USER")

    def test_reopen_and_undo(self):
        q = self.case()
        self.run_("question-close", q, "--answer", "found")
        self.run_("question-reopen", q, "--reason", "wrong")
        self.assertEqual(self.run_("status")["open_questions"], 1)
        b = self.run_("person-add", "--name", "B", "--origin", "x")["id"]
        self.run_("relate", "parent", b, 1, "--origin", "x")
        self.run_("refute", "relation", 1, "--reason", "x")
        self.assertEqual(self.run_("family", 1)["parents"], [])
        self.assertEqual(self.code("relate", "parent", b, 1, "--origin", "x"), "WAS_REFUTED")
        self.run_("refute", "relation", 1, "--reason", "x", "--undo")
        self.assertEqual(len(self.run_("family", 1)["parents"]), 1)

    def test_scripts(self):
        self.assertNotEqual(H.norm("किम"), H.norm("कीम"))
        self.assertEqual(H.norm("Mu\u0308ller"), H.norm("müller"))
        self.assertEqual(len(H.norm("שָׁלוֹם").split()), 1)

    def test_bad_image(self):
        q, s = self.case(), self.yellow()
        p = os.path.join(self.t.name, "a.png")
        with open(p, "wb") as f:
            f.write(b"<html>")
        self.assertEqual(self.code("log", "--question", q, "--source", s, "--result", "found", "--image", p), "BAD_IMAGE")

    def test_session_time(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("session")
        self.later(minutes=16)
        self.assertEqual(self.gate(s, q)["code"], "TIME_UP")
        self.later(hours=7)
        self.assertTrue(self.gate(s, q)["ok"])           # an old session never blocks a new day
        self.run_("session"); self.later(minutes=16)
        self.assertEqual(self.gate(s, q)["code"], "TIME_UP")
        self.run_("setting", "minutes", "until_answer")
        self.assertTrue(self.gate(s, q)["ok"])

    def test_world_sources(self):
        names = [s["name"] for s in self.run_("source-list", "Sneek Netherlands")["sources"]]
        self.assertIn("WikiTree", names)
        self.assertNotIn("US National Archives Catalog", names)

    def test_usage_is_json(self):
        self.assertEqual(self.code("nonsense"), "USAGE")

    def test_init_race(self):
        new = os.path.join(self.t.name, "race")
        ps = [subprocess.Popen([sys.executable, "-I", "-B", SCRIPT, "--dir", new, "init"], stdout=subprocess.PIPE) for _ in range(8)]
        for x in ps:
            self.assertTrue(json.loads(x.communicate()[0])["ok"])
        self.assertEqual([f for f in os.listdir(new) if f.endswith(".tmp")], [])


class Net(Base):
    def tearDown(self):
        H.http_json = REAL
        super().tearDown()

    def wt(self, fake):
        H.http_json = fake
        q = self.case()
        return q, self.run_("wikitree", "--question", q, "--last", "Muster", ok=None)

    def test_hits(self):
        _, r = self.wt(lambda u, d: [{"status": 0, "total": 1, "matches": [{"Name": "Muster-1", "BirthDate": "1850-00-00"}]}])
        self.assertEqual(r["hits"][0]["link"], "https://www.wikitree.com/wiki/Muster-1")

    def test_429(self):
        def f(u, d):
            raise H.urllib.error.HTTPError(u, 429, "x", {"Retry-After": "7200"}, None)
        q, r = self.wt(f)
        self.assertEqual(r["code"], "BLOCKED")
        self.later(hours=1)
        self.assertEqual(self.code("wikitree", "--question", q, "--last", "M"), "PAUSED")

    def test_rubbish(self):
        q = self.case()
        for x, code in (([], None), ({}, None), ([{}], None), ([{"matches": [None, {}]}], None), ([{"status": "bad"}], "SOURCE_ERROR")):
            H.http_json = lambda u, d: x
            a = self.run_("wikitree", "--question", q, "--last", "M", ok=None)
            self.assertEqual((a.get("code"), a.get("hits")), (code, None if code else []))
            self.later(seconds=10)

    def test_wikitree_hides_living(self):
        m = lambda n, **k: dict(Name=n, **k)
        _, r = self.wt(lambda u, d: [{"status": 0, "matches": [m("A-1", BirthDate="1990-00-00"), m("A-2"), m("A-3", BirthDate="1950", DeathDate="2000-01-01"), m("A-4", BirthDate="1800")]}])
        self.assertEqual([h["link"][-3:] for h in r["hits"]], ["A-3", "A-4"])
        q = self.case()
        self.later(seconds=10)
        self.assertEqual(self.code("wikitree", "--question", q, "--last", "M", "--birth", "1995"), "LIVING")

    def test_dead_but_recent(self):
        """Real case: born 1932, died 2016 must be searchable; only strangers' years stay closed."""
        p = self.run_("person-add", "--name", "Hans Muster", "--origin", "user", "--birth", "1932", "--death", "2016", "--user-said-yes")["id"]
        q = self.run_("question-add", "--person", p, "--text", "parents?")["id"]
        H.http_json = lambda u, d: [{"status": 0, "matches": []}]
        self.assertTrue(self.run_("wikitree", "--question", q, "--last", "Muster")["ok"])
        self.later(seconds=10)
        self.assertTrue(self.run_("wikitree", "--question", q, "--last", "Muster", "--birth", "1905", "--first", "Vater")["ok"])
        self.later(seconds=10)
        self.assertEqual(self.code("wikitree", "--question", q, "--last", "Muster", "--birth", "1980"), "LIVING")

    def test_403_bans_401_not(self):
        for n, code in ((401, "PAUSED"), (403, "REFUSED_ONCE")):
            def f(u, d):
                raise H.urllib.error.HTTPError(u, n, "x", {}, None)
            q, _ = self.wt(f)
            self.later(seconds=20)
            if n == 401:         # one loading error may be tried again
                self.assertEqual(self.code("wikitree", "--question", q, "--last", "M"), "BLOCKED")
            self.assertEqual(self.code("wikitree", "--question", q, "--last", "M"), code)
            self.later(hours=1)

    def test_no_network_is_no_ban(self):
        def f(u, d):
            raise H.urllib.error.HTTPError(u, 403, "x", {"x-deny-reason": "host_not_allowed"}, None)
        q, r = self.wt(f)
        self.assertEqual(r["code"], "NO_NETWORK")
        H.http_json = lambda u, d: [{"status": 0, "matches": []}]
        self.later(seconds=20)
        self.assertTrue(self.run_("wikitree", "--question", q, "--last", "M")["ok"])

    def test_settle_first(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("setting", "setup", "open")
        self.assertEqual(self.gate(s, q)["code"], "SETUP")
        H.http_json = lambda u, d: self.fail("searched too early")
        self.assertEqual(self.code("wikitree", "--question", q, "--last", "M"), "SETUP")
        self.run_("setting", "setup", "done")
        self.assertTrue(self.gate(s, q)["ok"])

    def test_requests_setting(self):
        self.assertEqual(self.run_("setting")["settings"]["requests"], "last")
        self.run_("setting", "requests", "none")
        self.assertEqual(self.code("setting", "requests", "maybe"), "BAD_VALUE")

    def test_chat_sandbox(self):
        H.TEMPORARY, old = (self.t.name,), H.TEMPORARY
        try:
            self.assertEqual(self.code("init"), "TEMPORARY")
        finally:
            H.TEMPORARY = old

    def test_retry_after_date(self):
        self.assertIsNone(H.wait_seconds("soon"))
        self.assertGreater(H.wait_seconds("Wed, 01 Jan 2070 00:00:00 GMT"), 10 ** 8)


class BookReading(Base):
    def test_pages_count_wait_and_limit(self):
        self.run_("setting", "delay_seconds", 10)
        self.run_("setting", "pages_per_day", 30)
        q, s = self.case(), self.yellow()
        self.expert(s)
        r = self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 20)
        self.assertEqual(r["pages"], 20)
        self.later(seconds=60)
        self.assertEqual(self.gate(s, q)["code"], "WAIT")           # 19 pauses of 10 s, then one more
        self.later(seconds=141)
        self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 50)["pages"], 10)
        self.later(minutes=30)
        self.assertEqual(self.gate(s, q)["code"], "DAY_LIMIT")

    def test_batch_ends_with_search_time(self):
        self.run_("setting", "delay_seconds", 10)
        q, s = self.case(), self.yellow()
        self.expert(s)
        self.run_("setting", "minutes", 1)
        self.run_("session")
        self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 20)["pages"], 7)

    def test_new_day_and_captcha(self):
        q, s = self.case(), self.yellow()
        self.expert(s)
        self.run_("setting", "pages_per_day", 30)
        self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 30)
        self.later(hours=1)
        r = self.gate(s, q)
        self.assertEqual(r["code"], "DAY_LIMIT")
        self.assertIn("do not ask the user", r["instead"].lower())
        self.later(days=1)
        self.run_("blocked", "--source", s, "--kind", "captcha")
        self.assertEqual(self.code("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 5), "PAUSED")
        self.run_("captcha-solved", "--source", s, "--user-said-yes")
        self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 5)["pages"], 5)

    def test_pages_bounds(self):
        q, s = self.case(), self.yellow()
        self.expert(s)
        for n in (0, -1, H.BOOK_PAGES + 1):
            self.assertEqual(self.code("gate", "--source", s, "--question", q, "--method", "browser", "--pages", n), "BAD_VALUE")
        self.assertEqual(self.code("gate", "--source", s, "--question", q, "--method", "api", "--pages", 2), "BAD_VALUE")

    def test_pages_never_open_red(self):
        q = self.case()
        s = [x["id"] for x in self.run_("source-list")["sources"] if x["name"] == "FamilySearch"][0]
        self.run_("setting", "mode", "expert", "--user-said-yes")
        self.assertEqual(self.code("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 20), "RED")

    def test_trouble_stops_a_batch(self):
        q, s = self.case(), self.yellow()
        self.expert(s)
        self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 20)
        self.run_("blocked", "--source", s, "--kind", "403")
        self.later(hours=1)
        self.assertEqual(self.gate(s, q)["code"], "REFUSED_ONCE")

    def test_one_loading_error_does_not_close_a_site(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        err = lambda: self.run_("blocked", "--source", s, "--kind", "error")
        self.assertTrue(err()["retry"])
        self.assertTrue(self.gate(s, q)["ok"])
        self.later(minutes=1)
        self.assertIn("until", err())
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")
        self.later(minutes=6)
        self.assertTrue(self.gate(s, q)["ok"])
        self.assertIn("until", err())               # still broken: rest again at once
        self.later(hours=1)
        self.assertTrue(err()["retry"])


class Leads(Base):
    def test_must_be_settled_first(self):
        d = os.path.join(self.t.name, "fresh")
        self.dir = d
        self.run_("init")
        self.assertEqual(self.code("setting", "setup", "done"), "LEADS")
        self.assertEqual(self.code("setting", "leads", "maybe"), "BAD_VALUE")
        self.run_("setting", "leads", "all")
        self.run_("setting", "setup", "done")
        self.assertEqual(self.run_("status")["settings"]["leads"], "all")
        self.assertNotIn("ask_once", self.run_("status"))

    def test_old_book_is_told_once(self):
        with contextlib.closing(sqlite3.connect(os.path.join(self.dir, "research.db"))) as db, db:
            db.execute("DELETE FROM setting WHERE key='leads'")
        self.assertIn("leads", self.run_("status")["ask_once"])
        self.assertEqual(self.gate(self.yellow(), self.case())["code"], "EXPERT_ONLY")      # still usable


class Notes(Base):
    def test_finds_old_reading(self):
        n = os.path.join(self.t.name, "notes")
        os.makedirs(os.path.join(n, "sub"))
        os.makedirs(os.path.join(n, ".hidden"))
        for f, text in (("a.md", "Musterdorf 1898: to do"), ("sub/b.md", "x\nFilm 1234567 Musterdorf 1898 gelesen, kein Treffer"), (".hidden/c.md", "Musterdorf"), ("d.bin", "Musterdorf")):
            with open(os.path.join(n, f), "w", encoding="utf-8") as h:
                h.write(text)
        r = self.run_("notes", n, "musterdorf", "1234567")
        self.assertEqual((r["total"], r["with_all_words"], r["files_read"]), (1, 1, 2))
        self.assertEqual(self.run_("notes", n, "musterdorf", "1234567", "--any")["total"], 2)
        self.assertEqual((r["hits"][0]["file"], r["hits"][0]["line"]), (os.path.join("sub", "b.md"), 2))
        self.assertEqual(self.run_("notes", n, "nirgends")["total"], 0)

    @unittest.skipIf(os.name == "nt" or hasattr(os, "geteuid") and os.geteuid() == 0, "needs file rights")
    def test_says_what_it_could_not_read(self):
        n = os.path.join(self.t.name, "notes")
        os.makedirs(os.path.join(n, "locked"))
        with open(os.path.join(n, "big.md"), "wb") as h:
            h.truncate(H.NOTES_MAX + 1)
        os.chmod(os.path.join(n, "locked"), 0)
        try:
            self.assertEqual(sorted(self.run_("notes", n, "x")["not_read"]), ["big.md", "locked"])
        finally:
            os.chmod(os.path.join(n, "locked"), 0o700)

    def test_word_start(self):
        n = os.path.join(self.t.name, "notes")
        os.makedirs(n)
        with open(os.path.join(n, "a.md"), "w", encoding="utf-8") as h:
            h.write("Musterin\nKreidal")
        self.assertEqual((self.run_("notes", n, "muster")["total"], self.run_("notes", n, "ida")["total"]), (1, 0))

    def test_bad_input(self):
        self.assertEqual(self.code("notes", os.path.join(self.t.name, "none"), "x"), "NO_FOLDER")
        self.assertEqual(self.code("notes", self.dir, "!!"), "NO_QUERY")

    def write(self, name, text):
        n = os.path.join(self.t.name, "notes")
        os.makedirs(n, exist_ok=True)
        with open(os.path.join(n, name), "w", encoding="utf-8") as h:
            h.write(text)
        return n

    def test_far_apart_is_no_hit(self):
        n = self.write("a.md", "Musterdorf " + "x " * 400 + "orthodox")
        r = self.run_("notes", n, "Musterdorf", "orthodox")
        self.assertEqual((r["with_all_words"], r["total"]), (0, 1))
        n = self.write("b.md", "Musterdorf " + "x " * 400 + "Musterdorf 1898 orthodox")
        r = self.run_("notes", n, "Musterdorf", "orthodox")
        self.assertEqual((r["with_all_words"], r["hits"][0]["file"]), (1, "b.md"))

    def test_heading_and_file_name_count(self):
        n = self.write("musterdorf.md", "# A\n## Orthodox\n1898 gelesen\n# B\n1898 offen")
        self.assertEqual([h["line"] for h in self.run_("notes", n, "musterdorf", "orthodox", "1898")["hits"]], [3])

    def test_accents_and_copies(self):
        n = self.write("a.md", "Lużan 1898")
        self.write("b.md", "Lużan 1898")
        r = self.run_("notes", n, "Luzan")
        self.assertEqual((r["total"], r["with_all_words"], r["hits"][0]["also_in"]), (1, 2, 1))
        n = self.write("c.md", "ЛУЖАНЫ Ґród")
        self.assertEqual(self.run_("notes", n, "лужаны")["total"], 1)

    def test_phrase(self):
        n = self.write("a.md", "Nowak Anna\nAnna Nowak")
        self.assertEqual([h["line"] for h in self.run_("notes", n, "Anna Nowak")["hits"]], [2])

    def test_short_word_is_not_part_of_the_long_one(self):
        n = self.write("a.md", "Janowski 1850")
        self.assertEqual(self.run_("notes", n, "Jan", "Janowski")["with_all_words"], 0)
        n = self.write("b.md", "Jan Janowski 1850")
        self.assertEqual(self.run_("notes", n, "Jan", "Janowski")["hits"][0]["file"], "b.md")

    def test_sentence_over_two_lines(self):
        n = self.write("a.md", "Lużan wurde gelesen,\nAnna Muster fehlt.\n\nNowak\n- Beleg")
        self.assertEqual([h["line"] for h in self.run_("notes", n, "Luzan", "Muster")["hits"]], [1])
        self.assertEqual(self.run_("notes", n, "Nowak", "Beleg")["with_all_words"], 0)

    def test_heading_is_shown(self):
        n = self.write("a.md", "# Teststadt\n\n\nAnna Muster hier")
        self.assertEqual(self.run_("notes", n, "Anna", "Teststadt")["hits"][0]["under"], "teststadt")


class Captcha(Base):
    def test_only_the_freed_browser(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        g = lambda *b: self.run_("gate", "--source", s, "--question", q, "--method", "browser", *b, ok=None)
        own, helper = ("--browser", "own"), ("--browser", "helper")
        self.run_("blocked", "--source", s, "--kind", "captcha", *helper)
        for b in ((), own, helper):
            self.assertEqual(g(*b)["code"], "PAUSED")
        self.assertEqual(self.code("captcha-solved", "--source", s, *own), "ASK_USER")
        self.run_("captcha-solved", "--source", s, *own, "--user-said-yes")
        for b in ((), helper):
            self.assertEqual((g(*b)["code"], g(*b)["free_browsers"]), ("PAUSED", ["own"]))
        self.assertTrue(g(*own)["ok"])
        self.later(seconds=10)
        self.run_("blocked", "--source", s, "--kind", "captcha", *helper)      # again in the other one: own stays free
        self.assertTrue(g(*own)["ok"])
        self.later(seconds=10)
        self.run_("blocked", "--source", s, "--kind", "captcha", *own)
        self.assertEqual(g(*own)["code"], "PAUSED")
        self.run_("captcha-solved", "--source", s, *own, "--user-said-yes")
        self.run_("blocked", "--source", s, "--kind", "captcha")                # unnamed closes all
        self.assertEqual(g(*own)["code"], "PAUSED")
        self.run_("captcha-solved", "--source", s, "--user-said-yes")
        self.assertTrue(g()["ok"])

    def test_other_blocks_hold_in_every_browser(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("blocked", "--source", s, "--kind", "captcha")
        self.run_("captcha-solved", "--source", s, "--browser", "own", "--user-said-yes")
        self.run_("blocked", "--source", s, "--kind", "403", "--browser", "helper")
        self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--browser", "own", ok=None)["code"], "REFUSED_ONCE")

    def test_lock_of_an_older_book(self):
        q, s = self.case(), self.yellow(); self.expert(s)
        self.run_("blocked", "--source", s, "--kind", "captcha")
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.execute("UPDATE host SET captcha='2026-12-10T12:00:00' WHERE captcha IS NOT NULL"); db.commit(); db.close()
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")
        self.run_("captcha-solved", "--source", s, "--browser", "own", "--user-said-yes")
        self.assertEqual(self.gate(s, q)["code"], "PAUSED")


class RedSites(Base):
    FS = 5

    def ready(self):
        q = self.case()
        self.run_("setting", "forbidden_sites", "ask", "--user-said-yes")
        self.run_("source-allow", self.FS, "--user-said-yes")
        return q

    def test_needs_both_words_of_the_user(self):
        q = self.case()
        self.assertEqual(self.code("source-allow", self.FS, "--user-said-yes"), "ASK_USER")
        self.assertEqual(self.code("setting", "forbidden_sites", "ask"), "ASK_USER")
        self.run_("setting", "forbidden_sites", "ask", "--user-said-yes")
        self.assertEqual(self.gate(self.FS, q)["code"], "RED")
        self.assertEqual(self.code("source-allow", self.FS), "ASK_USER")
        self.assertEqual(self.gate(self.FS, q)["code"], "RED")
        self.run_("source-allow", self.FS, "--user-said-yes")
        self.assertEqual(self.gate(self.FS, q, "api")["code"], "BROWSER_ONLY")
        self.assertTrue(self.gate(self.FS, q)["ok"])
        self.later(seconds=10)
        self.assertEqual(self.gate(6, q)["code"], "RED")        # only the one site

    def test_taken_back(self):
        for undo in (("source-revoke", self.FS), ("setting", "forbidden_sites", "never")):
            q = self.ready()
            self.run_(*undo)
            self.assertEqual(self.gate(self.FS, q)["code"], "RED")

    def test_never_forgets_every_yes(self):
        q = self.ready()
        self.run_("setting", "forbidden_sites", "never")
        self.run_("setting", "forbidden_sites", "ask", "--user-said-yes")
        self.assertEqual(self.gate(self.FS, q)["code"], "RED")

    def test_one_403_may_be_an_accident(self):
        q = self.ready()
        self.run_("blocked", "--source", self.FS, "--kind", "403")
        self.assertEqual(self.gate(self.FS, q)["code"], "REFUSED_ONCE")
        self.run_("blocked", "--source", self.FS, "--kind", "403")          # two sessions report the same refusal
        self.assertEqual(self.gate(self.FS, q)["code"], "REFUSED_ONCE")
        self.assertEqual(self.code("unblock", "--source", self.FS, "--reason", "x"), "ASK_USER")
        self.run_("unblock", "--source", self.FS, "--reason", "login had ended", "--user-said-yes")
        self.assertTrue(self.gate(self.FS, q)["ok"])

    def test_shut_out_is_final(self):
        for kind in ("403", "ban"):
            q = self.ready() if kind == "403" else q
            if kind == "403":
                self.run_("blocked", "--source", self.FS, "--kind", kind)
                self.run_("unblock", "--source", self.FS, "--reason", "x", "--user-said-yes")
            self.run_("blocked", "--source", self.FS, "--kind", kind)
            self.assertEqual(self.gate(self.FS, q)["code"], "RED")
            self.assertEqual(self.code("source-allow", self.FS, "--user-said-yes"), "RED")
            self.assertEqual(self.code("unblock", "--source", self.FS, "--reason", "x", "--user-said-yes"), "RED")

    def test_captcha_and_limits_hold(self):
        q = self.ready()
        self.run_("setting", "pages_per_day", 1)
        self.assertTrue(self.gate(self.FS, q)["ok"])
        self.later(seconds=10)
        self.assertEqual(self.gate(self.FS, q)["code"], "DAY_LIMIT")
        self.run_("blocked", "--source", self.FS, "--kind", "captcha")
        self.assertEqual(self.gate(self.FS, q)["code"], "PAUSED")

    def test_living_people_stay_out(self):
        self.ready()
        self.assertEqual(self.gate(self.FS, self.case("1990"))["code"], "LIVING")

    def test_restore_forgets_it(self):
        q = self.ready()
        self.run_("backup")
        self.run_("restore", next(f for f in os.listdir(os.path.join(self.dir, "backups")) if f.startswith("manual")), "--user-said-yes")
        self.assertEqual(self.gate(self.FS, q)["code"], "RED")

    def test_only_red(self):
        self.assertEqual(self.code("source-allow", self.yellow(), "--user-said-yes"), "NOT_RED")


class Books(Base):
    def log(self, *a, result="not_found", place="Musterdorf", years="1898", **k):
        return self.run_("log", "--question", self.q, "--source", 2, "--result", result, "--years", years, "--place", place, "--faith", "kath.", "--record", "Taufen", *a, **k)

    def setUp(self):
        super().setUp()
        self.q = self.case()

    def states(self, *a):
        return [(b["place"], b["years"], b["state"]) for b in self.run_("books", *a)["books"]]

    def test_from_missing_to_read(self):
        self.run_("book-add", "--place", "Musterdorf", "--faith", "kath.", "--record", "Taufen", "--years", "1898")
        self.assertEqual(self.states(), [("Musterdorf", "1898", "open")])
        self.log("--pages", "1-3", "--missing", "ab Mai")
        b = self.run_("books")
        self.assertEqual((b["books"][0]["state"], b["books"][0]["missing"], b["total"]), ("partly", "ab Mai", 1))
        self.log("--complete")
        self.log("--pages", "9", result="unreadable")            # later trouble does not unread it
        b = self.run_("books")
        self.assertEqual((b["books"][0]["state"], "missing" in b["books"][0], b["total"]), ("read", False, 1))

    def test_spelling_is_one_place(self):
        self.log(place="Lużan", years="1898-1900"); self.log("--pages", "x", place="LUZAN", years="1898 – 1900")
        self.assertEqual(self.run_("books", "luzan")["total"], 1)

    def test_filter_and_order(self):
        for p, y in (("B", "1898"), ("A", "1899"), ("A", "1898")):
            self.log(place=p, years=y)
        self.run_("book-add", "--place", "C", "--state", "offline")
        self.assertEqual([x[:2] for x in self.states("--state", "partly")], [("A", "1898"), ("A", "1899"), ("B", "1898")])
        self.assertEqual(self.run_("books")["counts"]["offline"], 1)

    def test_wrong_reading_opens_it_again(self):
        i = self.log("--complete")["id"]
        self.run_("refute", "search", i, "--reason", "wrong page")
        self.assertEqual(self.states()[0][2], "open")
        self.log("--pages", "1")
        self.assertEqual(self.states()[0][2], "partly")

    def test_needs_a_place(self):
        self.assertEqual(self.code("log", "--question", self.q, "--source", 2, "--result", "not_found", "--years", "1898", "--faith", "x"), "NO_PLACE")
        self.assertEqual(self.run_("status")["searches"], 0)
        self.assertEqual(self.code("book-add", "--place", "!!"), "NO_PLACE")
        self.assertEqual(self.code("book-add", "--place", "A", "--link", "javascript:x"), "BAD_URL")
        self.assertEqual(self.code("book-add", "--place", "A", "--search", "99"), "NOT_FOUND")

    def test_failed_log_leaves_nothing(self):
        self.log("--missing", "x" * (H.NOTE_MAX + 1), ok=False)
        self.assertEqual((self.run_("status")["searches"], self.run_("books")["total"]), (0, 0))

    def test_older_book_gets_the_table(self):
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.execute("DROP TABLE book"); db.commit(); db.close()
        self.assertEqual(self.run_("books")["total"], 0)
        self.log()
        self.assertEqual(self.run_("books")["total"], 1)

    def test_read_needs_years(self):
        self.assertEqual(self.code("log", "--question", self.q, "--source", 2, "--result", "found", "--link", "https://e.example/", "--seen", "index", "--place", "A", "--complete"), "NO_SCOPE")
        self.assertEqual(self.code("log", "--question", self.q, "--source", 2, "--result", "not_found", "--years", "1", "--place", "A", "--complete", "--missing", "x"), "BAD_VALUE")
        self.assertEqual(self.code("book-add", "--place", "A", "--state", "read"), "NO_SCOPE")

    def test_gap_found_later(self):
        self.log("--complete")
        self.log("--pages", "5", "--missing", "Blatt 7")
        self.assertEqual((self.states()[0][2], self.run_("books")["books"][0]["missing"]), ("partly", "Blatt 7"))

    def test_untagged_count(self):
        for i in range(3):
            self.log("--pages", i)
        self.run_("log", "--question", self.q, "--source", 2, "--result", "not_found", "--years", "1850")
        self.assertEqual(self.run_("books")["searches_without_book"], 1)

    def test_bad_corrections(self):
        self.log(); self.log(years="1899")
        self.assertEqual(self.code("book-set", 1, "--field", "place", "--value", "!!", "--reason", "r"), "BAD_VALUE")
        self.assertEqual(self.code("book-set", 1, "--field", "missing", "--value", "x" * (H.NOTE_MAX + 1), "--reason", "r"), "TOO_LONG")
        self.assertEqual(self.code("book-set", 2, "--field", "years", "--value", "1898", "--reason", "r"), "EXISTS")

    @unittest.skipIf(os.name == "nt" or hasattr(os, "geteuid") and os.geteuid() == 0, "needs file rights")
    def test_write_protected_old_book(self):
        f = os.path.join(self.dir, "research.db")
        db = sqlite3.connect(f); db.execute("DROP TABLE book"); db.commit(); db.close()
        os.chmod(f, 0o400); os.chmod(self.dir, 0o500)
        try:
            self.assertEqual(self.run_("books")["total"], 0)
        finally:
            os.chmod(self.dir, 0o700); os.chmod(f, 0o600)

    def test_export(self):
        self.log()
        self.assertIn(os.path.join(self.dir, "export", "book.csv"), self.run_("export")["files"])

    def test_correct_by_hand(self):
        self.log()
        self.run_("book-state", 1, "read", "--reason", "r"); self.run_("book-set", 1, "--field", "place", "--value", "X", "--reason", "r")
        self.assertEqual(self.states(), [("X", "1898", "read")])

    def test_overview_shows_books_safely(self):
        self.log("--missing", "<b>x")
        with open(self.run_("overview")["file"], encoding="utf-8") as f:
            page = f.read()
        self.assertIn("Musterdorf", page); self.assertNotIn("<b>x", page)


class Version040(Base):
    """0.4.0: book-sized gates, one-step confirm, robots.txt, howto, owner, hypotheses, find."""

    def test_book_sized_gate(self):
        q, s = self.case(), self.yellow()
        self.expert(s)
        self.run_("setting", "pages_per_day", "none", "--user-said-yes")
        self.assertEqual(self.run_("gate", "--source", s, "--question", q, "--method", "browser", "--pages", 400)["pages"], 400)

    def test_confirm_when_adding(self):
        q = self.case()
        self.run_("setting", "mode", "expert", "--user-said-yes")
        s = self.run_("source-add", "--name", "Y", "--url", "https://archive.example/y", "--light", "yellow", "--evidence", "terms not readable", "--user-said-yes")
        self.assertTrue(s["confirmed"])
        self.assertTrue(self.gate(s["id"], q)["ok"])
        # without the yes it still waits for the user, and a red site is never confirmed this way
        t = self.yellow("https://other.example/z")
        self.assertEqual(self.gate(t, q)["code"], "CONFIRM")
        r = self.run_("source-add", "--name", "FS", "--url", "https://www.familysearch.org/x", "--light", "yellow", "--evidence", "terms not readable", "--user-said-yes")
        self.assertEqual(r["light"], "red")
        self.assertNotIn("confirmed", r)

    def test_robots(self):
        old = H.fetch_text
        try:
            H.fetch_text = lambda url: "User-agent: Googlebot\nDisallow: /all\n\nUser-agent: *\nDisallow: /search\nDisallow: /content/zoom/ # zoom\nCrawl-delay: 1\n\nUser-agent: X\nDisallow: /x\n"
            r = self.run_("source-add", "--name", "R", "--url", "https://robots.example/a", "--check-robots")
            self.assertEqual(r["robots"], {"disallow": ["/search", "/content/zoom/"], "allow": []})
            self.assertIn("do not wait", r["message"])
            # byte order mark, several agents in one group, allow lines, and the helper's own group wins
            H.fetch_text = lambda url: "\ufeffUser-agent: Bot\nUser-agent: *\nDisallow: /\nAllow: /public/\n"
            self.assertEqual(self.run_("source-add", "--name", "R3", "--url", "https://r3.example/a", "--check-robots")["robots"],
                             {"disallow": ["/"], "allow": ["/public/"]})
            H.fetch_text = lambda url: "User-agent: *\nDisallow: /q\n\nUser-agent: ancestor-helper\nDisallow: /\n"
            self.assertEqual(self.run_("source-add", "--name", "R4", "--url", "https://r4.example/a", "--check-robots")["robots"]["disallow"], ["/"])
            def gone(url):
                raise H.urllib.error.HTTPError(url, 404, "nope", {}, None)
            H.fetch_text = gone
            self.assertIn("closes nothing", self.run_("source-add", "--name", "R5", "--url", "https://r5.example/a", "--check-robots")["robots"])
            asked = []
            H.fetch_text = lambda url: asked.append(url) or ""
            r = self.run_("source-add", "--name", "FS", "--url", "https://www.familysearch.org/y", "--check-robots")
            self.assertIn("not checked", r["robots"])
            self.assertEqual(asked, [])
            def boom(url):
                raise OSError("offline")
            H.fetch_text = boom
            r = self.run_("source-add", "--name", "R2", "--url", "https://robots2.example/a", "--check-robots")
            self.assertEqual(r["robots"], "robots.txt not readable")
        finally:
            H.fetch_text = old

    def test_howto_and_owner_in_gate(self):
        q, s = self.case(), self.yellow()
        self.expert(s)
        self.assertEqual(self.code("source-howto", s, "--text", " "), "NO_TEXT")
        self.run_("source-howto", s, "--text", "Use /content/pageview/ID; page IDs rise by 2.")
        self.assertEqual(self.code("question-owner", q), "NO_VALUE")
        self.run_("question-owner", q, "--line", "Murin", "--session", "S1")
        self.run_("question-owner", q, "--session", "S2")
        g = self.gate(s, q)
        self.assertEqual(g["howto"], ["Use /content/pageview/ID; page IDs rise by 2."])
        self.assertEqual(g["owner"], {"line": "Murin", "session": "S2"})
        self.assertEqual(self.run_("done", "--question", q)["owner"]["line"], "Murin")
        self.assertEqual(self.run_("find", "pageview")["hits"][0]["type"], "howto")

    def test_hypotheses(self):
        q, s = self.case(), self.yellow()
        h = self.run_("hypothesis-add", "--question", q, "--text", "Terentius and Wilhelmina are the parents")["id"]
        self.run_("hypothesis-evidence", h, "--side", "for", "--text", "daughter named Wilhelmine")
        v = self.run_("hypothesis-evidence", h, "--side", "against", "--text", "list names father Franz", "--link", "https://archive.example/l")
        self.assertEqual(len(v["evidence_for"]), 1)
        self.assertEqual(v["evidence_against"][0]["link"], "https://archive.example/l")
        self.assertEqual(self.code("hypothesis-set", h, "--status", "proven", "--reason", "sure"), "NO_PROOF")
        self.run_("hypothesis-set", h, "--status", "likely", "--reason", "several hints")
        lst = self.run_("hypotheses", "--question", q)
        self.assertEqual(lst["hypotheses"][0]["status"], "likely")
        self.assertEqual(self.run_("find", "Wilhelmine")["hits"][0]["type"], "evidence")
        self.assertEqual(self.code("hypothesis-evidence", 99, "--side", "for", "--text", "x"), "NOT_FOUND")
        # proven: only with a find of this question, read in the record, and the user's yes
        other = self.run_("question-add", "--person", 1, "--text", "siblings?")["id"]
        o = self.run_("log", "--question", other, "--source", s, "--result", "found", "--link", "https://archive.example/o", "--seen", "original", "--why", "forbidden: no pictures")["id"]
        self.assertEqual(self.code("hypothesis-evidence", h, "--side", "for", "--text", "x", "--search", o), "OTHER_QUESTION")
        i = self.run_("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/i", "--seen", "index", "--years", "1851")["id"]
        self.run_("hypothesis-evidence", h, "--side", "for", "--text", "index says so", "--search", i)
        self.assertEqual(self.code("hypothesis-set", h, "--status", "proven", "--reason", "r"), "NO_PROOF")
        f = self.run_("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/f", "--seen", "original", "--why", "forbidden: no pictures", "--years", "1852")["id"]
        self.run_("hypothesis-evidence", h, "--side", "for", "--text", "baptism names them", "--search", f)
        self.assertEqual(self.code("hypothesis-set", h, "--status", "proven", "--reason", "r"), "ASK_USER")
        done = self.run_("hypothesis-set", h, "--status", "proven", "--reason", "r", "--user-said-yes")
        self.assertEqual(done["status"], "proven")
        self.assertIn("against", done["message"])
        with contextlib.closing(sqlite3.connect(os.path.join(self.dir, "research.db"))) as db:
            hist = db.execute("SELECT count(*) FROM history WHERE tbl='hypothesis'").fetchone()[0]
        self.assertEqual(hist, 2)

    def test_living_hidden_in_hypotheses(self):
        p = self.run_("person-add", "--name", "Lena Lebend", "--origin", "user", "--birth", "1990")["id"]
        q = self.run_("question-add", "--person", p, "--text", "where?")["id"]
        h = self.run_("hypothesis-add", "--question", q, "--text", "Geheim lives in Berlin")["id"]
        self.run_("hypothesis-evidence", h, "--side", "for", "--text", "Geheimzeugnis Wohnort")
        self.run_("hypothesis-set", h, "--status", "likely", "--reason", "Geheimgrund")
        self.assertEqual(self.run_("find", "Geheimzeugnis")["total"], 0)
        self.assertEqual(self.run_("find", "Geheim")["total"], 0)
        self.assertEqual(self.run_("hypotheses")["total"], 0)
        self.run_("export")
        with open(os.path.join(self.dir, "export", "history.csv"), encoding="utf-8-sig") as f:
            self.assertNotIn("Geheimgrund", f.read())

    def test_new_limits(self):
        self.assertEqual((H.NOTE_MAX, H.BOOK_PAGES), (1000, 500))

    def test_find_names_source(self):
        q, s = self.case(), self.yellow()
        self.run_("log", "--question", q, "--source", s, "--result", "not_found", "--years", "1898", "--note", "Rolle 718 read")
        hit = self.run_("find", "718")["hits"][0]
        self.assertEqual((hit["type"], hit["source_name"]), ("search", "Y"))

    def test_api_only_says_how(self):
        q = self.case()
        s = self.run_("source-add", "--name", "G", "--url", "https://api.example/x", "--light", "green", "--evidence", "https://api.example/terms", "--terms-read")["id"]
        r = self.gate(s, q)
        self.assertEqual(r["code"], "API_ONLY")
        self.assertIn(f"source-light {s} green --methods browser", r["instead"])

    def test_old_book_gets_new_tables(self):
        q = self.case()
        path = os.path.join(self.dir, "research.db")
        db = sqlite3.connect(path)
        for t in ("howto", "owner", "evidence", "hypothesis"):
            db.execute(f"DROP TABLE {t}")
        db.commit(), db.close()
        os.chmod(path, 0o444)                       # a read-only old book can still be searched
        try:
            self.assertEqual(self.run_("done", "--question", q)["total"], 0)
            self.assertEqual(self.run_("find", "parents")["total"], 1)
            self.assertEqual(self.run_("hypotheses")["total"], 0)
        finally:
            os.chmod(path, 0o644)
        self.run_("question-owner", q, "--line", "L")       # writable again: the tables come back
        self.assertEqual(self.run_("hypotheses")["total"], 0)


class PublishCheck(Base):
    """0.5.0: nothing unsure goes into an online tree (cases from a real session: [?] names, index-only parents, helper-agent readings)."""

    def setUp(self):
        super().setUp()
        self.s = self.yellow()
        self.child = self.run_("person-add", "--name", "Rosina Widmann", "--origin", "book", "--birth", "1790", "--death", "1843")["id"]
        self.q = self.run_("question-add", "--person", self.child, "--text", "parents?")["id"]

    def parent(self, name):
        p = self.run_("person-add", "--name", name, "--origin", "book", "--birth", "1750", "--death", "1810")["id"]
        self.rel = self.run_("relate", "parent", p, self.child, "--origin", "book")["id"]
        return p

    def shows(self, f):
        self.run_("relation-proof", self.rel, "--search", f)

    def found(self, *extra, link="https://archive.example/f"):
        return self.run_("log", "--question", self.q, "--source", self.s, "--result", "found", "--link", link, *extra)

    def state(self, pid):
        r = self.run_("publish-check", "--person", pid)
        return (r["ready"] and "ready") or r["unsure"][0]["why"]

    def test_question_mark_name_is_never_ready(self):
        m = self.parent("Margaretha Hauser [?]")
        self.assertIn("unsure in name", self.state(m))
        f = self.parent("Anna Catharina Schuh?")
        self.assertIn("unsure in name", self.state(f))

    def test_register_index_parent_is_second_hand(self):
        m = self.parent("Margaretha Reeser")
        self.shows(self.found("--seen", "index", "--index-kind", "register", "--years", "1773")["id"])
        r = self.run_("publish-check", "--person", m)          # church-book index: ready, marked second hand
        self.assertEqual(r["ready"][0].get("second_hand"), True)

    def test_agent_reading(self):
        m = self.parent("Maria Catharina Barkin")
        img = os.path.join(self.t.name, "e.png")
        with open(img, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
        i = self.found("--seen", "original", "--image", img, "--read-by", "agent", "--years", "1831")
        self.assertIn("helper agent", i["message"])
        self.shows(i["id"])
        self.assertEqual(self.code("confirm", i["id"], "--user-said-yes"), "AGENT_READING")
        self.assertIn("read by a helper agent only, not checked yet", self.state(m))
        self.assertIn(i["id"], [f["id"] for f in self.run_("originals")["finds"]])
        img2 = os.path.join(self.t.name, "e2.png")
        with open(img2, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + b"1" * 20)
        self.run_("original", i["id"], "--image", img2)           # read again by the helper itself
        self.run_("confirm", i["id"], "--user-said-yes")
        self.assertEqual(self.state(m), "ready")
        self.assertEqual(self.state(self.child), "ready")

    def test_unsure_note_cannot_be_confirmed(self):
        m = self.parent("Maria Katharina")
        r = self.found("--seen", "original", "--why", "forbidden: no pictures", "--note", "Vater Mütschelknaus [?], Totenbuch sagt Katzenbacher", "--years", "1776")
        self.assertIn("unsure", r)
        self.shows(r["id"])
        self.assertEqual(self.code("confirm", r["id"], "--user-said-yes"), "UNSURE_READING")
        self.assertIn("a reading is marked [?]", self.state(m))

    def test_open_hypothesis_and_evidence_against(self):
        m = self.parent("Margaretha Reeser")
        img = os.path.join(self.t.name, "o.png")
        with open(img, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + b"2" * 20)
        f = self.found("--seen", "original", "--image", img, "--years", "1773")["id"]
        self.run_("confirm", f, "--user-said-yes")
        self.shows(f)
        self.assertEqual(self.state(m), "ready")
        h = self.run_("hypothesis-add", "--question", self.q, "--text", "Reeser line goes on to Johann Georg")["id"]
        self.run_("hypothesis-evidence", h, "--side", "against", "--text", "other baptism says Hauser")
        why = self.state(m)
        self.assertIn(f"hypothesis {h} is not proven", why)
        self.assertIn(f"evidence against hypothesis {h}", why)

    def png(self, name, fill):
        path = os.path.join(self.t.name, name)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + fill * 20)
        return path

    def test_original_by_agent(self):
        m = self.parent("Anna Kreß")
        i = self.found("--seen", "index", "--years", "1834")["id"]
        self.shows(i)
        self.run_("original", i, "--image", self.png("a.png", b"a"), "--read-by", "agent")
        self.assertEqual(self.code("confirm", i, "--user-said-yes"), "AGENT_READING")
        self.assertIn("read by a helper agent only, not checked yet", self.state(m))
        self.run_("overview")                    # a helper-agent find is shown, not a crash
        self.run_("export")
        with open(os.path.join(self.dir, "export", "reader.csv"), encoding="utf-8-sig") as f:
            self.assertIn("agent", f.read())

    def test_no_false_alarms(self):
        for name, place, bad in (("Hans Or", "Frankfurt (Oder)", False), ("Anna ?", "Ulm", True), ("Maria", "Lochizen [?]", True), ("Eva", "vermutlich Ulm", True)):
            p = self.run_("person-add", "--name", name, "--origin", "told by user", "--birth", "1700", "--death", "1760", "--birth-place", place)["id"]
            self.assertEqual(self.state(p) != "ready", bad, (name, place))
        self.assertTrue(H.unsure("Hauser oder Nauser", note=True))
        self.assertFalse(H.unsure("Frankfurt (Oder)"))

    def test_confirm_unsure_says_refute(self):
        r = self.found("--seen", "original", "--why", "forbidden: no pictures", "--note", "Mutter Hauser [?]", "--years", "1843")
        self.assertIn(f"refute search {r['id']}", self.run_("confirm", r["id"], "--user-said-yes", ok=False)["instead"])

    def test_refuted_person_and_old_book(self):
        m = self.parent("Falsch Person")
        self.run_("refute", "person", m, "--reason", "wrong")
        self.assertEqual(self.code("publish-check", "--person", m), "REFUTED")
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        for t in ("relproof", "reader", "evidence", "hypothesis", "howto", "owner"):
            db.execute(f"DROP TABLE {t}")
        db.commit(), db.close()
        path = os.path.join(self.dir, "research.db")
        os.chmod(path, 0o444)
        try:
            self.assertEqual(self.run_("publish-check")["total_unsure"], 1)
        finally:
            os.chmod(path, 0o644)

    def test_many_people_fast(self):
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.executemany("INSERT INTO person(name,origin,birth,death,deceased,created) VALUES(?,?,?,?,1,?)", [(f"P{i}", "book", "1700", "1760", "2026-01-01") for i in range(3000)])
        db.executemany("INSERT INTO question(person,text,created) VALUES(?,?,?)", [(i + 2, "parents?", "2026-01-01") for i in range(3000)])
        db.commit(), db.close()
        t = dt.datetime.now()
        r = self.run_("publish-check")
        self.assertLess((dt.datetime.now() - t).total_seconds(), 10)
        self.assertTrue(r["truncated"])

    def test_clarify_asks_and_takes_answers(self):
        m = self.parent("Margaretha Hauser [?]")
        r = self.found("--seen", "original", "--image", self.png("h.png", b"h"), "--note", "Mutter Hauser [?] oder Nauser", "--years", "1843")
        a = self.found("--seen", "original", "--image", self.png("k.png", b"k"), "--read-by", "agent", "--note", "Barkin", "--years", "1831", link="https://archive.example/k")
        h = self.run_("hypothesis-add", "--question", self.q, "--text", "Munz line: Katzenbacher")["id"]
        self.run_("hypothesis-evidence", h, "--side", "against", "--text", "marriage 1776 says Muetschelknaus")
        c = self.run_("clarify")
        keys = {i["key"]: i for i in c["ask_now"]}
        self.assertEqual(set(keys), {f"search:{r['id']}", f"search:{a['id']}", f"person:{m}", f"hypothesis:{h}"})
        self.assertEqual(keys[f"search:{r['id']}"]["kind"], "reading")
        self.assertTrue(keys[f"search:{r['id']}"]["image"].startswith("evidence/"))
        self.assertEqual(keys[f"search:{a['id']}"]["kind"], "agent")
        # the user reads it: no longer unsure, can be confirmed
        self.assertEqual(self.code("clarify-answer", f"search:{r['id']}", "--reading", "Mutter Reeser"), "ASK_USER")
        self.run_("clarify-answer", f"search:{r['id']}", "--reading", "Mutter Margaretha Reeser", "--user-said-yes")
        self.run_("confirm", r["id"], "--user-said-yes")
        self.run_("clarify-answer", f"person:{m}", "--field", "name", "--value", "Margaretha Reeser", "--user-said-yes")
        # leave the agent reading open: not asked again, still not ready
        self.assertEqual(self.code("clarify-answer", f"search:{a['id']}", "--leave"), "ASK_USER")
        self.run_("clarify-answer", f"search:{a['id']}", "--leave", "--user-said-yes")
        self.assertEqual(self.code("clarify-answer", f"hypothesis:{h}", "--user-said-yes"), "USE_HYPOTHESIS_SET")
        left = {i["key"] for i in self.run_("clarify")["ask_now"]}
        self.assertEqual(left, {f"hypothesis:{h}"})
        self.assertEqual(self.code("confirm", a["id"], "--user-said-yes"), "AGENT_READING")
        self.assertEqual(self.code("clarify-answer", "foo:1", "--leave"), "BAD_VALUE")
        self.run_("refute", "search", a["id"], "--reason", "wrong")
        self.assertEqual(self.code("clarify-answer", f"search:{a['id']}", "--reading", "x", "--user-said-yes"), "NOT_FOUND_ENTRY")

    def test_clarify_hides_living(self):
        alive = self.run_("person-add", "--name", "Lena [?]", "--origin", "user", "--birth", "1990")["id"]
        q = self.run_("question-add", "--person", alive, "--text", "where?")["id"]
        self.run_("log", "--question", q, "--source", self.s, "--result", "found", "--link", "https://archive.example/z", "--seen", "index", "--note", "Wohnort [?]", "--years", "2000")
        self.assertEqual(self.run_("clarify")["total"], 0)

    def test_parked_stays_unsure(self):
        m = self.parent("Margaretha Hauser [?]")
        self.run_("clarify-answer", f"person:{m}", "--leave", "--user-said-yes")
        self.assertNotIn(f"person:{m}", {i["key"] for i in self.run_("clarify")["ask_now"]})
        self.assertIn("unsure in name", self.state(m))
        self.run_("clarify-answer", f"person:{m}", "--field", "name", "--value", "Margaretha Reeser", "--user-said-yes")
        self.run_("person-set", m, "--field", "name", "--value", "Margaretha Reeser [?]", "--reason", "again unsure")
        self.assertIn(f"person:{m}", {i["key"] for i in self.run_("clarify")["ask_now"]})

    def test_only_real_doubts_hold_back(self):
        # a parent from the church-book index, never confirmed: ready, second hand; a link to an unsure reading: held back
        x = self.parent("Johann Martin Widmann")
        i = self.found("--seen", "index", "--index-kind", "register", "--years", "1773")["id"]
        self.shows(i)
        r = self.run_("publish-check", "--person", x)
        self.assertEqual((r["total_unsure"], r["ready"][0].get("second_hand"), len(r["relations_ready"])), (0, True, 1))
        y = self.parent("Johann Georg Reeser")
        u = self.found("--seen", "index", "--note", "Vater Reeser [?]", "--years", "1774", link="https://archive.example/u")["id"]
        self.shows(u)
        r = self.run_("publish-check", "--person", y)
        self.assertEqual(len(r["relations_unsure"]), 1)
        nobody = self.parent("Ohne Beleg")             # no record: retain as a lead
        self.assertIn("no publication-ready source or explicitly user-provided information", self.state(nobody))

    def test_parent_known_from_child_dies_without_asking(self):
        k = self.run_("person-add", "--name", "Michael Kampfl", "--origin", "book")["id"]
        self.run_("person-set", k, "--field", "death", "--value", "bef 1834", "--reason", "marriage 1834 says deceased")
        alive = self.run_("person-add", "--name", "Jung", "--origin", "user", "--birth", "1990")["id"]
        self.assertEqual(self.code("person-set", alive, "--field", "death", "--value", "2000", "--reason", "x"), "ASK_USER")

    def test_living_and_told_by_user(self):
        alive = self.run_("person-add", "--name", "Lena Lebend", "--origin", "user", "--birth", "1990")["id"]
        r = self.run_("publish-check", "--person", alive)
        self.assertEqual(r["unsure"][0]["name"], "living")
        told = self.run_("person-add", "--name", "Otto Murin", "--origin", "told by user", "--birth", "1932", "--deceased", "--user-said-yes")["id"]
        self.assertEqual(self.state(told), "ready")
        overall = self.run_("publish-check")
        self.assertEqual(overall["total_ready"] + overall["total_unsure"], 3)



class QualityRegression(Base):
    def test_standard_setup(self):
        with tempfile.TemporaryDirectory() as t:
            self.dir = os.path.join(t, "book")
            self.run_("init")
            self.assertEqual(self.code("setup-standard"), "ASK_USER")
            setup = self.run_("setup-standard", "--user-said-yes")["settings"]
            self.assertEqual((setup["mode"], setup["leads"], setup["forbidden_sites"]), ("standard", "fair", "never"))
            self.run_("setting", "requests", "none")
            self.assertEqual(self.run_("setup-standard", "--user-said-yes")["settings"]["requests"], "none")

    def test_standard_setup_keeps_partial_choices(self):
        with tempfile.TemporaryDirectory() as t:
            self.dir = os.path.join(t, "book")
            self.run_("init")
            self.run_("setting", "leads", "good")
            self.assertEqual(self.code("setup-standard", "--user-said-yes"), "CUSTOM_SETUP")
            self.assertEqual(self.run_("setting")["settings"]["leads"], "good")
            self.assertEqual(self.run_("setting")["settings"]["setup"], "open")

    def test_unrelated_temp_folder_does_not_block_durable_target(self):
        old = H.TEMPORARY
        try:
            H.TEMPORARY = (os.path.join(self.t.name, "unrelated"),)
            os.mkdir(H.TEMPORARY[0])
            self.dir = os.path.join(self.t.name, "new")
            self.run_("init")
            self.assertTrue(os.path.exists(os.path.join(self.dir, "research.db")))
        finally:
            H.TEMPORARY = old

    def test_impossible_parent_kept_but_not_published(self):
        p = self.run_("person-add", "--name", "Parent", "--birth", "1850", "--death", "1920", "--origin", "told by user")["id"]
        c = self.run_("person-add", "--name", "Child", "--birth", "1830", "--death", "1890", "--origin", "told by user")["id"]
        self.run_("relate", "parent", p, c, "--origin", "told by user")
        view = self.run_("publish-check", "--person", p)
        self.assertEqual(view["total_unsure"], 1)
        self.assertIn("parent was born in or after the child's birth year", view["relations_unsure"][0]["why"])
        self.assertFalse(view["relations_ready"])
        self.assertEqual(self.run_("status")["persons"], 2)

    def test_approximate_year_and_posthumous_child(self):
        p = self.run_("person-add", "--name", "Parent", "--birth", "abt 1800", "--death", "1830", "--origin", "told by user")["id"]
        c = self.run_("person-add", "--name", "Child", "--birth", "1831", "--death", "1890", "--origin", "told by user")["id"]
        self.run_("relate", "parent", p, c, "--origin", "told by user")
        self.assertEqual(len(self.run_("publish-check")["relations_ready"]), 1)

    def test_copied_tree_and_unknown_index_stay_leads(self):
        p = self.run_("person-add", "--name", "Unknown provenance", "--birth", "1850", "--origin", "copied tree")["id"]
        q = self.run_("question-add", "--person", p, "--text", "parents?")["id"]
        sid = self.yellow()
        for year, extra in (("1850", ("--index-kind", "tree")), ("1851", ())):
            self.run_("log", "--question", q, "--source", sid, "--result", "found", "--link", "https://archive.example/item", "--seen", "index", "--years", year, *extra)
        r = self.run_("publish-check")
        self.assertEqual(r["total_ready"], 0)
        self.assertEqual(r["total_unsure"], 1)

    def test_same_years_distinct_volumes(self):
        for volume in ("A-1", "A-2"):
            self.run_("book-add", "--place", "Test Parish", "--record", "births", "--years", "1800-1810", "--volume", volume, "--state", "open")
        self.run_("book-add", "--place", "Test Parish", "--record", "births", "--years", "1800-1810", "--volume", "A-1", "--state", "read")
        books = self.run_("books")["books"]
        self.assertEqual({b["volume"]: b["state"] for b in books}, {"A-1": "read", "A-2": "open"})


class Version060(Base):
    GED = ("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Johann /von der Au/\n1 SEX M\n1 BIRT\n2 DATE 5 MAR 1822\n1 DEAT\n2 DATE 1890\n"
           "0 @I2@ INDI\n1 NAME Eva /Kurz/\n1 SEX F\n1 BIRT\n2 DATE ABT 1825\n1 BURI\n2 DATE 9 MAY 1880\n"
           "0 @I3@ INDI\n1 NAME Karl /von der Au/\n1 SEX M\n1 BIRT\n2 DATE 1 JAN 1850\n2 PLAC K@@stadt\n1 DEAT Y\n"
           "0 @F1@ FAM\n1 HUSB @I1@\n1 WIFE @I2@\n1 CHIL @I3@\n1 MARR\n2 DATE 1 JUN 1848\n2 PLAC Neustadt\n0 TRLR\n")

    def person(self, name, origin="told by user", **k):
        return self.run_("person-add", "--name", name, "--origin", origin, *[x for f, v in k.items() for x in ("--" + f.replace("_", "-"), v)], "--user-said-yes")["id"]

    def ged(self, text, name="t.ged"):
        path = os.path.join(self.t.name, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_short_year_range_is_not_dead_too_early(self):
        for text, year in (("1925-35", 1935), ("1925/26", 1926), ("1905-12", 1912), ("1925-11", 1925), ("1862-03-05", 1862), ("1860-1865", 1865),
                           ("JULIAN 5 MAR 1700", 1700), ("5 MAR 1862", 1862)):
            self.assertEqual(H.year_max(text), year, text)
        self.assertFalse(self.run_("person-add", "--name", "A", "--origin", "x", "--birth", "1925-35")["searchable"])

    def test_exact_year_as_tree_files_write_it(self):
        for text, year in (("5 MAR 1862", 1862), ("MAR 1862", 1862), ("5. März 1862", 1862), ("05.03.1862", 1862), ("@#DJULIAN@ 5 MAR 1700", 1700), ("1862-03-05", 1862),
                           ("ABT 1862", None), ("BEF 1862", None), ("1862-65", None), ("aft 1862", None), ("1862?", None), (None, None)):
            self.assertEqual(H.exact_year(text), year, text)
        self.run_("gedcom", self.ged("0 HEAD\n0 @I1@ INDI\n1 NAME A /B/\n1 BIRT\n2 DATE 5 MAR 1862\n1 DEAT\n2 DATE 7 JAN 1850\n0 TRLR\n"), "--save")
        self.assertIn("death year precedes birth year", self.run_("publish-check")["unsure"][0]["why"])

    def test_mother_checks_and_warning_when_linking(self):
        child = self.person("Kind", birth="1850")
        for k, why in ((dict(birth="1841"), "younger than 12"), (dict(birth="1780", sex="F"), "older than 60"), (dict(birth="1780", sex="M"), "older than 60"), (dict(birth="1820", death="1849", sex="F"), "mother died")):
            r = self.run_("relate", "parent", self.person("P" + k["birth"], **k), child, "--origin", "told by user")
            self.assertEqual(r["warning"], "CONTRADICTION")
            self.assertTrue(any(why in x for x in r["against"]), r)
        self.assertIn("this child now has more than two parents", r["against"])
        ok = self.run_("relate", "parent", self.person("Vater", birth="1820", death="1849", sex="M"), self.person("Zweites", birth="1850"), "--origin", "told by user")
        self.assertNotIn("warning", ok)

    def test_undo_makes_no_circle(self):
        a, b = self.person("A", birth="1800"), self.person("B", birth="1830")
        rel = self.run_("relate", "parent", a, b, "--origin", "x")["id"]
        self.run_("refute", "relation", rel, "--reason", "wrong")
        other = self.run_("relate", "parent", b, a, "--origin", "x")["id"]
        self.assertEqual(self.code("refute", "relation", rel, "--undo", "--reason", "r"), "CIRCLE")
        self.run_("refute", "relation", other, "--reason", "wrong")
        self.run_("refute", "relation", rel, "--undo", "--reason", "r")

    def test_circle_in_tree_file(self):
        body = "0 HEAD\n" + "".join(f"0 @I{i}@ INDI\n1 NAME P{i} /X/\n1 BIRT\n2 DATE 18{i}0\n" for i in (1, 2, 3))
        body += "0 @F1@ FAM\n1 HUSB @I1@\n1 CHIL @I2@\n0 @F2@ FAM\n1 HUSB @I2@\n1 CHIL @I3@\n"
        self.assertEqual(self.run_("gedcom", self.ged(body))["warnings"], [])
        bad = self.ged(body + "0 @F3@ FAM\n1 HUSB @I3@\n1 CHIL @I1@\n")
        self.assertEqual(self.run_("gedcom", bad)["warnings"], ["CIRCLE"])
        self.assertEqual(self.code("gedcom", bad, "--save"), "CIRCLE")

    def test_answer_updates_living_check_of_parents(self):
        child, parent = self.person("Kind", birth="1850?"), self.person("Mutter")
        self.run_("relate", "parent", parent, child, "--origin", "told by user")
        self.assertFalse(self.run_("family", parent)["person"]["maybe_living"])
        self.run_("clarify-answer", f"person:{child}", "--field", "birth", "--value", "1980", "--user-said-yes")
        self.assertTrue(self.run_("family", parent)["person"]["maybe_living"])

    def test_find_with_umlauts_and_refuted(self):
        p = self.person("Anna Müller", birth="1850")
        for word in ("Muller", "Mueller", "müller"):
            self.assertEqual(self.run_("find", word)["total"], 1, word)
        self.person("Jan Novak", birth="1850")
        self.assertEqual(self.run_("find", "Noe")["total"], 0)
        self.assertEqual(self.run_("person-add", "--name", "Anna Mueller", "--origin", "x", "--birth", "1850")["warning"], "SAME_NAME")
        self.run_("refute", "person", p, "--reason", "other family")
        self.assertEqual([h.get("refuted") for h in self.run_("find", "Müller")["hits"]], ["other family", None])

    def test_small_answers(self):
        p = self.person("A", birth="1850")
        self.assertEqual(self.code("question-add", "--person", p, "--text", "  "), "NO_TEXT")
        q = self.run_("question-add", "--person", p, "--text", "parents?")["id"]
        self.run_("question-close", q, "--answer", "yes")
        self.assertTrue(self.run_("question-add", "--person", p, "--text", "parents?")["closed"])
        self.dir = os.path.join(self.t.name, "none")
        self.assertEqual(self.code("backups"), "NO_BOOK")

    def test_robots_groups_of_the_same_robot_count_together(self):
        old = H.fetch_text
        try:
            H.fetch_text = lambda url: "User-agent: *\nDisallow: /a\n\nUser-agent: Bad\nUser-agent: Worse\nDisallow: /\n\nUser-agent: *\nDisallow: /search\nAllow: /a/b\n"
            self.assertEqual(H.robots_rules("https://x.example/"), dict(disallow=["/a", "/search"], allow=["/a/b"]))
        finally:
            H.fetch_text = old

    def test_best_source_first(self):
        for i in range(25):
            self.run_("source-add", "--name", f"A{i}", "--url", f"https://a{i}.example/", "--place", "Germany")
        best = self.run_("source-add", "--name", "City", "--url", "https://city.example/", "--place", "Zürich, Germany")["id"]
        self.assertEqual(self.run_("source-list", "Zurich Germany")["sources"][0]["id"], best)

    def test_overview_is_not_emptied_by_living(self):
        old = self.person("Altvater", birth="1850")
        q = self.run_("question-add", "--person", old, "--text", "Wer war Altvaters Vater")["id"]
        self.run_("log", "--question", q, "--source", 1, "--result", "found", "--note", "ALTFUND")
        for i in range(6):
            p = self.run_("person-add", "--name", f"Neu{i}", "--origin", "x")["id"]
            n = self.run_("question-add", "--person", p, "--text", f"GEHEIM{i}")["id"]
            self.run_("log", "--question", n, "--source", 1, "--result", "found", "--note", "PRIVAT", "--place", "Dorf", "--years", f"190{i}", "--link", f"https://x.example/privat{i}")
        page = Path(self.run_("overview")["file"]).read_text(encoding="utf-8")
        self.assertIn("Wer war Altvaters Vater", page)
        self.assertIn("ALTFUND", page)
        for word in ("GEHEIM", "PRIVAT", "privat"):
            self.assertNotIn(word, page)

    def test_marriage_burial_and_surname_from_tree_file(self):
        self.run_("gedcom", self.ged(self.GED), "--save")
        r = self.run_("family", 1)["relations"]
        self.assertIn(("1 JUN 1848", "Neustadt"), [(x.get("married"), x.get("married_place")) for x in r])
        eva = self.run_("family", 2)["person"]
        self.assertEqual((eva["death"], eva["note"]), ("9 MAY 1880", "Date of death is the burial date."))
        self.run_("gedcom", self.ged("0 HEAD\n0 @I1@ INDI\n1 NAME\n2 GIVN Ida\n2 SURN Lang\n1 BIRT\n2 DATE 1850\n", "u.ged"), "--save", "--as-new")
        self.assertEqual(self.run_("find", "Ida Lang")["total"], 1)

    def test_relate_marriage(self):
        a, b = self.person("A", birth="1820", death="1870"), self.person("B", birth="1825")
        self.run_("relate", "spouse", a, b, "--origin", "told by user", "--date", "1848", "--place", "Neustadt")
        self.assertEqual(self.run_("family", b)["relations"][0]["married"], "1848")
        self.assertTrue(self.run_("publish-check")["relations_ready"])
        r = self.run_("relate", "spouse", a, b, "--origin", "told by user", "--date", "1880")
        self.assertEqual(r["against"], ["married after the year of death"])
        self.assertFalse(self.run_("publish-check")["relations_ready"])
        self.assertEqual(self.code("relate", "parent", a, b, "--origin", "x", "--date", "1848"), "BAD_VALUE")

    def test_gedcom_date(self):
        for text, want in (("1862", "1862"), ("1862-03-05", "5 MAR 1862"), ("1862-03", "MAR 1862"), ("1905-12", "BET 1905 AND 1912"), ("1850-55", "BET 1850 AND 1855"), ("5. März 1862", "INT 1862 (5. März 1862)"), ("um 1850 (Kirchenbuch)", "INT 1850 (um 1850 Kirchenbuch)"), ("abt 1862", "ABT 1862"), ("ca. 1862", "ABT 1862"),
                           ("bef 1862-03-05", "BEF 5 MAR 1862"), ("1860-1865", "BET 1860 AND 1865"), ("1905 (Meiji 38)", "INT 1905 (Meiji 38)"), ("BET 1860 AND 1865", "BET 1860 AND 1865"),
                           ("@#DJULIAN@ 5 MAR 1700", "@#DJULIAN@ 5 MAR 1700"), ("im Winter", "(im Winter)"), ("", None)):
            self.assertEqual(H.ged_date(text), want, text)

    def test_long_line_comes_back_whole(self):
        text = "a@b c " * 120
        lines = H.ged_line(1, "NOTE", text)
        self.assertTrue(all(len(x) < 255 for x in lines))
        self.assertEqual("".join(x.split(" ", 2)[2] for x in lines).replace("@@", "@"), " ".join(text.split()))

    def test_long_name_and_place_come_back_whole(self):
        name, place = "Anna " + "Maria Josefa " * 20 + "Muster", ", ".join(f"Ort{i}@x" for i in range(60))
        self.person(name, surname="Muster", birth="1850", birth_place=place)
        r = self.run_("gedcom-export")
        self.assertIn("2 CONC ", Path(r["file"]).read_text(encoding="utf-8"))
        back = H.read_gedcom(r["file"])[0]["@I1@"]
        self.assertEqual((back["name"], back["surname"], back["birth_place"]), (name, "Muster", place))
        other = self.ged("0 HEAD\n0 @I1@ INDI\n1 NAME A /B/\n1 BIRT\n2 DATE 1850\n2 PLAC Neu\n3 CONC stadt, \n3 CONC Land\n3 CONT Kreis\n1 NOTE x\n2 CONC y\n1 SEX F\n")
        self.assertEqual([H.read_gedcom(other)[0]["@I1@"][k] for k in ("birth_place", "sex")], ["Neustadt, Land Kreis", "F"])

    def test_nobody_comes_back_to_life(self):
        """What the book can judge, it can also judge after an export and import."""
        for text in ("1850-55", "1905-12", "1925/26", "5. März 1862", "um 1850 (Kirchenbuch)", "1850?", "1862-03", "5.3.1862", "vers 1850", "bis 1850", "aft 1850", "im Winter", "1905 (Meiji 38)"):
            self.assertEqual(H.year_max(H.ged_date(text)), H.year_max(text), text)
        self.person("Vater Alt", birth="1850-55", birth_place="Dorf")
        r = self.run_("gedcom-export")
        self.assertEqual(self.run_("gedcom", r["file"])["maybe_living"], 0)

    def test_undated_mother_keeps_her_data(self):
        body = ("0 HEAD\n0 @I1@ INDI\n1 NAME Eva /Kurz/\n1 BIRT\n2 PLAC Dorf\n0 @I2@ INDI\n1 NAME Ida /Lang/\n1 BIRT\n2 DATE 1850\n0 @I3@ INDI\n1 NAME Neu /Lang/\n1 BIRT\n2 PLAC Geheim\n"
                "0 @F1@ FAM\n1 WIFE @I1@\n1 CHIL @I2@\n0 @F2@ FAM\n1 WIFE @I3@\n")
        self.assertEqual(self.run_("gedcom", self.ged(body), "--save")["maybe_living"], 1)
        self.assertEqual(self.run_("family", 1)["person"]["birth_place"], "Dorf")
        self.assertNotIn("birth_place", self.run_("family", 3)["person"])

    def test_export_and_import_again(self):
        self.run_("gedcom", self.ged(self.GED), "--save")
        self.assertEqual(self.code("gedcom-export"), "NOTHING_READY")
        r = self.run_("gedcom-export", "--all")
        self.assertEqual((r["persons"], r["families"], r["surname_guessed"]), (3, 1, 0))
        text = Path(r["file"]).read_text(encoding="utf-8")
        self.assertIn("1 NAME Johann /von der Au/", text)
        self.assertEqual(text.count("NOT PROVEN"), 3)
        a, b = H.read_gedcom(self.ged(self.GED)), H.read_gedcom(r["file"])
        for k in ("name", "surname", "birth", "birth_place", "death", "sex", "deceased"):
            self.assertEqual([p.get(k) for p in a[0].values()], [p.get(k) for p in b[0].values()], k)
        self.assertEqual([(len(f["par"]), len(f["kids"]), f["married"], f["married_place"]) for f in b[1].values()], [(2, 1, "1 JUN 1848", "Neustadt")])

    def test_christening_and_burial_are_not_exported_as_birth_and_death(self):
        body = ("0 HEAD\n0 @I1@ INDI\n1 NAME Eva /Kurz/\n1 CHR\n2 DATE 3 FEB 1825\n2 PLAC Dom\n1 DEAT\n2 PLAC Neustadt\n1 BURI\n2 DATE 9 MAY 1880\n"
                "0 @I2@ INDI\n1 NAME Ida /Lang/\n1 BIRT\n2 DATE 1820\n1 CHR\n2 DATE 1821\n2 PLAC Dom\n1 DEAT\n2 DATE 1879\n1 BURI\n2 DATE 1880\n0 TRLR\n")
        self.run_("gedcom", self.ged(body), "--save")
        path = self.run_("gedcom-export", "--all")["file"]
        text = Path(path).read_text(encoding="utf-8")
        self.assertIn("1 NAME Eva /Kurz/\n1 CHR\n2 DATE 3 FEB 1825\n2 PLAC Dom\n1 DEAT\n2 PLAC Neustadt\n1 BURI\n2 DATE 9 MAY 1880\n", text)
        self.assertIn("1 NAME Ida /Lang/\n1 BIRT\n2 DATE 1820\n1 CHR\n2 PLAC Dom\n1 DEAT\n2 DATE 1879\n", text)
        again = H.read_gedcom(path)[0]
        self.assertEqual([p.get("note") for p in again.values()], [p.get("note") for p in H.read_gedcom(self.ged(body))[0].values()])
        self.run_("person-set", 1, "--field", "death", "--value", "1880-05-09", "--reason", "same day, other form")
        self.assertIn("1 BURI\n2 DATE 9 MAY 1880", Path(self.run_("gedcom-export", "--all")["file"]).read_text(encoding="utf-8"))
        self.run_("person-set", 1, "--field", "death", "--value", "1880-05-06", "--reason", "death record")
        text = Path(self.run_("gedcom-export", "--all")["file"]).read_text(encoding="utf-8")
        self.assertIn("1 DEAT\n2 DATE 6 MAY 1880\n2 PLAC Neustadt", text)
        self.assertNotIn("BURI", text)
        self.assertIn("1 CHR\n2 DATE 3 FEB 1825", text)

    def test_export_only_ready_with_sources(self):
        father, child, lead = self.person("Karl Alt", birth="1820", sex="M"), self.person("Anna Alt", birth="1850", sex="F"), self.person("Fremd Lead", origin="some tree", birth="1790")
        self.run_("relate", "parent", father, child, "--origin", "told by user")
        self.run_("relate", "parent", lead, father, "--origin", "some tree")
        q, s = self.run_("question-add", "--person", child, "--text", "parents?")["id"], self.yellow()
        self.run_("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/p/1", "--seen", "index", "--index-kind", "register")
        r = self.run_("gedcom-export")
        text = Path(r["file"]).read_text(encoding="utf-8")
        self.assertEqual((r["persons"], r["left_out"], r["surname_guessed"]), (2, 1, 2))
        self.assertNotIn("Lead", text)
        self.assertNotIn("NOT PROVEN", text)
        self.assertIn("2 PAGE https://archive.example/p/1\n2 QUAY 2\n2 NOTE Not read in the record itself: register", text)
        self.assertIn(f"0 @F1@ FAM\n1 HUSB @I{father}@\n1 CHIL @I{child}@", text)
        self.assertIn("parent link to Fremd Lead", Path(self.run_("gedcom-export", "--all")["file"]).read_text(encoding="utf-8"))

    def test_export_hides_living_and_their_records(self):
        mother = self.person("Clara Muster", birth="1900", death="1970", sex="F")
        child = self.run_("person-add", "--name", "Geheim Muster", "--origin", "told by user", "--birth", "1960")["id"]
        rel = self.run_("relate", "parent", mother, child, "--origin", "told by user")["id"]
        self.run_("relate", "spouse", mother, child, "--origin", "x", "--date", "1999", "--place", "Privatort", ok=True)
        q, s = self.run_("question-add", "--person", child, "--text", "parents?")["id"], self.yellow()
        f = self.run_("log", "--question", q, "--source", s, "--result", "found", "--link", "https://archive.example/geheim", "--seen", "index", "--index-kind", "register")["id"]
        self.run_("relation-proof", rel, "--search", f)
        self.assertEqual(self.code("gedcom-export", "--with-living", "--user-said-yes"), "BAD_VALUE")
        self.assertEqual(self.code("gedcom-export", "--all", "--with-living"), "ASK_USER")
        for args in ((), ("--all",)):
            text = Path(self.run_("gedcom-export", *args)["file"]).read_text(encoding="utf-8")
            for word in ("Geheim", "geheim", "1960", "Privatort", "1999"):
                self.assertNotIn(word, text)
        self.assertIn("1 NAME Living\n1 RESN privacy", text)
        files = self.run_("export")["files"]
        for word in ("Geheim", "geheim", "Privatort"):
            for path in files:
                self.assertNotIn(word, Path(path).read_text(encoding="utf-8-sig"), path)
        self.assertIn("Geheim", Path(self.run_("gedcom-export", "--all", "--with-living", "--user-said-yes")["file"]).read_text(encoding="utf-8"))

    def test_unproven_link_of_a_living_person_is_marked(self):
        parent = self.person("Clara Muster", birth="1900", death="1970")
        for name, birth in (("Geheim Muster", "1960"), ("Geheim Partner", "1950")):
            self.run_("person-add", "--name", name, "--origin", "told by user", "--birth", birth)
        self.run_("relate", "parent", parent, 2, "--origin", "some tree")
        self.run_("relate", "parent", 2, 3, "--origin", "some tree")
        text = Path(self.run_("gedcom-export", "--all")["file"]).read_text(encoding="utf-8")
        self.assertIn("1 NAME Living\n1 RESN privacy\n1 NOTE NOT PROVEN: parent link to Clara Muster\n", text)
        self.assertIn("1 NOTE NOT PROVEN: parent link to a person who may be alive\n", text)
        for word in ("Geheim", "1960", "1950"):
            self.assertNotIn(word, text)

    def test_csv_has_hypotheses(self):
        q = self.case()
        h = self.run_("hypothesis-add", "--question", q, "--text", "X is the father")["id"]
        self.run_("hypothesis-evidence", h, "--side", "for", "--text", "same house")
        names = {os.path.basename(f): Path(f).read_text(encoding="utf-8-sig") for f in self.run_("export")["files"]}
        self.assertIn("X is the father", names["hypothesis.csv"])
        self.assertIn("same house", names["evidence.csv"])

    def test_ancestors_and_gaps(self):
        me = self.run_("person-add", "--name", "Ich", "--origin", "told by user")["id"]
        mother, grandfather, rival, lead = (self.person(n, birth=b, sex=s) for n, b, s in (("Mutter", "1900", "F"), ("Opa", "1870", "M"), ("Rivale", "1871", "M"), ("Uroma", "1840", "F")))
        self.run_("relate", "parent", mother, me, "--origin", "told by user")
        self.run_("relate", "parent", rival, mother, "--origin", "a tree")
        self.run_("relate", "parent", grandfather, mother, "--origin", "told by user")
        self.run_("relate", "parent", lead, grandfather, "--origin", "a tree")
        q = self.run_("question-add", "--person", mother, "--text", "mother?")["id"]
        r = self.run_("ancestors", me)
        self.assertEqual([(p["number"], p["name"], p.get("link")) for p in r["ancestors"]],
                         [(1, "Ich", None), (3, "Mutter", "supported"), (6, "Opa", "supported"), (13, "Uroma", "unproven")])
        self.assertEqual(r["ancestors"][1]["other_parents"], [rival])
        self.assertEqual([(g["name"], g["missing"]) for g in r["gaps"]], [("Ich", "father"), ("Mutter", "mother"), ("Opa", "father"), ("Uroma", "parents")])
        self.assertEqual(r["gaps"][1]["questions"], [q])
        self.assertEqual(r["generations"][0], dict(generation=1, known=1, possible=2))
        self.assertEqual(self.run_("ancestors", me, "--generations", 1)["total"], 2)

    def test_parent_without_sex_makes_room(self):
        for n, order in enumerate((("", "M"), ("M", ""), ("", "F"), ("F", ""), ("", ""), ("M", "F"), ("F", "M"))):
            child = self.person(f"Kind{n}", birth="1850")
            for i, sex in enumerate(order):
                self.run_("relate", "parent", self.person(f"P{n}{i}", birth="1820", **({"sex": sex} if sex else {})), child, "--origin", "told by user")
            r = self.run_("ancestors", child, "--generations", 1)
            self.assertEqual((r["total"], r["gaps"], r["ancestors"][0].get("other_parents")), (3, [], None), order)
            for sex, number in (("M", 2), ("F", 3)):
                if sex in order:
                    self.assertEqual({p["name"]: p["number"] for p in r["ancestors"]}[f"P{n}{order.index(sex)}"], number, order)

    def test_book_of_the_last_version(self):
        """A research book made by 0.5.1 has no surname and no marriage columns."""
        self.case()
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        db.executescript("ALTER TABLE person DROP COLUMN surname; ALTER TABLE relation DROP COLUMN married; ALTER TABLE relation DROP COLUMN married_place;"
                         if sqlite3.sqlite_version_info >= (3, 35) else "")
        db.close()
        b = self.person("B", birth="1850")
        self.run_("relate", "spouse", 1, b, "--origin", "told by user", "--date", "1870")
        self.assertEqual(self.run_("family", b)["relations"][0]["married"], "1870")


class LessAsking(Base):
    """0.7.0: ask once before a long search, no invented limits, take over the work of helper agents."""
    def red(self, url="https://www.ancestry.de/"):
        return self.run_("source-add", "--name", "R", "--url", url)["id"]

    def copy(self, name="w"):
        import shutil
        there = os.path.join(self.t.name, name)
        shutil.copytree(self.dir, there)
        return there

    def there(self, folder, *a, ok=True):
        mine, self.dir = self.dir, folder
        try:
            return self.run_(*a, ok=ok)
        finally:
            self.dir = mine

    def picture(self, tail=b"x"):
        f = os.path.join(self.t.name, f"p{len(tail)}.jpg")
        Path(f).write_bytes(b"\xff\xd8\xff" + tail)
        return f

    def test_preflight_lists_everything_at_once(self):
        y, r = self.yellow(), self.red()
        u = self.run_("source-add", "--name", "U", "--url", "https://new.example/")["id"]
        o = self.run_("preflight")
        self.assertFalse(o["start_now"])
        self.assertEqual([e["id"] for e in o["ask_user"]], [y])
        self.assertIn(r, [e["id"] for e in o["left_to_user"]])          # the user never wanted to decide about such sites: not raised again
        self.assertIn(u, [e["id"] for e in o["look_up"]])
        self.run_("setting", "forbidden_sites", "ask", "--user-said-yes")
        o = self.run_("preflight", "--sources", y, r)
        self.assertEqual([e["id"] for e in o["ask_user"]], [y, r])
        self.assertIn("closed for good", o["ask_user"][1]["why"])
        self.run_("setting", "mode", "expert", "--user-said-yes")
        self.run_("source-confirm", y, "--user-said-yes")
        self.run_("source-allow", r, "--user-said-yes")
        self.assertTrue(self.run_("preflight", "--sources", y, r)["start_now"])

    def test_preflight_shows_the_only_limits(self):
        q, y = self.case(), self.yellow()
        self.expert(y)
        self.run_("setting", "pages_per_day", "none", "--user-said-yes")
        self.assertEqual(self.run_("gate", "--source", y, "--question", q, "--method", "browser", "--pages", 400)["pages"], 400)
        o = self.run_("preflight")
        self.assertEqual(o["limits"]["pages_per_day"], "none")
        self.assertEqual(o["pages_read"]["archive.example"], {"today": 400, "total": 400})
        self.assertIn("Never invent another", o["message"])

    def test_one_yes_for_several_sources(self):
        a, b = self.yellow(), self.yellow("https://second.example/")
        self.assertEqual(self.code("source-confirm", a, b), "ASK_USER")
        self.assertEqual(self.run_("source-confirm", a, b, "--user-said-yes")["ids"], [a, b])
        r = self.red()
        self.assertEqual(self.code("source-confirm", a, r, "--user-said-yes"), "NOT_YELLOW")        # never slips in with the others

    def test_new_sources_all(self):
        q = self.case()
        self.assertEqual(self.code("setting", "new_sources", "all"), "ASK_USER")
        self.run_("setting", "new_sources", "all", "--user-said-yes")
        late = self.yellow("https://found-later.example/")
        self.assertTrue(self.gate(late, q)["ok"])
        self.later(days=40)
        self.assertTrue(self.gate(late, q)["ok"])                       # no second round of questions after 30 days
        self.assertEqual(self.gate(self.red(), q)["code"], "RED")       # sites that forbid programs are a decision of their own
        self.run_("setting", "new_sources", "ask")
        self.assertEqual(self.gate(self.yellow("https://third.example/"), q)["code"], "CONFIRM")

    def test_blocks_still_count_with_new_sources_all(self):
        q = self.case()
        self.run_("setting", "new_sources", "all", "--user-said-yes")
        y = self.yellow()
        self.run_("blocked", "--source", y, "--kind", "ban")
        self.assertEqual(self.gate(y, q)["code"], "RED")

    def test_merge_takes_over_work(self):
        q, y = self.case(), self.yellow()
        self.expert(y)
        w = self.copy()
        self.later(minutes=5)
        self.there(w, "gate", "--source", y, "--question", q, "--method", "browser", "--pages", 3)
        n = self.there(w, "person-add", "--name", "Karl Neu", "--origin", "baptism 1850", "--birth", "1820")["id"]
        self.there(w, "relate", "parent", n, 1, "--origin", "baptism 1850")
        nq = self.there(w, "question-add", "--person", n, "--text", "parents of Karl?")["id"]
        s2 = self.there(w, "source-add", "--name", "Z", "--url", "https://z.example/", "--light", "yellow", "--evidence", "terms not readable", "--user-said-yes")["id"]
        f = self.there(w, "log", "--question", nq, "--source", s2, "--result", "found", "--seen", "original", "--image", self.picture(), "--link", "https://z.example/1", "--place", "Dorf", "--record", "births", "--years", "1820")["id"]
        self.there(w, "log", "--question", q, "--source", y, "--result", "not_found", "--years", "1851")
        self.there(w, "source-howto", y, "--text", "pages count from the left")
        self.there(w, "hypothesis-add", "--question", nq, "--text", "Hypothesis: from Stadt")
        self.later(minutes=5)
        self.run_("person-add", "--name", "Someone Else", "--origin", "user", "--birth", "1800")       # this book went on meanwhile: same numbers, other people
        o = self.run_("merge", w)
        self.assertEqual({k: v for k, v in o["new"].items() if v}, dict(person=1, relation=1, question=1, source=1, search=2, book=1, howto=1, hypothesis=1))
        self.assertEqual(o["images"], 1)
        fam = self.run_("family", 1)
        self.assertEqual(fam["parents"][0]["name"], "Karl Neu")
        self.assertEqual([x["name"] for x in self.run_("source-list", "z.example")["sources"] if x["confirmed"] and x["name"] == "Z"], [])      # the yes is given here, not in a copy
        self.assertEqual(self.run_("status")["originals_to_read"]["total"], 1)       # an agent's reading stays a lead
        self.assertEqual(self.run_("preflight")["pages_read"]["archive.example"]["total"], 3)
        again = self.run_("merge", w)
        self.assertFalse(any(again["new"].values()), again)

    def test_merge_two_agents_and_corrections(self):
        q, y = self.case(), self.yellow()
        a, b = self.copy("w1"), self.copy("w2")
        for w, name in ((a, "Eva Eins"), (b, "Max Zwei")):               # both copies hand out number 2 in the same second
            self.there(w, "person-add", "--name", name, "--origin", "book", "--birth", "1820")
        self.there(a, "person-set", 1, "--field", "name", "--value", "Anna Musterin", "--reason", "record says so")
        o = self.run_("merge", a)
        self.assertEqual(o["corrected_in_copy"][0]["field"], "name")
        self.run_("merge", b)
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        names = [r[0] for r in db.execute("SELECT name FROM person ORDER BY name")]
        db.close()
        self.assertEqual(names, ["Anna Muster", "Eva Eins", "Max Zwei"])

    def test_merge_keeps_namesakes_apart(self):
        f = os.path.join(self.t.name, "t.ged")                          # father and son of the same name, saved in the same second
        Path(f).write_text("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Hans /Meier/\n1 BIRT\n2 DATE 1780\n0 @I2@ INDI\n1 NAME Hans /Meier/\n1 BIRT\n2 DATE 1750\n"
                           "0 @F1@ FAM\n1 HUSB @I2@\n1 CHIL @I1@\n0 TRLR\n", encoding="utf-8")
        self.run_("gedcom", f, "--save")
        w = self.copy()
        n = self.there(w, "person-add", "--name", "Hans Meier", "--origin", "book", "--birth", "1720")["id"]
        self.there(w, "relate", "parent", n, 2, "--origin", "book")
        o = self.run_("merge", w)
        self.assertEqual((o["new"]["person"], o["new"]["relation"]), (1, 1))
        self.assertEqual([x.get("birth") for x in self.run_("ancestors", 1)["ancestors"]], ["1780", "1750", "1720"])

    def test_merge_same_folder_used_again(self):
        import shutil
        self.case()
        w = self.copy()
        self.there(w, "person-add", "--name", "Eins", "--origin", "o", "--birth", "1800")
        self.run_("person-add", "--name", "Haupt", "--origin", "user", "--birth", "1800")
        self.run_("merge", w)
        shutil.rmtree(w)
        w = self.copy()                                                 # number 2 is somebody else in this second copy
        self.there(w, "relate", "parent", 2, 1, "--origin", "o")
        self.run_("merge", w)
        self.assertEqual([x["name"] for x in self.run_("family", 1)["parents"]], ["Haupt"])

    def test_merge_after_a_second_correction(self):
        self.case()
        w = self.copy()
        n = self.there(w, "person-add", "--name", "Karl Alt", "--origin", "o", "--birth", "1800")["id"]
        for name in ("Karl Neu", "Karl Neuer"):
            self.there(w, "person-set", n, "--field", "name", "--value", name, "--reason", "read again")
            o = self.run_("merge", w)
        self.assertEqual(o["new"]["person"], 0)
        self.assertEqual([(x["field"], x["value"]) for x in o["corrected_in_copy"]], [("name", "Karl Neuer")])

    def test_merge_two_agents_contradict(self):
        self.case()
        p = self.run_("person-add", "--name", "Eva", "--origin", "o", "--birth", "1850")["id"]
        a, b = self.copy("w1"), self.copy("w2")
        self.there(a, "relate", "parent", 1, p, "--origin", "o")
        self.there(b, "relate", "parent", p, 1, "--origin", "o")
        self.run_("merge", a)
        o = self.run_("merge", b)
        self.assertIn("own ancestor", o["notes"][0])                    # the rest is still taken over
        self.assertEqual(o["new"]["relation"], 0)

    def test_merge_shows_records_read_for_old_finds(self):
        q, y = self.case(), self.yellow()
        s = self.run_("log", "--question", q, "--source", y, "--result", "found", "--seen", "index", "--index-kind", "register", "--link", "https://archive.example/1")["id"]
        w = self.copy()
        self.there(w, "original", s, "--image", self.picture(), "--read-by", "agent")
        self.there(w, "question-close", q, "--answer", "Karl and Eva", ok=None)
        o = self.run_("merge", w)["originals_in_copy"]
        self.assertEqual([x["id"] for x in o], [s])
        self.assertTrue(os.path.isfile(o[0]["image"]))
        self.run_("original", s, "--image", o[0]["image"])
        self.assertNotIn("originals_in_copy", self.run_("merge", w))

    def test_merge_takes_over_a_ban_but_not_a_lifted_one(self):
        q, y = self.case(), self.yellow()
        self.expert(y)
        self.run_("blocked", "--source", y, "--kind", "403")
        w = self.copy()
        self.later(minutes=5)
        self.run_("unblock", "--source", y, "--reason", "login had ended", "--user-said-yes")
        self.run_("merge", w)
        self.assertTrue(self.gate(y, q)["ok"])                          # known and lifted here
        self.there(w, "unblock", "--source", y, "--reason", "x", "--user-said-yes")
        self.there(w, "blocked", "--source", y, "--kind", "ban")
        self.assertIn("archive.example", self.run_("merge", w)["notes"][0])
        self.assertEqual(self.gate(y, q)["code"], "RED")

    def test_revoke_counts_with_new_sources_all(self):
        q = self.case()
        self.run_("setting", "new_sources", "all", "--user-said-yes")
        y = self.yellow()
        self.run_("source-revoke", y)
        self.assertEqual(self.gate(y, q)["code"], "CONFIRM")
        self.assertEqual([e["id"] for e in self.run_("preflight")["ask_user"]], [y])
        self.run_("source-confirm", y, "--user-said-yes")
        self.assertTrue(self.gate(y, q)["ok"])

    def test_preflight_knows_what_only_the_user_can_settle(self):
        self.assertFalse(self.run_("preflight")["start_now"] and self.run_("setting")["settings"]["setup"] != "done")
        self.case()
        y = self.yellow()
        self.expert(y)
        self.assertTrue(self.run_("preflight", "--sources", y)["start_now"])
        self.run_("blocked", "--source", y, "--kind", "403")
        self.assertIn("unblock", self.run_("preflight", "--sources", y)["ask_user"][0]["then"])
        self.run_("unblock", "--source", y, "--reason", "x", "--user-said-yes")
        self.run_("blocked", "--source", y, "--kind", "captcha")
        self.assertIn("captcha", self.run_("preflight", "--sources", y)["ask_user"][0]["why"])
        p = self.run_("person-add", "--name", "Lia Lebt", "--origin", "x", "--birth", "1990")["id"]
        self.run_("question-add", "--person", p, "--text", "parents?")
        self.assertEqual([x["id"] for x in self.run_("preflight")["not_released"]], [p])

    def test_merge_refuses_itself_and_rubbish(self):
        self.assertEqual(self.code("merge", self.dir), "SAME_BOOK")
        self.assertEqual(self.code("merge", os.path.join(self.t.name, "nothing")), "NO_BOOK")
        bad = os.path.join(self.t.name, "bad.db")
        Path(bad).write_text("no book")
        self.assertEqual(self.code("merge", bad), "BAD_BACKUP")

    def test_merge_does_not_release_the_living(self):
        w = self.copy()
        p = self.there(w, "person-add", "--name", "Lia Lebt", "--origin", "x", "--birth", "1990")["id"]
        self.there(w, "release", p, "--reason", "only clue", "--user-said-yes")
        self.run_("merge", w)
        q = self.run_("question-add", "--person", p, "--text", "parents?")["id"]
        y = self.yellow()
        self.expert(y)
        self.assertEqual(self.gate(y, q)["code"], "LIVING")

    def test_weak_links_most_important_first(self):
        p = [self.run_("person-add", "--name", f"P{i}", "--origin", "told by user", "--birth", str(1900 - 30 * i))["id"] for i in range(5)]
        self.run_("relate", "parent", p[1], p[0], "--origin", "told by user")
        self.run_("relate", "parent", p[2], p[1], "--origin", "someone's tree")
        self.run_("relate", "parent", p[3], p[2], "--origin", "told by user")
        lone = self.run_("person-add", "--name", "Q", "--origin", "told by user", "--birth", "1870")["id"]
        self.run_("relate", "parent", lone, p[0], "--origin", "someone's tree")
        o = self.run_("weak-links", p[0])
        self.assertEqual([(x["parent"]["name"], x["carries"]) for x in o["weak_links"]], [("P2", 2), ("Q", 1)])
        self.assertEqual((o["total"], o["supported_all_the_way"]), (4, 1))

    def test_inferred_relation_is_marked(self):
        q, y = self.case(), self.yellow()
        f = self.run_("person-add", "--name", "Karl Muster", "--origin", "told by user", "--birth", "1820")["id"]
        rel = self.run_("relate", "parent", f, 1, "--origin", "death record 1890")["id"]
        s = self.run_("log", "--question", q, "--source", y, "--result", "found", "--seen", "original", "--image", self.picture(), "--link", "https://archive.example/9")["id"]
        self.run_("relation-proof", rel, "--search", s, "--inferred", "reported by the granddaughter, no name given")
        link = lambda: [x["link"] for x in self.run_("ancestors", 1)["ancestors"] if x["number"] == 2]
        self.assertEqual(link(), ["inferred"])
        self.assertIn("granddaughter", self.run_("weak-links", 1)["weak_links"][0]["inferred"])
        self.assertIn("CONCLUDED, not named in the record", Path(self.run_("gedcom-export", "--all")["file"]).read_text(encoding="utf-8"))
        self.run_("relation-proof", rel, "--search", s)
        self.assertEqual(link(), ["supported"])


class ReadOnce(Base):
    """0.8.0: warn before images are read twice, also for another question and other helper agents."""
    def setUp(self):
        super().setUp()
        self.q, self.s = self.case(), self.yellow("https://films.example/a")
        self.expert(self.s)
        p = self.run_("person-add", "--name", "Karl Beispiel", "--origin", "told by user", "--birth", "1840")["id"]
        self.q2 = self.run_("question-add", "--person", p, "--text", "parents of Karl?")["id"]

    def log(self, *a, q=None, result="not_found", ok=True):
        return self.run_("log", "--question", q or self.q, "--source", self.s, "--result", result, *a, ok=ok)

    def ask(self, *a, q=None, s=None, pages=2):
        return self.run_("gate", "--source", s or self.s, "--question", q or self.q2, "--method", "browser", "--pages", pages, *a, ok=None)

    def visits(self):
        return self.run_("preflight")["pages_read"].get("films.example", {}).get("total", 0)

    def picture(self):
        f = os.path.join(self.t.name, "entry.jpg")
        Path(f).write_bytes(b"\xff\xd8\xff" + b"entry")
        return f

    # ---------- 1: warn before reading ----------
    def test_gate_names_read_and_new_images_of_another_question(self):
        i = self.log("--volume", "1234567", "--images", "40-60")["id"]
        r = self.ask("--volume", "Film 1234567", "--images", "55-70")
        self.assertEqual((r["ok"], r["code"], r["read"], r["new"]), (False, "ALREADY_READ", "55-60", "61-70"))
        self.assertEqual([(e["id"], e["images"], e["question"]) for e in r["earlier"]], [(i, "40-60", "parents?")])
        self.assertEqual(self.visits(), 0)                                  # nothing counted: nothing was opened
        self.assertTrue(self.ask("--volume", "1234567", "--images", "61-70")["ok"])
        self.assertTrue(self.ask("--volume", "7654321", "--images", "40-60")["ok"])
        self.assertEqual(self.visits(), 4)

    def test_second_look_needs_only_a_reason(self):
        self.log("--volume", "1234567", "--images", "40-60")
        r = self.ask("--volume", "1234567", "--images", "40-60", "--again", "check the reading")
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["read_before"]["read"], "40-60")
        self.assertEqual(self.ask("--volume", "1234567", "--images", "40-60", "--again", " ")["code"], "ALREADY_READ")

    def test_rules_come_before_the_warning(self):
        self.log("--volume", "1234567", "--images", "40-60")
        self.run_("source-revoke", self.s)
        for a in ((), ("--again", "x")):
            self.assertEqual(self.ask("--volume", "1234567", "--images", "40-60", *a)["code"], "CONFIRM")

    def test_seen_shows_the_same_without_gate(self):
        self.log("--volume", "1234567", "--images", "40-60,72")
        r = self.run_("seen", "--volume", "1234567", "--images", "55-73")
        self.assertEqual((r["read"], r["new"], r["total"]), ("55-60,72", "61-71,73", 1))
        self.assertEqual(self.run_("seen", "--volume", "0001234567")["read"], "40-60,72")
        self.assertEqual(self.run_("seen", "--volume", "999")["total"], 0)
        self.assertEqual(self.visits(), 0)

    def test_same_number_on_another_site_is_another_film(self):
        self.log("--volume", "1234567", "--images", "40-60")
        other = self.yellow("https://other.example/"); self.expert(other)
        self.assertTrue(self.ask("--volume", "1234567", "--images", "40-60", s=other)["ok"])
        self.assertEqual(self.run_("seen", "--volume", "1234567", "--source", other)["total"], 0)

    def test_what_does_not_count_as_read(self):
        a = self.log("--volume", "1234567", "--images", "1-5")["id"]
        self.run_("refute", "search", a, "--reason", "wrong film")
        self.log("--volume", "1234567", "--images", "1-5", result="blocked")
        self.log("--volume", "1234567", "--images", "3", "--link", "https://films.example/i", "--seen", "index", result="found")     # the record itself is still to be read
        self.assertTrue(self.ask("--volume", "1234567", "--images", "1-5")["ok"])

    def test_volume_without_images_is_shown_not_refused(self):
        self.log("--volume", "1234567", "--years", "1850-1860")
        r = self.ask("--volume", "1234567", "--images", "1-5")
        self.assertTrue(r["ok"])
        self.assertEqual(r["read_before"]["unclear"][0]["years"], "1850-1860")
        self.log("--volume", "1234567", "--images", "1-5")
        self.assertEqual(self.ask("--volume", "1234567")["read_before"]["read"], "1-5")

    def test_unclear_text_never_counts_as_read(self):
        self.log("--pages", "Film 1234567, Bild 1-800 vorhanden, gelesen bis 55")
        self.log("--pages", "Film 3333333 und 4444444, Bild 80-90")
        self.log("--volume", "Sig. 7, Film 5555555 und 6666666", "--images", "1-9")
        for volume in ("1234567", "3333333", "4444444", "5555555", "6666666"):
            r = self.run_("seen", "--volume", volume, "--images", "1-90")
            self.assertEqual((r["read"], r["new"], len(r["unclear"])), ("", "1-90", 1), volume)
        self.assertTrue(self.ask("--volume", "1234567", "--images", "300-320")["ok"])
        self.assertIn("volume", self.log("--pages", "Taufbuch, Bild 3")["hint"])

    def test_same_label_in_another_place_is_another_book(self):
        self.log("--volume", "Band 1", "--images", "1-50", "--place", "Oberdorf")
        r = self.ask("--volume", "Band 1", "--images", "1-50")
        self.assertEqual((r["code"], r["earlier"][0]["place"]), ("ALREADY_READ", "oberdorf"))
        self.assertIn("--place", r["message"])
        for place in ("Unterdorf", "Pfarrei Oberdorf", "Ober-Dorf"):              # perhaps only written differently: shown, not refused
            r = self.ask("--volume", "Band 1", "--images", "1-50", "--place", place)
            self.assertEqual((r["ok"], r["read_before"]["read"], r["read_before"]["unclear"][0]["place"]), (True, "", "oberdorf"))
            self.assertIn("compare the place", r["read_before"]["message"])
        self.assertEqual(self.ask("--volume", "Band 1", "--images", "1-50", "--place", "Oberdorf")["code"], "ALREADY_READ")
        self.assertEqual(self.run_("seen", "--volume", "Band 1", "--place", "Unterdorf")["total"], 0)
        self.log("--volume", "1234567", "--images", "1-5", "--place", "Oberdorf")          # a film number is the same film everywhere
        self.assertEqual(self.ask("--volume", "1234567", "--images", "1-5", "--place", "Unterdorf")["code"], "ALREADY_READ")

    def test_bad_images(self):
        for v in ("60-40", "x", "1-", "1--5", "5 6"):
            self.assertEqual(self.code("seen", "--volume", "1234567", "--images", v), "BAD_VALUE", v)
            self.assertEqual(self.log("--volume", "1234567", "--images", v, ok=False)["code"], "BAD_VALUE", v)
        self.assertEqual(self.ask("--images", "1-5")["code"], "BAD_VALUE")
        self.assertEqual(self.code("seen", "--volume", "Film"), "BAD_VALUE")

    def test_living_stay_hidden(self):
        p = self.run_("person-add", "--name", "Lena Lebend", "--origin", "told by user", "--birth", "1990")["id"]
        q = self.run_("question-add", "--person", p, "--text", "Lena's parents?")["id"]
        self.log("--volume", "1234567", "--images", "1-5", "--names", "Lebend", "--note", "Lena", q=q)
        for r in (self.run_("seen", "--volume", "1234567", "--names", "Muster"), self.run_("seen", "--volume", "1234567", "--images", "1-9"), self.ask("--volume", "1234567", "--images", "1-5")):
            self.assertNotIn("Leb", json.dumps(r)), self.assertNotIn("Lena", json.dumps(r))
        self.assertEqual(r["code"], "ALREADY_READ")

    # ---------- 2: volume and images as fields ----------
    def test_fields_and_search_set(self):
        i = self.log("--volume", "Film 1234567", "--images", "7, 5-6", "--names", "Muster; Mustr")["id"]
        d = self.run_("done", "--question", self.q)["searches"][0]
        self.assertEqual((d["volume"], d["images"], d["names"]), ("Film 1234567", "5-7", "Muster, Mustr"))
        self.run_("search-set", i, "--field", "images", "--value", "5-8", "--reason", "one more")
        self.assertEqual(self.run_("seen", "--volume", "1234567")["read"], "5-8")
        self.assertEqual(self.code("search-set", i, "--field", "images", "--value", "8-5", "--reason", "x"), "BAD_VALUE")
        self.assertEqual(self.code("search-set", 99, "--field", "volume", "--value", "1", "--reason", "x"), "NOT_FOUND")

    def test_other_images_are_no_duplicate(self):
        self.log("--volume", "1234567", "--images", "1-5", "--years", "1850")
        self.log("--volume", "1234567", "--images", "6-9", "--years", "1850")
        self.assertEqual(self.log("--volume", "1234567", "--images", "6-9", "--years", "1850", ok=False)["code"], "DUPLICATE")
        self.log("--volume", "1234567", "--images", "6-9", "--years", "1850", "--names", "Beispiel")

    def test_hint_when_the_volume_is_missing(self):
        r = self.log("--images", "1-5")
        self.assertIn("volume", r["hint"])
        self.assertEqual(self.run_("done", "--question", self.q)["total"], 1)       # saved all the same
        self.assertIn("volume", self.log("--pages", "Bild 9")["hint"])
        self.assertNotIn("hint", self.log("--years", "1850"))                        # an index or tree search has no film
        self.assertNotIn("hint", self.log("--volume", "1234567", "--images", "6-9", "--names", "Muster"))
        fs = self.run_("source-list", "FamilySearch")["sources"][0]["id"]
        r = self.run_("log", "--question", self.q, "--source", fs, "--result", "not_found", "--years", "1851", "--link", "https://www.familysearch.org/ark:/61903/3:1:XXXX-YYYY-ZZZ")
        self.assertIn("volume", r["hint"])
        self.assertIn("volume", self.ask(pages=20)["hint"])

    def test_only_clear_text_is_taken_over(self):
        for pages, volume, images in (("Film 1234567, Bild 40-60", "1234567", "40-60"), ("DGS 007654321 image 12 of 300", "7654321", "12"), ("Bilder 5, 7 und 9 bis 11", None, "5,7,9-11"),
                                      ("Film 1234567 und Film 1234568, Bild 8", None, None), ("Bild 5 und Bild 80", None, None), ("Bild 40, 1858", None, None), ("Bild 40, 3 Taufen", None, None), ("Bild 40-60 Taufen", None, "40-60"), ("Bilder 5, 7 (Taufen)", None, "5,7"), ("Bild 40, 12.3.1858", None, "40"),
                                      ("Bilder 1850-1860", None, None), ("Bild 60-40", None, None), ("Bilder 40-60 stichprobenartig", None, None), ("images 40-60, not 45", None, None),
                                      ("Bild 12a", None, None), ("Bild 40/41", None, None), ("31 Bilder", None, None), ("S. 12-14", None, None), ("40-60", None, None), ("", None, None), (None, None, None)):
            self.assertEqual((H.text_volume(pages, None), H.text_images(pages)), (volume, images), pages)
        for pages in ("Film 1234567, Bild 1-800 vorhanden, gelesen bis 55", "Film 2222222, Bilder 100-200 noch zu lesen", "images 1-900 still to do", "Bilder 40-60 offen", "Images 10-50 locked",
                      "Bilder 5-10 gesperrt", "Film 1234567 hat 500 Bilder; 3 Taufen", "800 Bilder, 12 Treffer", "no images 1-500", "Bild 1-800 \u2717", "weiter ab Bild 61", "bis Bild 200", "noch zu lesen: Bilder 40-60", "Bild 40 ff.", "Bild 40-", "Bild 40 - ", "Bild 40 ...", "Bild 40-60?"):
            self.assertIsNone(H.text_images(pages), pages)
        self.assertEqual(H.text_images("Film 1234567, Trauungen, Bild 12 von 300, S. 7 Nr. 3"), "12")
        self.assertEqual(H.text_images("Film no. 1234567, image no. 12"), "12")
        self.assertIsNone(H.text_volume("Film 3333333 und 4444444, Bild 80-90", None))
        self.assertEqual(H.text_volume("Bild 5", "https://www.familysearch.org/search/film/007654321?i=41&cat=12"), "7654321")
        self.assertIsNone(H.text_volume("Film 1234567", "https://www.familysearch.org/search/film/007654321"))
        self.assertIsNone(H.text_volume(None, "https://www.familysearch.org/ark:/61903/3:1:3QS7-1234567"))

    def test_book_of_0_7_0(self):
        path = os.path.join(self.dir, "research.db")
        os.remove(path)
        db = sqlite3.connect(path)
        db.executescript(Path(ROOT, "tests", "book_0_7_0.sql").read_text("utf-8")); db.close()
        before = Path(path).read_bytes()
        r = self.run_("seen", "--volume", "1234567", "--images", "55-90")
        self.assertEqual((r["read"], r["new"]), ("55-60", "61-90"))
        self.assertEqual(sorted(e["id"] for e in r["unclear"]), [4, 5])              # they name this film, but not clearly which images
        self.assertEqual(self.run_("seen", "--volume", "7654321")["read"], "5,7,9-11")
        self.assertEqual(self.run_("seen", "--volume", "A-1")["read"], "1-20")
        self.assertEqual(self.run_("status")["searches"], 6)
        kept = [f for f in self.run_("backups")["backups"] if f.startswith("before-update-")]
        self.assertEqual(len(kept), 1)                                               # once, and with the book as it was
        db = sqlite3.connect(os.path.join(self.dir, "backups", kept[0]))
        self.assertNotIn("volume", {c[1] for c in db.execute("PRAGMA table_info(search)")}); db.close()
        self.assertNotEqual(before, Path(path).read_bytes())
        self.run_("log", "--question", 1, "--source", 10, "--result", "not_found", "--volume", "1234567", "--images", "61-62")
        self.assertEqual(self.run_("seen", "--volume", "1234567")["read"], "40-62")
        self.assertFalse(self.run_("find", "Karl")["hits"][0]["maybe_living"])        # "vor 1771"
        self.run_("restore", kept[0], "--user-said-yes")
        self.assertEqual(self.run_("seen", "--volume", "1234567")["read"], "40-60")

    @unittest.skipIf(os.name == "nt" or hasattr(os, "geteuid") and os.geteuid() == 0, "needs file rights")
    def test_write_protected_book_of_0_7_0(self):
        path = os.path.join(self.dir, "research.db")
        os.remove(path)
        db = sqlite3.connect(path)
        db.executescript(Path(ROOT, "tests", "book_0_7_0.sql").read_text("utf-8")); db.close()
        os.chmod(path, 0o444)
        try:
            for _ in range(2):
                self.assertEqual(self.run_("seen", "--volume", "1234567")["read"], "40-60")
            self.assertEqual(self.run_("find", "Muster")["total"], 2)
            self.assertIn("readonly", self.run_("person-add", "--name", "X", "--origin", "x", ok=False)["message"])
            self.run_("status"), self.run_("done", "--question", 1), self.run_("find", "1234567")
            self.assertEqual(self.run_("backups")["backups"], [f for f in self.run_("backups")["backups"] if not f.startswith("before-update-")])
        finally:
            os.chmod(path, 0o644)

    # ---------- 3: for which surnames ----------
    def test_read_for_other_names_is_no_repetition(self):
        self.log("--volume", "1234567", "--images", "40-60", "--names", "Muster, Müller")
        r = self.ask("--volume", "1234567", "--images", "55-70", "--names", "Beispiel")
        self.assertTrue(r["ok"], r)
        b = r["read_before"]
        self.assertEqual((b["read"], b["new"], b["other_names"]), ("", "61-70", dict(images="55-60", read_for=["Muster", "Müller"], not_for=["Beispiel"])))
        self.assertIn("only for Muster, Müller, not for Beispiel", b["message"])
        self.assertEqual(self.ask("--volume", "1234567", "--images", "55-70", "--names", "Mueller")["code"], "ALREADY_READ")
        r = self.ask("--volume", "1234567", "--images", "55-70", "--names", "Muster, Beispiel")       # one of the two is new
        self.assertEqual((r["ok"], r["read_before"]["other_names"]["not_for"]), (True, ["Beispiel"]))
        self.assertEqual(self.ask("--volume", "1234567", "--images", "55-70")["code"], "ALREADY_READ")
        self.log("--volume", "1234567", "--images", "55-60", "--names", "Beispiel", q=self.q2)       # two readings together cover both names
        r = self.ask("--volume", "1234567", "--images", "50-60", "--names", "Muster, Beispiel")
        self.assertEqual((r["code"], r["read"], r["other_names"]["images"]), ("ALREADY_READ", "55-60", "50-54"))

    def test_names_not_recorded_warns(self):
        self.log("--volume", "1234567", "--images", "40-60", "--spellings", "Muster")
        r = self.ask("--volume", "1234567", "--images", "40-60", "--names", "Beispiel")
        self.assertEqual((r["code"], r["earlier"][0]["spellings"]), ("ALREADY_READ", "Muster"))
        self.assertNotIn("names", r["earlier"][0])

    # ---------- 4: remind, never close ----------
    def test_answered_questions_and_open_finds_are_listed(self):
        self.assertNotIn("maybe_answered", self.run_("status"))
        a = self.log("--seen", "original", "--image", self.picture(), result="found")["id"]
        b = self.log("--seen", "index", "--link", "https://films.example/i", q=self.q2, result="found")["id"]
        for r in (self.run_("status"), self.run_("backup")):
            self.assertEqual({x["id"]: (x["finds"], x.get("read_first")) for x in r["maybe_answered"]["questions"]}, {self.q: ([a], None), self.q2: ([b], [b])})
            self.assertEqual(r["to_confirm"]["finds"], [a])                          # the index find cannot be confirmed yet
        self.assertEqual(self.run_("status")["open_questions"], 2)                   # nothing is closed by itself
        self.assertEqual(self.code("confirm", a), "ASK_USER")
        self.run_("confirm", a, "--user-said-yes"), self.run_("question-close", self.q, "--answer", "x")
        r = self.run_("status")
        self.assertEqual([x["id"] for x in r["maybe_answered"]["questions"]], [self.q2])
        self.assertNotIn("to_confirm", r)

    def test_reminder_hides_living(self):
        p = self.run_("person-add", "--name", "Lena Lebend", "--origin", "told by user", "--birth", "1990")["id"]
        q = self.run_("question-add", "--person", p, "--text", "Lena's parents?")["id"]
        self.log("--seen", "original", "--image", self.picture(), q=q, result="found")
        self.assertNotIn("Lena", json.dumps(self.run_("backup")))

    # ---------- 7: say early what question-close will ask for ----------
    def test_log_says_what_closing_needs(self):
        r = self.log("--seen", "index", "--link", "https://films.example/i", result="found")
        self.assertIn("cannot be closed", r["message"])
        self.assertEqual(self.code("question-close", self.q, "--answer", "x"), "ORIGINAL_FIRST")
        r = self.log("--seen", "original", "--image", self.picture(), "--read-by", "agent", q=self.q2, result="found")
        self.assertIn("cannot be closed", r["message"])
        r = self.log("--seen", "original", "--image", self.picture(), "--years", "1850", result="found")
        self.assertNotIn("cannot be closed", r["message"])

    # ---------- merge and find ----------
    def test_merge_reports_images_read_by_two_agents(self):
        import shutil
        a, b, mine = os.path.join(self.t.name, "w1"), os.path.join(self.t.name, "w2"), self.dir
        for w in (a, b):
            shutil.copytree(mine, w)
        for w, images, names in ((a, "1-20", "Muster"), (b, "15-30", "Muster")):
            self.dir = w
            self.log("--volume", "1234567", "--images", images, "--names", names)
        self.log("--volume", "1234567", "--images", "15-30", "--names", "Beispiel")
        self.dir = mine
        self.assertNotIn("read_twice", self.run_("merge", a))
        r = self.run_("merge", b)
        self.assertEqual([(x["volume"], x["images"]) for x in r["read_twice"]], [("1234567", "15-20")])
        self.assertEqual(self.run_("seen", "--volume", "1234567")["read"], "1-30")
        self.assertNotIn("read_twice", self.run_("merge", b))

    def test_find_says_when_it_is_cut(self):
        for i in range(25):
            self.log("--years", 1800 + i, "--note", "needle")
        r = self.run_("find", "needle")
        self.assertEqual((r["total"], len(r["hits"]), r["truncated"]), (25, 20, True))
        r = self.run_("find", "needle", "--limit", 25)
        self.assertEqual((len(r["hits"]), "truncated" in r), (25, False))
        self.assertEqual(self.code("find", "needle", "--limit", 0), "BAD_VALUE")


class LongDead(Base):
    """0.8.0: say what would settle whether somebody is alive. The 95 years stay."""
    def person(self, name="Eva Muster", *a):
        return self.run_("person-add", "--name", name, "--origin", "told by user", *a)

    def find_(self, person, *a, ok=True):
        q = self.run_("question-add", "--person", person, "--text", "x?")["id"]
        home = next(x["id"] for x in self.run_("source-list", "Family papers")["sources"] if x["name"].startswith("Family papers"))
        return self.run_("log", "--question", q, "--source", home, "--result", "found", "--note", "marriage certificate", *a)["id"]

    def test_limit_stays(self):
        self.assertEqual(H.LIVING_YEARS, 95)
        self.assertNotIn("living", " ".join(H.SETTINGS))

    def test_message_names_what_is_missing(self):
        p = self.person()
        self.assertFalse(p["searchable"])
        self.assertIn("child married 1858", p["missing"])
        q, s = self.run_("question-add", "--person", p["id"], "--text", "x?")["id"], self.yellow(); self.expert(s)
        for r in (self.gate(s, q), self.run_("handround", "--question", q, "--sources", s, ok=False)):
            self.assertEqual(r["code"], "LIVING")
            self.assertIn("No birth year", r["missing"]), self.assertIn("child married 1858", r["missing"])
        self.assertIn("child married 1858", self.run_("preflight")["not_released"][0]["missing"])
        self.assertIn("cannot be used", self.person("A", "--birth", "nach 1800")["missing"])
        self.assertIn("less than 95 years", self.person("B", "--birth", "1990")["missing"])
        self.run_("person-set", p["id"], "--field", "deceased", "--value", "-1", "--reason", "x")
        self.assertIn("is alive", self.gate(s, q)["missing"])

    def test_event_gives_a_latest_birth(self):
        p = self.person()["id"]
        f = self.find_(p)
        ev = ("person-event", p, "--event", "child_married", "--date", "1858", "--search", f)
        self.assertEqual(self.code(*ev), "ASK_USER")                    # as with person-set: the user says that this person is dead
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])
        r = self.run_(*ev, "--user-said-yes")
        self.assertEqual(r["latest_birth"], 1834)
        shown = self.run_("family", p)["person"]
        self.assertFalse(shown["maybe_living"])
        self.assertEqual(shown["latest_birth"], 1834)
        self.assertIn("child_married 1858", shown["concluded_from"])
        self.assertNotIn("birth", shown)                                # concluded, never written as a birth date
        self.run_("person-add", "--name", "Other", "--origin", "x"), self.run_("relate", "parent", p, self.person("Kid")["id"], "--origin", "x")
        self.assertFalse(self.run_("family", p)["person"]["maybe_living"])       # worked out again, still there
        self.run_("refute", "event", r["id"], "--reason", "another Eva")
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])
        self.run_("refute", "event", r["id"], "--reason", "x", "--undo")
        self.run_("refute", "search", f, "--reason", "wrong")            # without its record the event counts no longer
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])

    def test_event_does_not_weaken_the_protection(self):
        p = self.person()["id"]
        f = self.find_(p)
        ev = lambda *a, who=p: self.run_("person-event", who, "--search", f, "--user-said-yes", *a, ok=None)
        self.assertEqual(ev("--event", "child_married", "--date", "nach 1858")["code"], "BAD_VALUE")
        self.assertEqual(ev("--event", "child_married", "--date", "2100")["code"], "BAD_VALUE")
        self.assertTrue(ev("--event", "child_baptised", "--date", "1990")["ok"])
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])
        young = self.person("Young", "--birth", "1990")["id"]
        self.assertEqual(ev("--event", "married", "--date", "1858", who=young)["code"], "CONTRADICTION")
        self.run_("person-set", p, "--field", "deceased", "--value", "-1", "--reason", "x")
        self.assertEqual(ev("--event", "married", "--date", "1858")["code"], "ALIVE")
        tree = self.yellow()
        i = self.run_("log", "--question", 1, "--source", tree, "--result", "found", "--link", "https://archive.example/t", "--seen", "index", "--index-kind", "tree")["id"]
        k = self.person("K")["id"]
        self.assertEqual(self.code("person-event", k, "--event", "married", "--date", "1858", "--search", i, "--user-said-yes"), "NO_PROOF")

    def test_event_against_an_open_birth_date(self):
        p = self.person("Eva", "--birth", "nach 1960")["id"]
        ev = ("person-event", p, "--event", "child_married", "--date", "1858", "--search", self.find_(p), "--user-said-yes")
        self.assertEqual(self.code(*ev), "CONTRADICTION")
        self.run_("person-set", p, "--field", "birth", "--value", "nach 1800", "--reason", "x")
        self.run_(*ev)
        for birth in ("nach 1960", "1960er", "nach 60"):                 # corrected later: the event must not outweigh it
            self.run_("person-set", p, "--field", "birth", "--value", birth, "--reason", "x")
            self.assertTrue(self.run_("family", p)["person"]["maybe_living"], birth)
        self.run_("person-set", p, "--field", "birth", "--value", "", "--reason", "x", "--user-said-yes")
        self.run_("person-set", p, "--field", "death", "--value", "nach 2015", "--reason", "x")
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])

    def test_event_needs_a_find_about_the_family(self):
        p, other = self.person()["id"], self.person("Other")["id"]
        f = self.find_(other)
        ev = ("person-event", p, "--event", "child_married", "--date", "1858", "--search", f, "--user-said-yes")
        self.assertEqual(self.code(*ev), "OTHER_PERSON")
        self.run_("relate", "parent", p, other, "--origin", "x")
        self.run_(*ev)

    def test_event_asks_when_relatives_count_as_dead(self):
        p, parent = self.person("Eva", "--deceased", "--user-said-yes")["id"], self.person("Parent")["id"]
        self.run_("relate", "parent", parent, p, "--origin", "x")
        ev = ("person-event", p, "--event", "married", "--date", "1840", "--search", self.find_(p))
        self.assertEqual(self.code(*ev), "ASK_USER")
        self.assertTrue(self.run_("family", parent)["person"]["maybe_living"])
        self.assertEqual(self.run_(*ev, "--user-said-yes")["now_dead"], ["Parent"])

    def test_parent_age_alone_never_releases_an_undated_child(self):
        for year in (H.today().year - H.LIVING_YEARS - 50, 1840):
            p, k = self.person("Father", "--birth", str(year))["id"], self.person("PrivateKid")["id"]
            self.run_("relate", "parent", p, k, "--origin", "x")
            self.assertTrue(self.run_("family", k)["person"]["maybe_living"])
            q = self.run_("question-add", "--person", k, "--text", "x?")["id"]
            self.assertEqual(self.gate(self.yellow(), q)["code"], "LIVING")
        self.run_("export")
        self.assertNotIn("PrivateKid", Path(self.dir, "export", "person.csv").read_text("utf-8"))
        self.run_("person-set", k, "--field", "death", "--value", "1910", "--reason", "record")
        self.assertFalse(self.run_("family", k)["person"]["maybe_living"])

    @unittest.skipIf(os.name == "nt" or hasattr(os, "geteuid") and os.geteuid() == 0, "needs file rights")
    def test_read_only_book_does_not_trust_stale_parent_estimates(self):
        k = self.person("Kid")["id"]
        self.sql("UPDATE person SET latest_birth=1900 WHERE id=?", (k,))
        self.run_("setting", "second_backup", self.t.name)
        self.sql("DROP TABLE book_identity")
        path = Path(self.dir, "research.db")
        path.chmod(0o444)
        try:
            self.assertTrue(self.run_("family", k)["person"]["maybe_living"])
            self.assertEqual(self.sql("SELECT latest_birth FROM person WHERE id=?", (k,)), [(1900,)])
            result = self.run_("backup")
            self.assertEqual(result["warning"], "SECOND_NEEDS_UPDATE")
            self.assertTrue(Path(result["file"]).is_file())
        finally:
            path.chmod(0o644)

    def test_upgrade_refreshes_old_parent_estimates_before_reading(self):
        k = self.person("Kid")["id"]
        self.sql("UPDATE person SET latest_birth=1900 WHERE id=?", (k,))
        self.sql("DROP TABLE book_identity")
        self.assertTrue(self.run_("family", k)["person"]["maybe_living"])
        self.assertEqual(self.sql("SELECT latest_birth FROM person WHERE id=?", (k,)), [(None,)])
        old = next(x for x in self.run_("backups")["backups"] if x.startswith("before-update-"))
        self.run_("restore", old, "--user-said-yes")
        self.assertTrue(self.run_("family", k)["person"]["maybe_living"])

    def test_recorded_birth_goes_before_the_age_of_the_parents(self):
        recent, old = H.today().year - H.LIVING_YEARS + 5, H.today().year - H.LIVING_YEARS - 50 - 5
        living = lambda i: self.run_("family", i)["person"]["maybe_living"]
        p = self.person("Father", "--birth", str(old))["id"]            # older than 50 at this birth: rare, but it happens
        for birth, protected in ((str(recent), True), (f"abt {recent}", True), (f"nach {recent}", True), (f"{recent}er", True), (f"{recent}-{recent + 5}", True), (f"bef {recent}", True), (f"bef {recent - 10}", False), ("", True)):
            k = self.person("Kid", *(["--birth", birth] if birth else []))["id"]
            self.run_("relate", "parent", p, k, "--origin", "x")
            self.assertEqual(living(k), protected, birth)
        k, grand = self.person("Kid", "--birth", str(recent - 50))["id"], self.person("Grandchild")["id"]     # nor is it passed on to the next generation
        q = self.person("Grandfather", "--birth", str(recent - 105))["id"]
        self.run_("relate", "parent", q, k, "--origin", "x"), self.run_("relate", "parent", k, grand, "--origin", "x")
        self.assertTrue(living(grand))
        ged = Path(self.t.name, "old.ged")
        ged.write_text(f"0 HEAD\n1 GEDC\n2 VERS 5.5.1\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME A /X/\n1 BIRT\n2 DATE {old}\n0 @I2@ INDI\n1 NAME B /X/\n1 BIRT\n2 DATE {recent}\n"
                       "0 @I3@ INDI\n1 NAME C /X/\n0 @F1@ FAM\n1 HUSB @I1@\n1 CHIL @I2@\n1 CHIL @I3@\n0 TRLR\n", "utf-8")
        people = H.read_gedcom(ged)[0]
        self.assertEqual([people[x]["living"] for x in sorted(people)], [False, True, True])
        self.assertEqual(self.run_("gedcom", str(ged), "--save", "--as-new")["maybe_living"], 2)
        ids = {n: i for i, n in self.sql("SELECT id,name FROM person WHERE origin LIKE 'gedcom:%'")}
        self.assertEqual([living(ids[n]) for n in ("A X", "B X", "C X")], [False, True, True])

    def sql(self, *a):
        db = sqlite3.connect(os.path.join(self.dir, "research.db"))
        try:
            with db:
                return db.execute(*a).fetchall()
        finally:
            db.close()

    def tree(self, *people):
        """A father born 1876 and his children: (name, lines of the birth)."""
        body = "0 @F@ INDI\n1 NAME Father /X/\n1 BIRT\n2 DATE 1876\n" + "".join(f"0 @K{i}@ INDI\n1 NAME {n} /X/\n{b}" for i, (n, b) in enumerate(people))
        path = Path(self.t.name, "family.ged")
        path.write_text(f"0 HEAD\n1 CHAR UTF-8\n{body}0 @FA@ FAM\n1 HUSB @F@\n" + "".join(f"1 CHIL @K{i}@\n" for i in range(len(people))) + "0 TRLR\n", "utf-8")
        return str(path)

    def test_tree_file_keeps_dates_of_the_living_inside_the_book(self):
        birth = "1 BIRT\n2 DATE 17 FEB 1991\n2 PLAC Secretville\n"
        r = self.run_("gedcom", self.tree(("Liv", birth), ("Chris", birth.replace("BIRT", "CHR"))), "--save")
        self.assertIn("may still be alive", r["message"])
        rows = self.sql("SELECT id,birth,birth_place,note FROM person WHERE name IN('Liv X','Chris X') ORDER BY id")
        self.assertEqual([x[1:3] for x in rows], [("17 FEB 1991", "Secretville")] * 2)
        self.assertIsNone(rows[0][3]), self.assertIn("christening date", rows[1][3])
        q = self.run_("question-add", "--person", rows[0][0], "--text", "x?")["id"]
        self.assertEqual(self.gate(self.yellow(), q)["code"], "LIVING")
        shown = [self.run_("family", rows[0][0]), self.run_("family", 1), self.run_("gedcom", self.tree(("Liv", birth)), ok=None)]
        self.assertTrue(shown[0]["person"]["maybe_living"])
        for cmd in (["status"], ["preflight"], ["publish-check"], ["clarify"], ["export"], ["overview"], ["ancestors", rows[0][0]], ["weak-links", rows[0][0]], ["gedcom-export"], ["gedcom-export", "--all"], ["find", "Liv"], ["find", "Secretville"]):
            shown.append(self.run_(*cmd, ok=None))
        out = json.dumps(shown, ensure_ascii=False)
        files = [f for f in Path(self.dir).rglob("*") if f.is_file() and f.suffix in (".csv", ".ged", ".html", ".md", ".txt", ".json")]
        self.assertTrue({".csv", ".ged", ".html"} <= {f.suffix for f in files})
        for text in [out] + [f.read_text("utf-8-sig") for f in files]:
            self.assertNotIn("1991", text), self.assertNotIn("Secretville", text)

    def test_tree_saved_by_an_older_version(self):
        f = self.tree(("Liv", "1 BIRT\n2 DATE 1936\n2 PLAC Town\n"), ("None", ""), ("Own", "1 BIRT\n2 DATE 1936\n"), ("Hidden", "1 RESN privacy\n1 BIRT\n2 DATE 1936\n"))
        self.run_("gedcom", f, "--save")
        ids = {n.split()[0]: i for i, n in self.sql("SELECT id,name FROM person")}
        living = lambda n: self.run_("family", ids[n])["person"]["maybe_living"]
        self.assertEqual([living(n) for n in ("Liv", "None", "Own", "Hidden")], [True, True, True, True])
        self.sql("UPDATE person SET birth=NULL,birth_place=NULL,file_dates=NULL WHERE name<>'Father X'")        # as 0.7.0 saved it
        self.run_("person-set", ids["Own"], "--field", "birth", "--value", "1937", "--reason", "x")
        self.assertEqual([living(n) for n in ("Liv", "None", "Own", "Hidden")], [True, True, True, True])      # nobody knows what was left out
        self.run_("gedcom", f, "--save")
        self.assertEqual(self.sql("SELECT birth,birth_place FROM person WHERE id=?", (ids["Liv"],)), [("1936", "Town")])
        self.assertEqual(self.sql("SELECT birth FROM person WHERE id=?", (ids["Own"],)), [("1937",)])             # the user's own entry stays
        self.assertEqual(self.sql("SELECT birth FROM person WHERE id=?", (ids["Hidden"],)), [(None,)])
        self.assertEqual([living(n) for n in ("Liv", "None", "Own", "Hidden")], [True, True, True, True])

    def test_event_of_a_refuted_person_counts_no_longer(self):
        p, kid = self.person("Eva")["id"], self.person("Kid")["id"]
        self.run_("relate", "parent", p, kid, "--origin", "x")
        self.run_("person-event", p, "--event", "married", "--date", "1840", "--search", self.find_(p), "--user-said-yes")
        self.assertFalse(self.run_("family", p)["person"]["maybe_living"])
        self.assertTrue(self.run_("family", kid)["person"]["maybe_living"])
        self.run_("refute", "person", p, "--reason", "wrong Eva")
        self.assertTrue(self.run_("family", kid)["person"]["maybe_living"])
        self.run_("refute", "person", p, "--reason", "x", "--undo")
        self.assertFalse(self.run_("family", p)["person"]["maybe_living"])
        self.assertTrue(self.run_("family", kid)["person"]["maybe_living"])

    def test_event_counts_only_as_long_as_its_find_is_good(self):
        p, kid = self.person("Eva")["id"], self.person("Kid")["id"]
        self.run_("relate", "parent", p, kid, "--origin", "x")
        q = self.run_("question-add", "--person", p, "--text", "x?")["id"]
        f = self.run_("log", "--question", q, "--source", self.yellow(), "--result", "found", "--link", "https://archive.example/r", "--seen", "index", "--index-kind", "register")["id"]
        self.run_("person-event", p, "--event", "married", "--date", "1840", "--search", f, "--user-said-yes")
        living = lambda: [self.run_("family", i)["person"]["maybe_living"] for i in (p, kid)]
        self.assertEqual(living(), [False, True])
        self.run_("original", f, "--why", "offline", "--index-kind", "tree")            # it was only a copied tree
        self.assertEqual(living(), [True, True])
        self.run_("person-add", "--name", "Other", "--origin", "x"), self.run_("relate", "parent", p, self.person("Kid 2")["id"], "--origin", "x")
        self.assertEqual(living(), [True, True])
        self.run_("original", f, "--why", "offline", "--index-kind", "register")
        self.assertEqual(living(), [False, True])
        self.run_("clarify-answer", f"search:{f}", "--reading", "married 18[?]0", "--user-said-yes")
        self.assertEqual(living(), [True, True])

    def test_event_fits_an_upper_limit_or_a_range(self):
        for birth, fits in (("bef 1950", True), ("vor dem 4. Juli 1950", True), ("1850-1950", True), ("bet 1850 and 1950", True), ("1850 bis 1950", True), ("1888", True),
                            ("1950", False), ("abt 1950", False), ("1890-1950", False), ("bet 1890 and 1950", False), ("1850 or 1950", False), ("1850 und 1950", False),
                            ("nach 1950", False), ("nicht vor 1950", False), ("vor 1850 or 1950", False), ("vor oder nach 1950", False), ("1950er", False)):
            self.assertEqual(H.event_fits({"birth": birth, "death": None}, 1888), fits, birth)
        for death, fits in (("bef 2020", True), ("1900-2020", True), ("2015", False), ("nach 2015", False)):
            self.assertEqual(H.event_fits({"birth": None, "death": death}, 1888), fits, death)
        p = self.person("Eva", "--birth", "bef 1950")["id"]
        ev = ("person-event", p, "--event", "married", "--date", "1900", "--search", self.find_(p))
        self.assertEqual(self.code(*ev), "ASK_USER")                    # it fits, but the user still says that this person is dead
        self.assertEqual(self.run_(*ev, "--user-said-yes")["latest_birth"], 1888)

    def test_event_of_a_copy_is_not_taken_over(self):
        import shutil
        p = self.person()["id"]
        w, mine = os.path.join(self.t.name, "w"), self.dir
        shutil.copytree(mine, w)
        self.dir = w
        self.run_("person-event", p, "--event", "child_died", "--date", "1858", "--search", self.find_(p), "--user-said-yes")
        self.dir = mine
        r = self.run_("merge", w)
        self.assertIn("child_died 1858", " ".join(r["notes"]))
        self.dir = w
        self.run_("person-event", p, "--event", "married", "--date", "2015", "--search", self.find_(p, "--again", "x"))
        self.dir = mine
        self.assertNotIn("2015", json.dumps(self.run_("merge", w)))
        self.assertTrue(self.run_("family", p)["person"]["maybe_living"])

    def test_event_export_hides_living(self):
        p = self.person()["id"]
        self.run_("person-event", p, "--event", "married", "--date", "1990", "--search", self.find_(p))
        files = {os.path.basename(f): Path(f).read_text("utf-8-sig") for f in self.run_("export")["files"]}
        self.assertNotIn("1990", files["event.csv"])
        self.assertNotIn("1990", files["person.csv"])

    # ---------- 7: "vor" ----------
    def test_before_in_other_languages(self):
        for d, y in (("vor 1771", 1771), ("vor 04.07.1858", 1858), ("vor dem 4. Juli 1858", 1858), ("avant 1771", 1771), ("avant le 4 juillet 1858", 1858), ("antes de 1771", 1771),
                     ("prima del 1771", 1771), ("voor 1771", 1771), ("bef 1771", 1771), ("before 1771", 1771)):
            self.assertEqual(H.year_max(d), y, d)
            self.assertIsNone(H.exact_year(d), d)                       # an upper limit is not a date
            self.assertFalse(self.person("P " + d, "--birth", d)["searchable"] is False, d)
        for d in ("nach 1771", "nicht vor 1771", "after 1771", "après 1771", "después de 1771", "dopo 1771", "na 1771", "vor oder nach 1771"):
            self.assertIsNone(H.year_max(d), d)
            self.assertFalse(self.person("N " + d, "--birth", d)["searchable"], d)
        self.assertTrue(H.may_be_living(dict(deceased=0, birth="vor 1950", death=None)))
        self.assertEqual(H.ged_date("vor 1771"), "BEF 1771")

    # ---------- 6: a folder that forbids deleting ----------
    def test_no_delete_is_said_in_plain_words(self):
        from unittest import mock
        with mock.patch.object(H.Book, "connect", side_effect=sqlite3.OperationalError("disk I/O error")):
            self.assertEqual(self.code("status"), "DATABASE")           # deleting works here: another fault, named as it is
            with mock.patch.object(H.os, "remove", side_effect=PermissionError(1, "Operation not permitted")):
                r = self.run_("status", ok=False)
        self.assertEqual(r["code"], "NO_DELETE")
        self.assertIn("does not allow deleting", r["message"]), self.assertIn("research.db-journal", r["instead"])

    @unittest.skipUnless(sys.platform == "darwin", "uses the access rights of macOS")
    def test_no_delete_for_real(self):
        self.person()
        subprocess.run(["chmod", "+a", "everyone deny delete_child", self.dir], check=True)
        subprocess.run(["chmod", "+a", "everyone deny delete", os.path.join(self.dir, "research.db")], check=True)
        try:
            codes = [self.run_("person-add", "--name", "X", "--origin", "x", ok=False)["code"] for _ in range(2)]
        finally:
            subprocess.run(["chmod", "-RN", self.dir], check=True)
        self.assertEqual(codes, ["NO_DELETE"] * 2)
        self.assertEqual(self.run_("status")["persons"], 1)             # allowed again: the book is whole


if __name__ == "__main__":
    unittest.main()
