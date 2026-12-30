# IPA2

Look up candidate IPA transcriptions using bundled dictionaries. All lookups
run locally. From this checkout install with `python -m pip install .`.

[Package definition](setup.py) · [Transcription code](ipa2)

## Try a sentence

```python
from ipa2 import IPA2

cantonese = IPA2("yue")
readings, unmatched = cantonese.convert_sent("你好")
print(readings)   # ['lei˩˧hou˧˥', 'nei˩˧hou˧˥']
print(unmatched)  # []

mandarin = IPA2("zh-TW")
print(mandarin.convert_sent("歡迎，Hello！"))
# (['xwan˥˥ɪŋ˧˥'], ['，', 'Hello', '！'])
```

`convert_sent` returns a pair of lists. The first contains combinations of
dictionary readings, using the longest matching entries first. The second
lists unmatched tokens in input order, including punctuation. When nothing
matches, the first list is empty. Earlier versions returned a single empty
string in that case.

Full-width Latin letters can also match English dictionary entries. An
exact spelling in the selected dictionary takes priority. Missing words
and punctuation keep their original spelling.

```python
from ipa2 import IPA2

lookup = IPA2(["zh-TW", "eng-us"])
assert lookup.convert_sent("歡迎，Ｈｅｌｌｏ！") == lookup.convert_sent("歡迎，Hello！")
```

## Pick a dictionary

| Code | Dictionary |
| --- | --- |
| `yue` (default) | Cantonese |
| `zho-t`, `zh-TW`, `zh-Hant` | Mandarin in traditional characters |
| `zho-s`, `zh-CN`, `zh-Hans` | Mandarin in simplified characters |
| `zh` | Both Mandarin dictionaries, traditional entries take precedence |
| `eng-us`, `eng-uk` | US or UK English |

```python
print(IPA2.available_languages())  # installed TSV names
mixed = IPA2(["yue", "eng-us"])
readings, unmatched = mixed.convert_sent("你好 Hello!", max_results=2)
```

For a list of dictionaries, later entries take precedence on duplicate keys.
Lookups try the original spelling, then lowercase. Multiple readings multiply
across words. Set a positive `max_results` to limit the combinations produced
for long inputs. The default `None` enumerates all combinations.

The order follows the dictionary. Choosing a reading for a specific context,
including tone changes, may require additional linguistic judgment.

Run the tests with `python -m unittest ipa2.test`.
