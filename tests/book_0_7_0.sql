-- An invented research book as Ancestor Helper 0.7.0 wrote it. user_version is not part of a dump.
PRAGMA user_version=1;
BEGIN TRANSACTION;
CREATE TABLE book(id INTEGER PRIMARY KEY, place TEXT NOT NULL, faith TEXT, record TEXT, years TEXT,
  state TEXT NOT NULL CHECK(state IN('read','partly','open','blocked','offline')), missing TEXT, link TEXT, volume TEXT,
  search INTEGER REFERENCES search(id), created TEXT NOT NULL);
INSERT INTO "book" VALUES(1,'Dorf',NULL,'births','1850','partly',NULL,NULL,'A-1',3,'2026-12-24T22:11:34');
CREATE TABLE evidence(id INTEGER PRIMARY KEY, hypothesis INTEGER NOT NULL REFERENCES hypothesis(id),
  side TEXT NOT NULL CHECK(side IN('for','against')), text TEXT NOT NULL, search INTEGER REFERENCES search(id), link TEXT, at TEXT NOT NULL);
CREATE TABLE history(id INTEGER PRIMARY KEY, at TEXT NOT NULL, tbl TEXT NOT NULL, row INTEGER NOT NULL,
  field TEXT NOT NULL, old TEXT, reason TEXT NOT NULL);
INSERT INTO "history" VALUES(1,'2026-12-24T22:11:34','source',10,'confirmed',NULL,'user confirmed when adding');
CREATE TABLE host(host TEXT PRIMARY KEY, banned TEXT, pause_until TEXT, pause_reason TEXT, last_visit TEXT,
  limit_day TEXT, captcha TEXT);
