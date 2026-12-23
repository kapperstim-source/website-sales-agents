# Website sales agents

A small chain of Claude agents that I run every weekday. It looks for local businesses with an
outdated website, builds a demo of a new one, and prepares a sales email. I read and send every
email myself.

This repo is a clean copy with invented businesses. The pipeline code and the agent prompts are the
ones that run live. My real business list, customer data and keys are not here.

**Honest status on 23 December 2026: the chain runs, but it has not brought in a customer yet.**

## How it works

```text
  Agent A     finds businesses, scores their website,         06:47
     |        builds and checks a demo, writes the email
     |        (Agent A2 is a backup and stops if A is done)   07:17
     |
     |  handover file: concepten-<date>.json
     v
  Agent B     removes duplicates and wrong addresses          07:47
     |
     |  Gmail drafts
     v
  ~~~~~~~~~~  I read, finish and send each email  ~~~~~~~~~~
     |                                              ^
     v                                              |
  Business                                          |
     |-- replies -------> Inbox agent               |
     |                    labels and records it     |
     |                                              |
     '-- silent, 7 days -> Follow-up agent ---------'
                           writes one reminder, as a draft

  Shared memory: administration file, Gmail labels, customer database
```

| | What it gets |
|---|---|
| Data | Businesses from OpenStreetMap, and their own websites |
| Tools | Python, Google Drive, Gmail, Cloudflare Pages (to put demos online) |
| Memory | `administratie.json` (who was contacted, skipped or opted out), Gmail labels, a customer database |
| Models | Agents A, A2 and B: Claude Fable 5.1. Inbox and follow-up: Claude Opus 5 |
| Runs on | Claude scheduled tasks in the cloud, Monday to Friday |

**Why Python does most of the work.** Searching, scoring, building and the email text are fixed
Python code and templates, because they must give the same result every time. Claude runs that code,
moves the data between tools, reads incoming mail and handles what the code did not expect.

**Why there are separate agents.** Each session has about 8 minutes and one job. If A fails, A2 tries
again. If B fails, the handover file is still there. B also looks at A's work with fresh eyes.

## Try it

You need Python 3.12. No account and no keys. Nothing is sent.

```
pip install -r pipeline/requirements.txt
playwright install chromium
python demo.py
python -m unittest discover tests
```

GitHub runs the tests and the demo on Linux and macOS after every change. I run them on Windows.

`demo.py` runs the live pipeline on eight invented businesses. One becomes a draft:

| Invented business | What happens |
|---|---|
| Groenhof Tuinen | outdated site, demo built, **draft made** |
| Berkenpad Hoveniers | wrong address found, stopped by Agent B |
| Lindelaan Groen | contacted before, stopped by Agent B |
| Kaalgroen | too little of its own to build a demo |
| Moderntuin | website is fine |
| Bouwpakket Tuinen | uses a site builder |
| Oudeschuur Hoveniers | business has stopped |
| Nooitmeer Tuinen | opted out earlier |

The result of one run is in [example/saved-run](example/saved-run). This is the demo it built, with
"photos" drawn by a script:

![Homepage of the demo for the invented business Groenhof Tuinen](docs/demo-homepage.jpg)

## How do I know it works?

**Checks on each demo.** `verify.py` opens every page in a real browser. It looks for broken links,
JavaScript errors, accessibility problems (axe-core) and pages that are too wide for a phone.

**A second agent.** On 23 December, Agent A took `leaflet@1.7.1` for an email address. It is the
version number of a map script. The code added a warning and Agent B skipped the email. You can
replay this mistake with `demo.py`.

**A person at the end.** The agents are told to make drafts only, never to send.

**A stricter check, from another project.** I also have an agent that writes to schools about a typing
course. It may only say something about a school if it gives a page and a literal quote. Code then
opens that page and rejects the email if the quote is not there. A changed text needs my approval
again. See [claim_gate](claim_gate/claim_gate.py).

## Results

One live run of Agent A and B, 23 December 2026:

240 websites scanned, 13 promising, 11 demos built, 1 rejected as too thin, 10 emails prepared,
9 Gmail drafts made, 1 skipped because of the wrong address.

In total there were 292 businesses with an email address in the customer database. 74 were waiting
for a follow-up and 6 had opted out. There were **no positive replies and no customers**.

## What is not good yet

- **I am the bottleneck.** The agents make drafts faster than I send them. The 74 reminders were ready but not sent.
- **Failed checks do not block.** If `verify.py` finds a problem, the email gets a warning, but still goes on to Agent B.
- **The address mistake can happen again.** The search rule in `sitescan.py` is not fixed. A test in this repo shows it.
- **I do not measure email quality.** There is no scored test set, so I cannot prove that one text is better than another.
- **"Never send" is an instruction.** I have not blocked sending technically.
- **The live version has no automated tests.** I added the tests for this repo.

My next step would be to fix the address rule, let failed checks block, and score a fixed set of
emails before I make more of them.

## What is different from the live version

- All businesses, addresses, phone numbers and photos are invented. Domains end in `.example`.
- My contact details, private links and database ids are replaced. The prompts are otherwise unchanged.
- `demo.py` reads websites from disk instead of the internet.
- Agent B is imitated by [replay_agent_b.py](replay_agent_b.py), so you can run it without Claude. Live, it is a Claude agent with [this prompt](prompts/agent-b-drafts.md).
- The inbox and follow-up agents are here as prompts only.
- The upload to Cloudflare, the fonts and the business list are left out.
- Certificate checks are on here. In the live scanner they are off, because of a proxy in the cloud.
- `claim_gate.py` is a shortened and translated part of the live script.

## Where to look

| | |
|---|---|
| [prompts/](prompts) | the five agent prompts (Dutch) |
| [pipeline/weekronde.py](pipeline/weekronde.py) | the daily run: choose, build, check, hand over |
| [pipeline/sitescan.py](pipeline/sitescan.py) | scores a website from 0 to 100 |
| [pipeline/verify.py](pipeline/verify.py) | the browser checks |
| [claim_gate/](claim_gate) | the quote check and the approval check |
| [tests/](tests) | 25 tests |

The live code is in Dutch. Some words: *weekronde* = weekly round (it now runs daily), *concept* =
draft, *aandacht* = warning, *overgeslagen* = skipped, *afgemeld* = opted out, *te mager* = too thin.

I built this together with Claude Code.

`pipeline/vendor/axe.min.js` is axe-core by Deque Systems, under the Mozilla Public License 2.0.
