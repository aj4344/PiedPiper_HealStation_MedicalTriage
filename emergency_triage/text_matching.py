"""
Symptom text matching
=====================
Phrase matching for the keyword triage layer.

Plain substring checks caused two kinds of dangerous mistakes:

* missed emergencies: "I can’t breathe" (curly apostrophe), "cant breathe",
  "my left arm is numb" or "सीने में बहुत दर्द" did not match any phrase;
* false alarms: "tia" matched inside "essential", "poison" matched
  "poison ivy", and "no chest pain" counted as chest pain.

This module normalises the text, matches whole words only, allows a few
filler words inside a phrase, and marks a match as negated ("no chest pain")
or historical ("my father died of a stroke") so callers can ignore it.

Phrase syntax (one phrase = space-separated tokens):

* ``word``      the word itself, whole-word match
* ``word*``     any word starting with ``word`` (``radiat*`` -> radiating)
* ``a|b|c``     any one of the alternatives (each may end with ``*``)
* ``~``         zero to three filler words ("lift ~ arm" -> "lift my left arm")
* ``<num>``     a number
* ``re:...``    a raw regular expression for this token
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, List, Sequence

# Devanagari vowel signs and virama are not \w in Python's re module, so they
# are listed explicitly to keep Hindi and Marathi words in one piece.
_DEVANAGARI = "\u0900-\u097F"
_WORD = rf"\w{_DEVANAGARI}'"

_GAP = r"(?:[^\s.,;:!?।]+\s+){0,3}"

# Apostrophe look-alikes produced by phone keyboards and word processors.
_APOSTROPHES = re.compile(r"[\u2018\u2019\u201B\u02BC\u2032\u00B4`]")

# Contractions are expanded so "can't", "can’t", "cant" and "can not" all
# become "cannot", and "doesn't" becomes "does not".
_CONTRACTIONS = [
    (re.compile(r"\bcan'?t\b"), "cannot"),
    (re.compile(r"\bcan not\b"), "cannot"),
    (re.compile(r"\bwon'?t\b"), "will not"),
    (re.compile(r"\bshan'?t\b"), "shall not"),
    (re.compile(r"\b(\w+)n't\b"), r"\1 not"),
    (re.compile(r"\b(do|does|did|is|are|was|were|could|would|should|has|have|had|need)nt\b"), r"\1 not"),
]

# Nukta forms (ज़, ढ़, फ़ ...) are written both ways; keep the base letter.
_NUKTA_PRECOMPOSED = {
    "\u0958": "\u0915", "\u0959": "\u0916", "\u095A": "\u0917", "\u095B": "\u091C",
    "\u095C": "\u0921", "\u095D": "\u0922", "\u095E": "\u092B", "\u095F": "\u092F",
}

# Words that end the scope of a negation or of a history cue.
_CLAUSE_BREAK = re.compile(
    r"[.,;:!?\n।|]"
    r"|(?<![\w\u0900-\u097F])(?:but|however|although|though|except|yet|and|also|plus|now|then|"
    r"while|whereas|lekin|magar|aur|लेकिन|मगर|परंतु|और|आणि|पण)(?![\w\u0900-\u097F])"
)

_NEGATION_BEFORE = {
    "no", "not", "never", "without", "denies", "deny", "denied", "denying", "nor", "none",
}
_NEGATION_BEFORE_PHRASES = ("negative for", "free of", "absence of", "ruled out")

# Phrases that contain a negation word but do not negate the symptom.
_PSEUDO_NEGATIONS = re.compile(
    r"\b(?:not sure|not certain|no idea|not only|not just|do not know|did not know|"
    r"not stop\w*|will not stop|does not stop|did not stop|not go\w* away|not improv\w*|"
    r"not get\w* better|no relief|no better|not better|no longer)\b"
)

# Hindi / Marathi / Hinglish negations come after the word they negate.
_NEGATION_AFTER = {"नहीं", "नही", "नाही", "नाहीये", "नाहीत", "nahi", "nahin", "nai", "nhi"}
# "दर्द कम नहीं हो रहा" = the pain is NOT going down: not a negation.
_PSEUDO_AFTER_FIRST = {"कम", "kam", "रुक", "ruk", "रुकत", "थांबत", "थांब", "band", "बंद", "कमी"}
# "खून नहीं रुक रहा" = the bleeding does not stop: not a negation either.
_PSEUDO_AFTER_SECOND = ("रुक", "ruk", "थांब", "जा", "ja", "jaa", "ghat", "घट", "कम", "kam")

_HISTORY_BEFORE = re.compile(
    r"\b(?:history of|died of|died from|died due to|passed away|previous|prior)\b"
)
_HISTORY_AFTER = re.compile(
    r"^\s*(?:\S+\s+){0,4}?(?:(?:\d+|a|few|many|several|some|two|three|ten)\s+"
    r"(?:years?|yrs?|months?|decades?)\s+(?:ago|back)|last year|as a child|in childhood|"
    r"साल पहले|saal pehle|वर्षांपूर्वी)"
)


def normalize(text: str) -> str:
    """Lower-case, unify apostrophes, expand contractions, simplify Devanagari."""
    if not text:
        return ""
    text = _APOSTROPHES.sub("'", text)
    text = text.lower()
    for src, dst in _NUKTA_PRECOMPOSED.items():
        text = text.replace(src, dst)
    text = text.replace("\u093C", "")            # combining nukta
    text = text.replace("\u0901", "\u0902")      # chandrabindu -> anusvara
    text = text.replace("\u0964", " । ")         # danda as clause break
    text = re.sub(r"(?<=\w)-(?=\w)", " ", text)  # mini-stroke -> mini stroke
    for pattern, replacement in _CONTRACTIONS:
        text = pattern.sub(replacement, text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return text.strip()


def _token_regex(token: str) -> str:
    if token.startswith("re:"):
        return f"(?:{token[3:]})"
    if token == "<num>":
        return r"\d+(?:\.\d+)?"
    alternatives = []
    for alt in token.split("|"):
        if alt.endswith("*"):
            alternatives.append(re.escape(alt[:-1]) + f"[{_WORD}]*")
        else:
            alternatives.append(re.escape(alt))
    return alternatives[0] if len(alternatives) == 1 else "(?:" + "|".join(alternatives) + ")"


@lru_cache(maxsize=4096)
def compile_phrase(phrase: str) -> "re.Pattern[str]":
    tokens = normalize(phrase).split() if not phrase.startswith("re:") else [phrase]
    if not tokens:
        raise ValueError("empty phrase")
    body = ""
    gap_pending = False
    for token in tokens:
        if token == "~":
            gap_pending = True
            continue
        piece = _token_regex(token)
        if body:
            body += r"\s+" + (_GAP if gap_pending else "") + piece
        else:
            body = piece
        gap_pending = False
    return re.compile(rf"(?<![{_WORD}]){body}(?![{_WORD}])")


@dataclass(frozen=True)
class Mention:
    """One phrase found in the text."""

    phrase: str
    text: str
    start: int
    end: int
    negated: bool
    historical: bool

    @property
    def active(self) -> bool:
        """A current, non-negated symptom."""
        return not (self.negated or self.historical)


def _clause_bounds(text: str, start: int, end: int) -> tuple[int, int]:
    clause_start = 0
    for m in _CLAUSE_BREAK.finditer(text, 0, start):
        clause_start = m.end()
    nxt = _CLAUSE_BREAK.search(text, end)
    clause_end = nxt.start() if nxt else len(text)
    return clause_start, clause_end


def _is_negated(text: str, start: int, end: int, clause_start: int, clause_end: int) -> bool:
    before = _PSEUDO_NEGATIONS.sub(" _ ", text[clause_start:start])
    before_tokens = before.split()[-6:]
    if any(tok.strip("'\"") in _NEGATION_BEFORE for tok in before_tokens):
        return True
    window = " ".join(before_tokens)
    if any(p in window for p in _NEGATION_BEFORE_PHRASES):
        return True

    after_tokens = text[end:clause_end].split()[:2]
    if after_tokens:
        first = after_tokens[0]
        if first in _NEGATION_AFTER:
            second = after_tokens[1] if len(after_tokens) > 1 else ""
            return not second.startswith(_PSEUDO_AFTER_SECOND)
        if len(after_tokens) > 1 and after_tokens[1] in _NEGATION_AFTER:
            # "दर्द है नहीं" is a negation, "दर्द कम नहीं" is not.
            return first not in _PSEUDO_AFTER_FIRST and first in {"है", "हैं", "hai", "आहे", "aahe", "ho", "हो"}
    return False


def _is_historical(text: str, start: int, end: int, clause_start: int, clause_end: int) -> bool:
    before = text[clause_start:start]
    if _HISTORY_BEFORE.search(before):
        return True
    return bool(_HISTORY_AFTER.search(text[end:clause_end]))


def find_mentions(text: str, phrases: Iterable[str], normalized: bool = False) -> List[Mention]:
    """Return every occurrence of the phrases in the text."""
    norm = text if normalized else normalize(text)
    mentions: List[Mention] = []
    for phrase in phrases:
        for m in compile_phrase(phrase).finditer(norm):
            cs, ce = _clause_bounds(norm, m.start(), m.end())
            mentions.append(
                Mention(
                    phrase=phrase,
                    text=m.group(0),
                    start=m.start(),
                    end=m.end(),
                    negated=_is_negated(norm, m.start(), m.end(), cs, ce),
                    historical=_is_historical(norm, m.start(), m.end(), cs, ce),
                )
            )
    return mentions


def active_phrases(text: str, phrases: Sequence[str], normalized: bool = False) -> List[str]:
    """Phrases describing a current symptom (not negated, not past history)."""
    seen: List[str] = []
    for mention in find_mentions(text, phrases, normalized=normalized):
        if mention.active and mention.phrase not in seen:
            seen.append(mention.phrase)
    return seen


def mentioned_phrases(text: str, phrases: Sequence[str], normalized: bool = False) -> List[str]:
    """Phrases mentioned and not negated, including past history (for risk factors)."""
    seen: List[str] = []
    for mention in find_mentions(text, phrases, normalized=normalized):
        if not mention.negated and mention.phrase not in seen:
            seen.append(mention.phrase)
    return seen


def has_active(text: str, phrases: Sequence[str], normalized: bool = False) -> bool:
    return bool(active_phrases(text, phrases, normalized=normalized))


def active_snippets(text: str, phrases: Sequence[str], normalized: bool = False) -> List[str]:
    """The patient's own words for each current symptom found (for display)."""
    seen: List[str] = []
    for mention in sorted(find_mentions(text, phrases, normalized=normalized), key=lambda m: m.start):
        if mention.active and mention.text not in seen:
            seen.append(mention.text)
    return seen
