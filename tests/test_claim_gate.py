import datetime as dt
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "claim_gate"))
from claim_gate import check_before_sending, check_claims, show_to_owner

SITE = "https://devoorbeeldschool.example"
PAGE = "<h1>Onze school</h1><script>var x='wij hebben een groot zwembad op school'</script><p>Elke leerling werkt vanaf groep 5 op een eigen Chromebook.</p>"
SENTENCE = "Op jullie site las ik dat leerlingen vanaf groep 5 een eigen Chromebook hebben."


def fetch(url):
    if url.endswith("/ict"):
        return PAGE
    raise OSError("not found")


def claim(**changes):
    return {"sentence": SENTENCE, "source": SITE + "/ict", "quote": "werkt vanaf groep 5 op een eigen Chromebook", **changes}


class Claims(unittest.TestCase):
    def errors(self, *claims, text=SENTENCE):
        return " | ".join(check_claims(text, list(claims), SITE, fetch))

    def test_true_quote_is_approved(self):
        self.assertEqual(self.errors(claim()), "")

    def test_invented_quote_is_rejected(self):
        self.assertIn("is not on", self.errors(claim(quote="alle leerlingen krijgen elke week typles")))

    def test_text_hidden_in_a_script_does_not_count(self):
        self.assertIn("is not on", self.errors(claim(quote="wij hebben een groot zwembad op school")))

    def test_unreachable_page_is_rejected(self):
        self.assertIn("is not on", self.errors(claim(source=SITE + "/weg")))

    def test_other_website_is_rejected(self):
        self.assertIn("not a page of the school", self.errors(claim(source="https://anders.example/ict")))

    def test_no_claims_is_rejected(self):
        self.assertIn("no claims", self.errors())

    def test_claim_must_be_in_the_mail(self):
        self.assertIn("not literally in the mail", self.errors(claim(), text="Beste team,"))


class Approval(unittest.TestCase):
    today = dt.date(2026, 12, 23)

    def mail(self):
        m = {"subject": "Blind leren typen", "text": "Beste team, ..."}
        show_to_owner(m, self.today)
        return m

    def test_seen_text_may_go(self):
        self.assertIsNone(check_before_sending(self.mail(), self.today))

    def test_changed_text_is_refused(self):
        m = self.mail(); m["text"] += " Nu met korting."
        self.assertIn("not seen", check_before_sending(m, self.today))

    def test_never_shown_is_refused(self):
        self.assertIn("not seen", check_before_sending({"subject": "a", "text": "b"}, self.today))

    def test_old_approval_is_refused(self):
        self.assertIn("older", check_before_sending(self.mail(), self.today + dt.timedelta(days=4)))

    def test_daily_limit(self):
        self.assertIn("already 15", check_before_sending(self.mail(), self.today, sent_today=15))


if __name__ == "__main__":
    unittest.main()
