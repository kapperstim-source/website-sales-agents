"""Tests for the selection rules, the demo check (verify.py) and the imitated Agent B."""
import copy, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline")]
import demo
demo.use_invented_sites()
import sitescan, verify, weekronde
from replay_agent_b import reason_to_skip

EMPTY = {"prospects": {}, "overgeslagen": {}, "afgemeld": []}


def scan(name):
    s = sitescan.scan(f"http://{name}.example")
    s["domein"] = f"{name}.example"
    return s


class Selection(unittest.TestCase):
    def chosen(self, name, **admin):
        s = scan(name)
        return bool(weekronde.kies_kandidaten([s], {**EMPTY, **admin}, 10)), weekronde.reden_overslaan(s)

    def test_outdated_site_is_chosen(self):
        self.assertTrue(self.chosen("groenhof-tuinen")[0])

    def test_modern_site_is_skipped_for_its_score(self):
        ok, why = self.chosen("moderntuin")
        self.assertFalse(ok); self.assertTrue(why.startswith("s"), why)

    def test_site_builder_is_skipped(self):
        self.assertEqual(self.chosen("bouwpakket-tuinen"), (False, "p"))

    def test_stopped_business_is_skipped(self):
        self.assertEqual(self.chosen("oudeschuur-hoveniers"), (False, "z"))

    def test_opted_out_address_is_never_chosen(self):
        self.assertTrue(self.chosen("nooitmeer-tuinen")[0])
        self.assertFalse(self.chosen("nooitmeer-tuinen", afgemeld=["info@nooitmeer-tuinen.example"])[0])


class KnownFault(unittest.TestCase):
    def test_scanner_still_takes_a_script_version_for_an_address(self):
        """Documents the open bug of 23 December. If this test fails, the bug is fixed: update the README."""
        self.assertEqual(scan("berkenpad-hoveniers")["email"], "leaflet@1.7.1")


class AgentB(unittest.TestCase):
    item = {"aan": "info@groenhof-tuinen.example", "tekst": "Eenmalig 750 euro.", "aandacht": []}

    def why(self, already=(), **changes):
        return reason_to_skip({**copy.deepcopy(self.item), **changes}, set(already))

    def test_normal_mail_becomes_a_draft(self):
        self.assertIsNone(self.why())

    def test_wrong_address(self):
        self.assertIn("not an email", self.why(aan="leaflet@1.7.1"))

    def test_missing_address(self):
        self.assertIn("no email", self.why(aan=None))

    def test_duplicate(self):
        self.assertIn("already", self.why(already=["info@groenhof-tuinen.example"]))

    def test_old_price_text(self):
        self.assertIn("monthly", self.why(tekst="750 euro en 15 euro per maand"))


GOOD = """<!doctype html><html lang="nl"><head><meta charset="utf-8"><title>Goed</title><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body><main><h1>Goed</h1><p><a href="index.html">Home</a></p></main></body></html>"""
BAD = """<!doctype html><html><head><meta charset="utf-8"><title>Fout</title><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body><main><h1>Fout</h1><a href="bestaat-niet.html">Kapot</a><div style="width:3000px">breed</div><script>nietBestaandeFunctie()</script></main></body></html>"""


class DemoCheck(unittest.TestCase):
    """Uses a real browser (Playwright)."""
    def check(self, html):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "web").mkdir()
            (Path(d) / "web" / "index.html").write_text(html, encoding="utf-8")
            return verify.verifieer(d, log=lambda s: None, snel=True)

    def test_good_page_passes(self):
        self.assertTrue(self.check(GOOD)["ok"])

    def test_every_kind_of_fault_is_found(self):
        r = self.check(BAD)
        self.assertFalse(r["ok"])
        for kind in ("kapotte_links", "js_fouten", "axe_schendingen", "horizontale_scroll"):
            self.assertTrue(r[kind], kind)


if __name__ == "__main__":
    unittest.main()
