"""Small synthetic documents. Nothing here requires a reader, network or real book."""
import json
from pathlib import Path
import re
import struct
import sys
import tempfile
import unittest
from zipfile import ZipFile
import zlib

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ebook-to-chinese"
sys.path.insert(0, str(SKILL / "scripts"))

from coverage import audit  # noqa: E402
from epub_check import check  # noqa: E402
from preferences import read  # noqa: E402


def pixel(value):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes([0, value]))) + chunk(b"IEND", b""))


def book(path, **changes):
    def page(body, role=""):
        return ('<html xmlns="http://www.w3.org/1999/xhtml" '
                'xmlns:epub="http://www.idpf.org/2007/ops"><head><title>T</title>'
                '<link rel="stylesheet" href="../sheet.css"/></head>'
                f'<body epub:type="{role}">{body}</body></html>')

    entries = {
        "mimetype": b"application/epub+zip",
        "META-INF/container.xml": '<container><rootfiles><rootfile full-path="B/p.opf"/>'
                                  '</rootfiles></container>',
        "B/p.opf": '''<package xmlns="http://www.idpf.org/2007/opf" version="3.0">
          <metadata><meta name="cover" content="i"/></metadata><manifest>
          <item id="i" href="a%20b.png" media-type="image/png" properties="cover-image"/>
          <item id="c" href="p/c.xhtml" media-type="application/xhtml+xml"/>
          <item id="t" href="p/t.xhtml" media-type="application/xhtml+xml"/>
          <item id="b" href="p/b.xhtml" media-type="application/xhtml+xml"/>
          <item id="n" href="p/n.xhtml" media-type="application/xhtml+xml" properties="nav"/>
          <item id="s" href="sheet.css" media-type="text/css"/></manifest>
          <spine><itemref idref="c"/><itemref idref="t"/><itemref idref="b"/>
          <itemref idref="n"/></spine></package>''',
        "B/a b.png": pixel(12),
        "B/sheet.css": "img{max-height:95vh;object-fit:contain}",
        "B/p/c.xhtml": page('<div id="start"><img src="../a%20b.png"/></div>', "cover"),
        "B/p/t.xhtml": page('<img src="../a%20b.png"/>', "titlepage"),
        "B/p/b.xhtml": page("<p>河岸</p>"),
        "B/p/n.xhtml": page('<nav><a epub:type="cover" href="c.xhtml#start">封面</a></nav>'),
    }
    entries.update(changes)
    with ZipFile(path, "w") as z:
        for key, data in entries.items():
            z.writestr(key, data)
    return path


class TestPackage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.orig = book(Path(temp.name) / "a.epub")
        self.new = self.orig.with_name("b.epub")

    def test_nav_landmark_is_not_a_cover(self):
        out = check(self.orig)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["cover"], "B/a b.png")
        self.assertNotIn("B/p/n.xhtml", [p["page"] for p in out["front_pages"]])
        self.assertEqual(len(out["review"]), 2)
        self.assertEqual(out["device"], "未检查")

    def test_fragment_removed_by_replacing_cover(self):
        out = check(book(self.new, **{"B/p/c.xhtml": "<html/>"}))
        self.assertTrue(any("缺少锚点" in e for e in out["errors"]))

    def test_wrong_encoding(self):
        out = check(book(self.new, **{"B/a b.png": b"not a png"}))
        self.assertTrue(any("MIME" in e for e in out["errors"]))

    def test_duplicate_id(self):
        out = check(book(self.new, **{"B/p/b.xhtml": '<p id="n"><i id="n"/></p>'}))
        self.assertTrue(any("重复 ID" in e for e in out["errors"]))

    def test_cover_only(self):
        changed = {"B/a b.png": pixel(32)}
        self.assertFalse(check(book(self.new, **changed), self.orig)["errors"])
        changed["B/p/b.xhtml"] = "<p>误改</p>"
        self.assertTrue(check(book(self.new, **changed), self.orig)["errors"])

    def test_declarations_disagree(self):
        with ZipFile(self.orig) as z:
            opf = z.read("B/p.opf").replace(b'content="i"', b'content="j"')
        opf = opf.replace(b"</manifest>", b'<item id="j" href="b.png" media-type="image/png"/></manifest>')
        result = check(book(self.new, **{"B/p.opf": opf, "B/b.png": pixel(24)}))
        self.assertTrue(any("不同资源" in e for e in result["errors"]))

    def test_bad_manifest(self):
        with ZipFile(self.orig) as z:
            opf = z.read("B/p.opf").replace(b'idref="t"', b'idref="none"')
        self.assertTrue(check(book(self.new, **{"B/p.opf": opf}))["errors"])


class TestReview(unittest.TestCase):
    def test_skill_identity(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        interface = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn(f"name: {SKILL.name}", entry.split("---", 2)[1].splitlines())
        self.assertIn(f"${SKILL.name} ", interface)
        self.assertIn(f"skills/{SKILL.name}/scripts/preferences.py",
                      (ROOT / ".github/workflows/check.yml").read_text(encoding="utf-8"))

    def test_examples(self):
        self.assertEqual(read()["confirmed_error"], "revise")
        self.assertEqual(read(SKILL / "assets/alternative.json")["confirmed_error"], "annotate")

    def test_bad_preferences_cannot_fall_back(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "user.json"
            for change in ({"version": True}, {"version": 2}, {"typo": "test"}, {"cover": "new"}):
                path.write_text(json.dumps({**read(), **change}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read(path)
            for item in ('{"version":1}', '{"version":1,"version":1}'):
                path.write_text(item, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read(path)

    def test_incomplete_inventory(self):
        scope = {"source": "a", "units": ["p1", "fig"]}
        row = {"id": "p1", "note": "已核", "status": "checked"}
        log = {"source": "a", "reviews": [row]}
        self.assertEqual(audit(scope, log)["pending"], {"fig": "missing"})
        log["reviews"].append(dict(row, id="fig", status="blocked"))
        self.assertEqual(audit(scope, log)["pending"], {"fig": "blocked"})
        log["reviews"][1]["status"] = "applied"
        self.assertFalse(audit(scope, log)["pending"])
        with self.assertRaises(ValueError):
            audit(dict(scope, source="b"), log)
        log["reviews"].append(row)
        with self.assertRaises(ValueError):
            audit(scope, log)

    def test_local_links(self):
        for md in ROOT.rglob("*.md"):
            for url in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
                if "://" not in url:
                    self.assertTrue((md.parent / url.split("#")[0]).exists(), url)


if __name__ == "__main__":
    unittest.main()
