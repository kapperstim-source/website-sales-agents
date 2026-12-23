#!/usr/bin/env python3
"""Runs the whole chain on invented businesses. No account, no network, nothing is sent.

    pip install -r pipeline/requirements.txt && playwright install chromium
    python demo.py

What is real:      everything in pipeline/. This is the code Agent A runs in production.
What is replaced:  the two functions that download from the internet. They read example/sites/ instead.
What is imitated:  Agent B. In production that is a Claude agent following prompts/agent-b-drafts.md.
                   replay_agent_b.py applies the same rules in plain Python, so you can run it without Claude.
"""
import argparse, os, shutil, sys, urllib.error, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "pipeline"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SITES = ROOT / "example" / "sites"
INPUT = ROOT / "example" / "input"
OUTPUT = "output"            # a saved copy of one run is in example/saved-run/
HAS_HTTPS = {"moderntuin.example", "bouwpakket-tuinen.example"}


def local_file(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme == "https" and u.hostname not in HAS_HTTPS:
        raise urllib.error.URLError("no https on this invented site")
    path = SITES / u.hostname / (u.path.lstrip("/") or "index.html")
    if not path.is_file():
        raise urllib.error.URLError("not found")
    return path


def fake_fetch(url, timeout=15, max_bytes=2_500_000, method="GET"):
    """Same signature and return value as sitescan.haal, but reads from disk."""
    if urllib.parse.urlsplit(url).hostname in HAS_HTTPS:
        url = url.replace("http://", "https://", 1)
    data = local_file(url).read_bytes()
    return 200, url, data if method == "GET" else b"", {"Content-Length": str(len(data)), "Content-Type": "text/html; charset=utf-8"}, 0.1


def use_invented_sites():
    import sitescan
    sitescan.haal = fake_fetch          # before extract is imported: it takes its own reference
    import extract, images
    extract.haal = fake_fetch
    images.download = lambda url, timeout=20: local_file(url).read_bytes()


def main(output=OUTPUT):
    os.chdir(ROOT)
    use_invented_sites()
    import weekronde
    import replay_agent_b
    output = Path(output)
    if output.exists():
        shutil.rmtree(output)
    print("== Agent A: scan, choose, build, check, write mails ==")
    weekronde.ronde(argparse.Namespace(
        werkmap=str(output), administratie=str(INPUT / "administration.json"), kalender=str(INPUT / "calendar.json"),
        config=None, voorraad=str(INPUT / "businesses"), aantal=10, max_scan=80, deploy=False, test=False,
        tijdslimiet=420, parallel=3, snel=True))
    print("\n== Agent B (imitated): remove duplicates and wrong addresses, make drafts ==")
    replay_agent_b.run(output, INPUT / "already-contacted.json")
    print("\n== Owner: reads every draft and sends it by hand. The chain stops here. ==")


if __name__ == "__main__":
    main()
