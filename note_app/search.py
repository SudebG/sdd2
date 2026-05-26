import re
import math
from typing import Optional

LINK_PATTERN = re.compile(r'\[\[(.+?)\]\]')

STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "can",
    "could", "may", "might", "shall", "should", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "through", "during",
    "before", "after", "above", "below", "between", "out", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "each", "every", "both", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "just", "also", "and", "but",
    "or", "if", "because", "until", "while", "about",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [t for t in tokens if t not in STOP_WORDS]


def porter_stem(word: str) -> str:
    w = word.lower()
    if len(w) <= 2:
        return w

    def _is_cons(s, i):
        ch = s[i]
        if ch in "aeiou":
            return False
        if ch == "y" and i > 0 and not _is_cons(s, i - 1):
            return False
        return True

    def _m(s):
        n = 0
        i = 0
        L = len(s)
        while i < L:
            if not _is_cons(s, i):
                i += 1
                while i < L and not _is_cons(s, i):
                    i += 1
                if i < L:
                    n += 1
            else:
                i += 1
        return n

    def _vowel_in_stem(s):
        return any(not _is_cons(s, i) for i in range(len(s)))

    def _double(s):
        return len(s) >= 2 and s[-1] == s[-2] and _is_cons(s, -1)

    def _cvc(s):
        if len(s) < 3:
            return False
        return (_is_cons(s, -3) and not _is_cons(s, -2)
                and _is_cons(s, -1) and s[-1] not in "wxy")

    # Step 1a
    if w.endswith("sses"):
        w = w[:-2]
    elif w.endswith("ies"):
        w = w[:-2]
    elif w.endswith("ss"):
        pass
    elif w.endswith("s"):
        w = w[:-1]

    # Step 1b
    step1b_done = False
    if w.endswith("eed"):
        stem = w[:-3]
        if _m(stem) > 0:
            w = stem + "ee"
            step1b_done = True
    elif w.endswith("ed"):
        stem = w[:-2]
        if _vowel_in_stem(stem):
            w = stem
            step1b_done = True
    elif w.endswith("ing"):
        stem = w[:-3]
        if _vowel_in_stem(stem):
            w = stem
            step1b_done = True

    if step1b_done:
        if w.endswith("at"):
            w += "e"
        elif w.endswith("bl"):
            w += "e"
        elif w.endswith("iz"):
            w += "e"
        elif _double(w) and w[-1] not in "lsz":
            w = w[:-1]
        elif _m(w) == 1 and _cvc(w):
            w += "e"

    # Step 1c
    if w.endswith("y") and _vowel_in_stem(w[:-1]):
        w = w[:-1] + "i"

    # Step 2
    step2_map = {
        "ational": "ate", "tional": "tion", "enci": "ence", "anci": "ance",
        "izer": "ize", "abli": "able", "alli": "al", "entli": "ent",
        "eli": "e", "ousli": "ous", "ization": "ize", "ation": "ate",
        "ator": "ate", "alism": "al", "iveness": "ive", "fulness": "ful",
        "ousness": "ous", "aliti": "al", "iviti": "ive", "biliti": "ble",
    }
    for suffix, repl in step2_map.items():
        if w.endswith(suffix):
            stem = w[:-len(suffix)]
            if _m(stem) > 0:
                w = stem + repl
            break

    # Step 3
    step3_map = {
        "icate": "ic", "ative": "", "alize": "al", "iciti": "ic",
        "ical": "ic", "ful": "", "ness": "",
    }
    for suffix, repl in step3_map.items():
        if w.endswith(suffix):
            stem = w[:-len(suffix)]
            if _m(stem) > 0:
                w = stem + repl
            break

    # Step 4
    step4_done = False
    for suffix in ["al", "ance", "ence", "er", "ic", "able", "ible", "ant",
                   "ement", "ment", "ent", "ou", "ism", "ate", "iti", "ous",
                   "ive", "ize"]:
        if w.endswith(suffix):
            stem = w[:-len(suffix)]
            if _m(stem) > 1:
                w = stem
            step4_done = True
            break
    if not step4_done and w.endswith("ion"):
        stem = w[:-3]
        if _m(stem) > 1 and (stem.endswith("s") or stem.endswith("t")):
            w = stem

    # Step 5a
    if w.endswith("e"):
        stem = w[:-1]
        if _m(stem) > 1 or (_m(stem) == 1 and not _cvc(stem)):
            w = stem

    # Step 5b
    if w.endswith("ll") and _m(w[:-2]) > 1:
        w = w[:-1]

    return w


