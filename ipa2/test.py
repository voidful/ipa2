import unittest

from ipa2 import IPA2


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.yue = IPA2("yue")

    def test_phrase_match_precedes_single_characters(self):
        readings, missing = self.yue.convert_sent("你好")
        self.assertEqual(["lei˩˧hou˧˥", "nei˩˧hou˧˥"], readings)
        self.assertEqual([], missing)

    def test_all_combinations(self):
        readings, missing = self.yue.convert_sent("今天天氣不錯")
        self.assertEqual(len(readings), 6)
        self.assertFalse(missing)
        self.assertEqual(self.yue.convert_sent("今天天氣不錯", max_results=2)[0], readings[:2])

    def test_bounded_product(self):
        readings, _ = self.yue.convert_sent("你好" * 60, max_results=3)
        self.assertEqual(len(readings), 3)
        for value in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                self.yue.convert_sent("你好", max_results=value)

    def test_unknown_tokens(self):
        self.assertEqual(([], ["Hello", "!"]), self.yue.convert_sent("Hello!"))
        self.assertEqual(([], []), self.yue.convert_sent("   "))
        _, missing = self.yue.convert_sent("你好，Hello！")
        self.assertEqual(missing, ["，", "Hello", "！"])

    def test_mandarin_scripts(self):
        traditional = IPA2("zh-TW").convert_sent("歡迎")
        simplified = IPA2("zh_CN").convert_sent("欢迎")
        self.assertEqual(traditional, simplified)
        self.assertEqual(traditional, (["xwan˥˥ɪŋ˧˥"], []))
        both = IPA2("zh")
        self.assertEqual(both.convert_sent("歡迎"), traditional)
        self.assertEqual(both.convert_sent("欢迎"), simplified)

    def test_language_selection(self):
        self.assertIn("zho-s", IPA2.available_languages())
        with self.assertRaisesRegex(ValueError, "available_languages"):
            IPA2("missing")
        for value in (None, [], [3]):
            with self.assertRaises(ValueError):
                IPA2(value)

    def test_multiple_dictionaries(self):
        readings, missing = IPA2(["yue", "eng-us"]).convert_sent("你好 Hello!")
        self.assertEqual(missing, ["!"])
        self.assertEqual(len(readings), 4)

    def test_full_width_latin_words_in_mixed_text(self):
        lookup = IPA2(["zh-TW", "eng-us"])
        expected = lookup.convert_sent("歡迎，Hello！")
        self.assertEqual(expected[1], ["，", "！"])
        for word in ("Ｈｅｌｌｏ", "ＨeＬlo", "ＨＥＬＬＯ"):
            self.assertEqual(lookup.convert_sent("歡迎，" + word + "！"), expected)
            self.assertEqual(self.yue.convert_sent(word), ([], [word]))

    def test_native_dictionary_spelling_still_wins(self):
        self.assertEqual(IPA2("jpn").convert_sent("おｋ"), (["oke", "oːkeː"], []))
