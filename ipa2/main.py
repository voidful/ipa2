import itertools
from pathlib import Path
import re


_DATA = Path(__file__).resolve().parent / "data"
_ALIASES = {
    "zh": ("zho-s", "zho-t"),
    "zh-tw": ("zho-t",),
    "zh-hant": ("zho-t",),
    "zh-cn": ("zho-s",),
    "zh-hans": ("zho-s",),
}
# Normalize Latin letter width only after trying the original dictionary key.
# In particular, Japanese dictionaries include mixed-width entries.
_LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_NARROW = str.maketrans({chr(ord(c) + 0xFEE0): c for c in _LATIN})
_TOKEN = re.compile(r"[a-zA-ZＡ-Ｚａ-ｚ]+(?:'[a-zA-ZＡ-Ｚａ-ｚ]+)*|[0-9]+|[^\s]")


class IPA2:
    """Longest-match lookup in the bundled pronunciation dictionaries."""

    def __init__(self, lang="yue"):
        languages = [lang] if isinstance(lang, str) else lang
        if not isinstance(languages, (list, tuple)) or not languages:
            raise ValueError("provide a language code or a non-empty list of codes")
        self.data = {}
        for code in languages:
            self.data.update(self.load_lang_to_list(code))
        self._max_length = max(map(len, self.data))

    @staticmethod
    def available_languages():
        """Return the installed dictionary names, excluding aliases."""
        return sorted(path.stem for path in _DATA.glob("*.tsv"))

    def load_lang_to_list(self, lang):
        if not isinstance(lang, str):
            raise ValueError("language codes must be strings")
        code = lang.strip().lower().replace("_", "-")
        installed = self.available_languages()
        entries = {}
        for name in _ALIASES.get(code, (code,)):
            if name not in installed:
                raise ValueError("Unknown language {!r}. See IPA2.available_languages().".format(lang))
            with (_DATA / (name + ".tsv")).open(encoding="utf-8-sig") as file:
                for line in file:
                    word, readings = line.rstrip("\r\n").split("\t", 1)
                    entries[word] = readings
        return entries

    def convert_sent(self, input="測試的句子", max_results=None):
        """Return (candidate readings, unmatched tokens), both lists in input order.

        Set max_results to limit the Cartesian product for ambiguous phrases.
        """
        if not isinstance(input, str):
            raise TypeError("input must be a string")
        if max_results is not None and (not isinstance(max_results, int)
                                        or isinstance(max_results, bool) or max_results < 1):
            raise ValueError("max_results must be a positive integer or None")
        tokens = _TOKEN.findall(input)
        options, unmatched = [], []
        start = 0
        while start < len(tokens):
            # A dictionary key cannot span more tokens than its character count.
            end = min(len(tokens), start + self._max_length)
            for stop in range(end, start, -1):
                word = "".join(tokens[start:stop])
                value = self.data.get(word) or self.data.get(word.lower())
                if value is None:
                    folded = word.translate(_NARROW)
                    if folded != word:
                        value = self.data.get(folded) or self.data.get(folded.lower())
                if value is not None:
                    options.append(value.split(","))
                    start = stop
                    break
            else:
                unmatched.append(tokens[start])
                start += 1

        if not options:
            return [], unmatched
        products = itertools.islice(itertools.product(*options), max_results)
        return [" ".join(reading) for reading in products], unmatched
