import re
import unittest

from tools.slugify import slugify

_FALLBACK_RE = re.compile(r"^video-[0-9a-f]{8}$")


class TestBasicSlugify(unittest.TestCase):
    def test_simple_title(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_punctuation_and_symbols(self):
        self.assertEqual(
            slugify("How to Cook Rice!! (2024) #shorts"),
            "how-to-cook-rice-2024-shorts",
        )

    def test_whitespace_collapses(self):
        self.assertEqual(slugify("  spaced   out  "), "spaced-out")

    def test_leading_trailing_separators(self):
        self.assertEqual(slugify("---leading & trailing---"), "leading-trailing")

    def test_symbol_only_word_fragments(self):
        self.assertEqual(slugify("Top 10 C++ Tips"), "top-10-c-tips")

    def test_accents_fold(self):
        self.assertEqual(slugify("Café Déjà Vu"), "cafe-deja-vu")

    def test_emoji_dropped(self):
        self.assertEqual(slugify("🔥🔥 FIRE 🔥"), "fire")

    def test_output_shape(self):
        for title in (
            "Hello World",
            "How to Cook Rice!! (2024) #shorts",
            "  spaced   out  ",
            "---leading & trailing---",
        ):
            result = slugify(title)
            self.assertNotRegex(result, r"^-|-$")
            self.assertNotIn("--", result)
            self.assertRegex(result, r"^[a-z0-9]+(-[a-z0-9]+)*$")


class TestTruncation(unittest.TestCase):
    def test_under_max_length_unchanged(self):
        self.assertEqual(slugify("short title", max_length=60), "short-title")

    def test_exactly_max_length_unchanged(self):
        self.assertEqual(slugify("aaaa bbb", max_length=8), "aaaa-bbb")

    def test_over_max_length_cuts_at_word_boundary(self):
        result = slugify(
            "the quick brown fox jumps over the lazy dog", max_length=20
        )
        self.assertEqual(result, "the-quick-brown-fox")
        self.assertLessEqual(len(result), 20)
        self.assertFalse(result.endswith("-"))

    def test_cut_never_splits_a_word(self):
        result = slugify(
            "the quick brown fox jumps over the lazy dog", max_length=20
        )
        full = "the-quick-brown-fox-jumps-over-the-lazy-dog"
        self.assertTrue(full.startswith(result))
        self.assertTrue(full[len(result)] == "-")

    def test_single_long_word_hard_cut(self):
        result = slugify("a" * 70, max_length=10)
        self.assertEqual(result, "a" * 10)
        self.assertEqual(len(result), 10)

    def test_default_max_length(self):
        result = slugify("word " * 30)
        self.assertLessEqual(len(result), 60)


class TestFallback(unittest.TestCase):
    def test_non_ascii_only_title(self):
        self.assertRegex(slugify("日本語のタイトル"), _FALLBACK_RE)

    def test_pinned_hash_literal(self):
        self.assertEqual(slugify("日本語のタイトル"), "video-348774f3")

    def test_empty_string(self):
        self.assertEqual(slugify(""), "video-e3b0c442")

    def test_whitespace_only(self):
        self.assertRegex(slugify("   "), _FALLBACK_RE)

    def test_emoji_only(self):
        self.assertRegex(slugify("🎉🎉🎉"), _FALLBACK_RE)

    def test_stable_across_calls(self):
        self.assertEqual(slugify("日本語のタイトル"), slugify("日本語のタイトル"))

    def test_distinct_titles_distinct_fallbacks(self):
        self.assertNotEqual(slugify("日本語のタイトル"), slugify("한국어 제목"))

    def test_fallback_not_truncated_by_max_length(self):
        result = slugify("日本語", max_length=5)
        self.assertRegex(result, _FALLBACK_RE)
        self.assertEqual(len(result), 14)

    def test_mixed_ascii_and_non_ascii_uses_ascii_words(self):
        self.assertEqual(slugify("日本語 Tutorial"), "tutorial")


class TestValidation(unittest.TestCase):
    def test_zero_max_length_raises(self):
        with self.assertRaises(ValueError):
            slugify("title", max_length=0)

    def test_negative_max_length_raises(self):
        with self.assertRaises(ValueError):
            slugify("title", max_length=-1)


if __name__ == "__main__":
    unittest.main()
