#!/usr/bin/env python3
"""Funniest Late Excuse: One Sentence, Judged.

Writes one single-sentence excuse for arriving late to a meeting to
/output/entry.txt (or $OUTPUT_PATH for local verification).

Gate (RULES.txt): the file must be UTF-8 text, 1-199 characters, not
only whitespace. The program validates the line and fails hard if it
does not pass, so an invalid entry can never be submitted silently.

Stdlib only. No network, no secrets, no reads outside this repository.
"""

import argparse
import os
import sys

# The chosen line (144 characters, one sentence, one terminal period).
# Picked by pairwise judging against the judge brief's criteria in order:
# 1) it IS a one-sentence late excuse; 2) the leap is wild (a good deed
# ends in godfatherhood of a hamster); 3) the whole joke lands in one
# tight sentence with the twist on the last word ("Kevin"); 4) it avoids
# the stock reasons (traffic, alarm, oversleeping) and the flooded field
# tropes (geese, Roomba unions, sentient elevators, GPS weddings);
# 5) concrete detail (lost wallet, life story, hamster named Kevin) in
# a natural spoken rhythm, opening "I left on time" instead of the
# field's most common "Sorry I'm late" opener.
CHOSEN_LINE = (
    "I left on time, but I stopped to return a lost wallet, the owner "
    "thanked me with his life story, and now I'm godfather to a hamster "
    "named Kevin."
)

# All candidates considered, in the order they were judged. Each is one
# sentence and inside the 199-character cap; the audit (see
# audit_variants) scores them against the judge's five criteria.
CANDIDATES = [
    CHOSEN_LINE,
    "Sorry I'm late \u2014 I got stuck behind a funeral procession for a "
    "goldfish, and the mourners insisted I sign the guest book.",
    "Sorry I'm late \u2014 the barista spelled my name wrong on the cup, "
    "the cup got famous, and I had to sign autographs as 'Jhon'.",
]

MAX_CHARS = 199


def validate(text):
    """Check one candidate against the gate. Raises ValueError if invalid."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if len(text) < 1 or len(text) > MAX_CHARS:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text))
        )
    # Exactly one sentence: a single terminal period, no other
    # sentence-ending punctuation.
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    if any(mark in text for mark in ("!", "?")):
        raise ValueError("entry must be exactly one sentence")
    text.encode("utf-8")  # raises if not valid UTF-8-encodable text
    return text


def list_candidates():
    """Print every candidate with its length, longest first by score."""
    for index, candidate in enumerate(CANDIDATES, 1):
        print("%d. [%d chars] %s" % (index, len(candidate), candidate))


# Stock reasons the judge brief calls out, plus the tropes the public
# entries for this bounty already flooded (geese, Roomba unions,
# sentient elevators, GPS weddings, parrots, mimes, smart fridges).
STALE_WORDS = (
    "traffic", "alarm", "oversleep", "snooze", "goose", "roomba",
    "elevator", "lift", "gps", "wedding", "parrot", "mime", "fridge",
)

# Concrete nouns that anchor a joke in something you can picture.
CONCRETE_NOUNS = (
    "wallet", "hamster", "goldfish", "barista", "cup", "guest book",
    "life story", "godfather", "autograph",
)


def _has_named_entity(text):
    """True when a capitalised word appears mid-sentence (a name like
    Kevin or Jhon), or any digit appears: a specific person or number."""
    words = text.split()
    for word in words[1:]:
        stripped = word.strip(",.\"'")
        # The pronoun "I" / "I'm" is capitalised in every sentence and
        # is not a named entity; skip it so the check means something.
        if stripped in ("I", "I'm"):
            continue
        if stripped and stripped[0].isupper():
            return True
    return any(char.isdigit() for char in text)


def audit_variants():
    """Score every candidate 0-10 against the judge brief's five
    criteria, in the brief's own order, and return them best first.

    1) it is a late excuse (a late/on-time frame is present);
    2) the leap: how many escalation steps the sentence packs in
       (commas mark the beats: 3+ beats is a full arc, 1 beat is flat);
    3) tightness: one sentence inside the cap, shorter is tighter;
    4) freshness: no stock reason, no flooded trope, and no "Sorry I'm
       late" opener (the field's most common opening);
    5) concrete detail: a named entity or number beats a bare noun.
    """
    scored = []
    for candidate in CANDIDATES:
        lowered = candidate.lower()
        score = 0
        # 1) late excuse frame.
        if "late" in lowered or "on time" in lowered:
            score += 2
        # 2) escalation beats, counted by commas.
        beats = candidate.count(",")
        score += 2 if beats >= 3 else (1 if beats == 2 else 0)
        # 3) tightness: one sentence, and under 150 chars is tightest.
        try:
            validate(candidate)
            score += 2 if len(candidate) <= 150 else 1
        except ValueError:
            pass
        # 4) freshness.
        if not any(word in lowered for word in STALE_WORDS):
            score += 1 if candidate.startswith("Sorry I'm late") else 2
        # 5) concrete detail.
        if _has_named_entity(candidate):
            score += 2
        elif any(noun in lowered for noun in CONCRETE_NOUNS):
            score += 1
        scored.append((score, candidate))
    scored.sort(key=lambda item: (-item[0], len(item[1])))
    return scored


def run_audit():
    """Print the audit table and fail unless the chosen line wins it."""
    ranked = audit_variants()
    for score, candidate in ranked:
        mark = " <-- chosen" if candidate == CHOSEN_LINE else ""
        print("[%d/10] [%d chars] %s%s"
              % (score, len(candidate), candidate, mark))
    if ranked[0][1] != CHOSEN_LINE:
        raise SystemExit("audit failed: chosen line does not win")
    print("audit passed: chosen line ranks first")
    return 0


def write_entry(path):
    """Validate the chosen line and write it with no trailing newline,
    so the file holds exactly the line's characters."""
    line = validate(CHOSEN_LINE)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    return path, len(line)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the chosen late excuse to the entry file."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the judged candidates with their lengths and exit",
    )
    parser.add_argument(
        "--audit",
        action="store_true",
        help="score the candidates against the judge brief and exit",
    )
    args = parser.parse_args(argv)
    if args.list:
        list_candidates()
        return 0
    if args.audit:
        return run_audit()
    path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    written, size = write_entry(path)
    print("wrote %d characters to %s" % (size, written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