CREATE TABLE howto(id INTEGER PRIMARY KEY, source INTEGER NOT NULL REFERENCES source(id), text TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE hypothesis(id INTEGER PRIMARY KEY, question INTEGER NOT NULL REFERENCES question(id), text TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK(status IN('open','likely','refuted','proven')), created TEXT NOT NULL);
CREATE TABLE index_kind(search INTEGER PRIMARY KEY REFERENCES search(id),
  kind TEXT NOT NULL CHECK(kind IN('register','transcription','tree','unknown')));
CREATE TABLE inferred(relation INTEGER PRIMARY KEY REFERENCES relation(id), reason TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE owner(question INTEGER PRIMARY KEY REFERENCES question(id), line TEXT, session TEXT, at TEXT NOT NULL);
CREATE TABLE parked(key TEXT PRIMARY KEY, reason TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE person(id INTEGER PRIMARY KEY, name TEXT NOT NULL, sex TEXT, birth TEXT, birth_place TEXT, death TEXT,
  death_place TEXT, deceased INTEGER NOT NULL DEFAULT 0, origin TEXT NOT NULL, external_id TEXT, note TEXT,
  released TEXT, latest_birth INTEGER, refuted TEXT, created TEXT NOT NULL, surname TEXT);
INSERT INTO "person" VALUES(1,'Anna Muster',NULL,'1850',NULL,NULL,NULL,0,'told by user',NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34',NULL);
INSERT INTO "person" VALUES(2,'Karl Beispiel',NULL,'vor 1771',NULL,NULL,NULL,0,'told by user',NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34',NULL);
CREATE TABLE proof(id INTEGER PRIMARY KEY REFERENCES search(id),
  seen TEXT NOT NULL CHECK(seen IN('original','index')), why TEXT, at TEXT NOT NULL);
CREATE TABLE question(id INTEGER PRIMARY KEY, person INTEGER NOT NULL REFERENCES person(id), text TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK(status IN('open','closed')), answer TEXT, created TEXT NOT NULL,
  UNIQUE(person,text));
INSERT INTO "question" VALUES(1,1,'parents of Anna?','open',NULL,'2026-12-24T22:11:34');
INSERT INTO "question" VALUES(2,2,'parents of Karl?','open',NULL,'2026-12-24T22:11:34');
CREATE TABLE reader(search INTEGER PRIMARY KEY REFERENCES search(id), by TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE relation(id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN('parent','spouse')),
  a INTEGER NOT NULL REFERENCES person(id), b INTEGER NOT NULL REFERENCES person(id), origin TEXT NOT NULL,
  refuted TEXT, married TEXT, married_place TEXT, UNIQUE(kind,a,b), CHECK(a<>b));
CREATE TABLE relproof(relation INTEGER PRIMARY KEY REFERENCES relation(id), search INTEGER NOT NULL REFERENCES search(id), at TEXT NOT NULL);
CREATE TABLE search(id INTEGER PRIMARY KEY, question INTEGER NOT NULL REFERENCES question(id),
  source INTEGER NOT NULL REFERENCES source(id), scope_key TEXT NOT NULL, years TEXT, pages TEXT, spellings TEXT,
  result TEXT NOT NULL, note TEXT, link TEXT, image TEXT, image_hash TEXT, confirmed TEXT, refuted TEXT,
  repeat_reason TEXT, at TEXT NOT NULL);
INSERT INTO "search" VALUES(1,1,10,'|film 1234567 bild 40 60|muster,mustr',NULL,'Film 1234567, Bild 40-60','Muster, Mustr','not_found',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
INSERT INTO "search" VALUES(2,1,10,'|bilder 5 7 und 9 11|',NULL,'Bilder 5, 7 und 9-11',NULL,'not_found',NULL,'https://films.example/search/film/007654321?i=4',NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
INSERT INTO "search" VALUES(3,1,10,'1850|images 1 20||dorf||births|a 1','1850','images 1-20',NULL,'not_found',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
INSERT INTO "search" VALUES(4,1,10,'|film 1234567 und film 1234568 bild 80 90|',NULL,'Film 1234567 und Film 1234568, Bild 80-90',NULL,'not_found',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
INSERT INTO "search" VALUES(5,1,10,'|film 1234567 bilder 100 120 nur stichprobenartig|',NULL,'Film 1234567, Bilder 100-120 nur stichprobenartig',NULL,'not_found',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
INSERT INTO "search" VALUES(6,1,10,'1851|s 12 14|','1851','S. 12-14',NULL,'not_found',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-12-24T22:11:34');
CREATE TABLE setting(key TEXT PRIMARY KEY, value TEXT NOT NULL);
INSERT INTO "setting" VALUES('leads','fair');
INSERT INTO "setting" VALUES('mode','expert');
INSERT INTO "setting" VALUES('setup','done');
CREATE TABLE source(id INTEGER PRIMARY KEY, name TEXT NOT NULL, url TEXT NOT NULL UNIQUE, host TEXT NOT NULL,
  place TEXT, years TEXT, light TEXT NOT NULL, evidence TEXT, checked TEXT, access TEXT, methods TEXT NOT NULL DEFAULT 'api', note TEXT, useful TEXT,
  confirmed TEXT, created TEXT NOT NULL);
INSERT INTO "source" VALUES(1,'Family papers and relatives','https://family.invalid/','family.invalid','world',NULL,'unknown',NULL,NULL,NULL,'api','Not a website. Use it to log what papers and relatives say.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(2,'Public web search','https://websearch.invalid/','websearch.invalid','world',NULL,'unknown',NULL,NULL,NULL,'api','Not an archive. Use it to log ordinary web searches.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(3,'WikiTree','https://api.wikitree.com/','api.wikitree.com','world',NULL,'green','https://github.com/wikitree/wikitree-api','2026-12-10','free, no account for public profiles','api','User-made trees: leads, never proof. Command: wikitree',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(4,'US National Archives Catalog','https://catalog.archives.gov/','catalog.archives.gov','USA',NULL,'green','https://www.archives.gov/research/catalog/help/api','2026-12-10','API with free key requested by email','api','API only, no bulk download, do not store results. No command built yet: give the user the link.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(5,'FamilySearch','https://www.familysearch.org/','familysearch.org','world',NULL,'red',NULL,'2026-12-10','free account','api','Hand round, unless the user allows it.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(6,'Matricula','https://data.matricula-online.eu/','data.matricula-online.eu','Europe, church books',NULL,'red',NULL,'2026-12-10','free, no account','api','Clause 7 bans scripts and AI agents. Hand round only.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(7,'MyHeritage','https://www.myheritage.com/','myheritage.com','world',NULL,'red',NULL,'2026-12-10','account, partly paid','api','Hand round only.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(8,'Ancestry','https://www.ancestry.com/','ancestry.com','world',NULL,'red',NULL,'2026-12-10','account, paid','api','Hand round only.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(9,'Geni','https://www.geni.com/','geni.com','world',NULL,'red',NULL,'2026-12-10','account','api','Hand round only.',NULL,NULL,'2026-12-24T22:11:33');
INSERT INTO "source" VALUES(10,'Film archive','https://films.example/','films.example',NULL,NULL,'yellow','terms not readable','2026-12-24',NULL,'api',NULL,NULL,'2026-12-24T22:11:34','2026-12-24T22:11:34');
CREATE TABLE visit(id INTEGER PRIMARY KEY, source INTEGER NOT NULL REFERENCES source(id),
  question INTEGER NOT NULL REFERENCES question(id), host TEXT NOT NULL, method TEXT NOT NULL, at TEXT NOT NULL);
CREATE UNIQUE INDEX person_ext ON person(origin, external_id) WHERE external_id IS NOT NULL;
CREATE INDEX search_key ON search(question, source, scope_key);
COMMIT;
