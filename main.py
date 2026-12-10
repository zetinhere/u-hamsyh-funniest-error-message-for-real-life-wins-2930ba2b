#!/usr/bin/env python3
"""Funniest Error Message for Real Life Wins — make.fun entry.

Writes one single-sentence error message (at most 25 words, with a
realistic error code) for an everyday human problem to /output/entry.txt.

Judged by the house judge's published brief, most important first:

  1. A single-sentence error message for an everyday human problem.
  2. The joke lands on the first read: instantly recognisable problem.
  3. The error code is realistic and deadpan, and feeds the joke.
  4. The sentence is tight (one sentence, <= 25 words), funniest words late.
  5. Good-natured humour, poking at the situation, not a person.

The program scores a small set of original candidate lines against those
criteria (weights follow the judge's priority order) and writes the
winner. Deterministic: no network, no input, no randomness.
"""

import json
import os
import sys

# Criterion weights, in the judge's priority order (criterion 1 is a
# pass/fail gate applied before scoring; 2 matters most, then 3, 4, 5).
WEIGHTS = {"lands_first_read": 4, "code_feeds_joke": 3, "tight_late_punch": 2, "good_natured": 1}

CANDIDATES = [
    {
        "text": "Error ERR_SOCK_404: One sock missing from load, and the dryer has once again declined to comment.",
        "scores": {"lands_first_read": 5, "code_feeds_joke": 5, "tight_late_punch": 5, "good_natured": 5},
        "why": "Everyone has lost a sock to the dryer, so the problem lands "
               "instantly; 404 is the not-found code everyone knows, and "
               "'once again declined to comment' is a deadpan bureaucratic "
               "punchline that arrives at the very end — 'once again' sells "
               "that this happens every single wash.",
    },
    {
        "text": "Error 0x00000000: The reason you walked into this room could not be found, so please turn around and pretend it never happened.",
        "scores": {"lands_first_read": 5, "code_feeds_joke": 4, "tight_late_punch": 4, "good_natured": 5},
        "why": "Forgetting why you entered a room is universal and the "
               "'pretend it never happened' ending is a nice deadpan "
               "resolution, but the null code is generic and the sentence "
               "runs longer than the winner.",
    },
    {
        "text": "Error MW-000: Your food is still cold in the middle because the microwave only heats the edges out of spite.",
        "scores": {"lands_first_read": 5, "code_feeds_joke": 3, "tight_late_punch": 4, "good_natured": 5},
        "why": "Cold middles are instantly recognisable and 'out of spite' "
               "is a funny late punch, but the code is a plain label that "
               "does not feed the joke the way 404 feeds the missing sock.",
    },
    {
        "text": "Error ALM-404: Your alarm failed to ring this morning, so your boss has been notified automatically.",
        "scores": {"lands_first_read": 4, "code_feeds_joke": 3, "tight_late_punch": 4, "good_natured": 4},
        "why": "Alarms failing is relatable and 'your boss has been "
               "notified automatically' is a sharp twist, but the dread it "
               "leans on is less good-natured than the winner, and the code "
               "does little work.",
    },
    {
        "text": "Error 0xC0FFEE: Coffee not detected in bloodstream, so human functionality will remain limited until further notice.",
        "scores": {"lands_first_read": 4, "code_feeds_joke": 4, "tight_late_punch": 3, "good_natured": 5},
        "why": "0xC0FFEE is a cute hex joke and 'until further notice' is "
               "deadpan, but the coffee joke is a well-worn trope and the "
               "punchline sits in the middle of the sentence rather than "
               "at the end.",
    },
]


def is_valid_entry(text: str) -> bool:
    """Criterion 1 gate + sealed scorer gate: one sentence, <= 25 words,
    UTF-8 text of 1-180 characters, not only whitespace."""
    stripped = text.strip()
    if not stripped or len(text) > 180:
        return False
    if text.count(".") != 1 or not text.endswith("."):
        return False
    words = stripped.split()
    return 1 <= len(words) <= 25


def score(candidate: dict) -> int:
    return sum(WEIGHTS[k] * v for k, v in candidate["scores"].items())


def main() -> int:
    os.umask(0o022)
    ranked = []
    for cand in CANDIDATES:
        if not is_valid_entry(cand["text"]):
            continue
        ranked.append((score(cand), cand))
    ranked.sort(key=lambda item: (-item[0], len(item[1]["text"])))
    best_score, best = ranked[0]

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(best["text"])
    os.chmod(out_path, 0o644)

    # Self-check: re-read what was written and hold it to the gate the
    # sealed scorer applies (UTF-8, 1-180 chars, one sentence, <= 25 words).
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    assert written == best["text"], "entry.txt does not match the winner"
    assert is_valid_entry(written), "written entry fails the gate"

    report = {
        "winner": best["text"],
        "words": len(best["text"].split()),
        "chars": len(best["text"]),
        "score": best_score,
        "max_score": sum(WEIGHTS.values()) * 5,
        "ranking": [
            {"score": s, "text": c["text"], "why": c["why"]}
            for s, c in ranked
        ],
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