def stem_tokens(tokens: list[str]) -> list[str]:
    return [porter_stem(t) for t in tokens]


class SearchEngine:
    def __init__(self, notes):
        self._notes = [n for n in notes if n.deleted_at is None]
        self._index = self._build_index()

    def _build_index(self):
        index = {}
        for note in self._notes:
            text = f"{note.title} {note.content}"
            tokens = stem_tokens(tokenize(text))
            tf: dict[str, int] = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            index[note.id] = tf
        return index

    def _idf(self, term: str) -> float:
        n = len(self._notes)
        if n == 0:
            return 0.0
        df = sum(1 for tf in self._index.values() if term in tf)
        return math.log((n - df + 0.5) / (df + 0.5) + 1.0) if df > 0 else 0.0

    def search(self, query: str) -> list[tuple]:
        if not query.strip():
            return []

        include_terms = []
        exclude_terms = []
        parts = re.findall(r'(?:OR|NOT|\S+)', query.strip())

        i = 0
        has_or = "OR" in [p.upper() for p in parts]
        while i < len(parts):
            part = parts[i]
            if part.upper() == "OR":
                i += 1
                continue
            if part.upper() == "NOT" or part.startswith("-"):
                token = parts[i + 1] if part.upper() == "NOT" else part[1:]
                exclude_terms.append(token)
                i += 2 if part.upper() == "NOT" else 1
                continue
            include_terms.append(part)
            i += 1

        results = []
        for note in self._notes:
            text = f"{note.title} {note.content}"
            tokens = stem_tokens(tokenize(text))
            raw_tokens = tokenize(text)

            if has_or:
                any_match = False
                for term in include_terms:
                    stemmed = porter_stem(term.lower())
                    if stemmed in tokens or term.lower() in raw_tokens:
                        any_match = True
                        break
                if not any_match:
                    continue
            else:
                all_match = True
                for term in include_terms:
                    stemmed = porter_stem(term.lower())
                    found = stemmed in tokens or term.lower() in raw_tokens
                    if not found:
                        all_match = False
                        break
                if not all_match:
                    continue

            if exclude_terms:
                excluded = False
                for term in exclude_terms:
                    stemmed = porter_stem(term.lower())
                    if stemmed in tokens or term.lower() in raw_tokens:
                        excluded = True
                        break
                if excluded:
                    continue

            score = 0.0
            for term in include_terms:
                stemmed = porter_stem(term.lower())
                tf = self._index.get(note.id, {}).get(stemmed, 0)
                if tf == 0 and term.lower() in raw_tokens:
                    tf = raw_tokens.count(term.lower())
                idf = self._idf(stemmed)
                score += (1 + math.log(tf)) * idf if tf > 0 else 0

            results.append((note, score))

        results.sort(key=lambda x: -x[1])
        return results

    def get_all_notes(self):
        return self._notes

    def extract_links(self, content: str) -> list[str]:
        return LINK_PATTERN.findall(content)

    def find_backlinks(self, note_id: str) -> list[tuple]:
        target = next((n for n in self._notes if n.id == note_id), None)
        if target is None:
            return []
        target_title = target.title.lower().strip()
        if not target_title:
            return []
        results = []
        for note in self._notes:
            if note.id == note_id:
                continue
            links = self.extract_links(note.content)
            if any(target_title == l.lower().strip() for l in links):
                results.append(note)
        return results
