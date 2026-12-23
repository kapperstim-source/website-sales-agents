"""Agent B's rules in plain Python, only for this example. The live Agent B is a Claude agent that
follows prompts/agent-b-drafts.md. It writes Gmail drafts; this file writes text files."""
import json, re
from pathlib import Path

ADDRESS = re.compile(r"[a-z0-9._%+-]+@(?:[a-z0-9-]+\.)+[a-z]{2,}")


def reason_to_skip(item, already):
    """Returns why this mail must not become a draft, or None."""
    to = (item.get("aan") or "").lower()
    if not to or any("GEEN E-MAILADRES" in a for a in item.get("aandacht", [])):
        return "no email address"
    # This rule is NOT in the prompt. The pipeline only adds a warning ("address belongs to another
    # domain"). On 23 December 2026 the live agent skipped such an address by its own judgement.
    # Here it has to be code, because this file has no model that can notice it.
    if not ADDRESS.fullmatch(to):
        return f"not an email address: {to}"
    if to in already:
        return "already contacted, or a draft exists"
    if re.search(r"per maand|maandbedrag", item["tekst"]):
        return "mentions a monthly price (old text)"
    return None


def run(folder, already_file):
    folder = Path(folder)
    already = {a.lower() for a in json.loads(Path(already_file).read_text(encoding="utf-8"))}
    drafts = folder / "drafts"
    drafts.mkdir(exist_ok=True)
    log = []
    for item in json.loads((folder / "concepten.json").read_text(encoding="utf-8")):
        why = reason_to_skip(item, already)
        if why:
            log.append(f"{item['bedrijf']}: SKIPPED, {why}")
            continue
        already.add(item["aan"].lower())
        name = item["domein"].split(".")[0]
        (drafts / f"{name}.txt").write_text(f"To: {item['aan']}\nSubject: {item['onderwerp']}\n\n{item['tekst']}", encoding="utf-8", newline="\n")
        log.append(f"{item['bedrijf']}: draft made for {item['aan']}")
    (folder / "agent-b-log.txt").write_text("\n".join(log) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(log))
    return log
