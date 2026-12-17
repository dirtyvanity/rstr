import re
import unittest

from rstr import Xeger

MATCH_PATTERNS = [
    r'foo',
    r'\d',
    r'\D',
    r'A{3}',
    r'A{2,5}',
    r'\w',
    r'\W',
    r'foo|bar',
    r'(foo|bar)',
    r'[A-F]',
    r'[ABC]',
    r'^foo',
    r'foo$',
    r'[^a]',
    r'[^AEIOU]',
    r'foo(?=bar)',
    r'(foo|bar)baz\1',
    r'a*',
    r'a*?',
    r'\d{105}',
    r'\d{102,105}',
    r'(?>ab)+c',
    r'(?>foo|bar)baz',
    r'a*+b',
    r'\d++',
    r'x?+y',
    r'(?:ab){2,3}+c',
]

SEARCH_PATTERNS = [
    r'(?<=foo)bar',
]

REPEATED_MATCH_CASES = [
    (r'.+', None),
    (r'a*', 100),
    (r'b+', 100),
    (r'(?:(?:^|;)(AAA|BBB|CCC))+$', None),
    (r'(?m)\n(?:^|\A)', None),
    # #31: $ and (?!$) inside a repeated group
    (r'^(?:(?:1\d{2}|[1-9]?\d|2[0-4]\d|25[0-5])(?:\.(?!$)|$)){4}$', None),
    # #3: positive lookaheads that constrain what follows
    (r'foo(?=bar)bar', None),
    (r'^(?=.*\d)(?=.*[a-z])[a-z0-9]{8,12}$', None),
    (r'^(?=.{2,11}$)[a-zA-Z]{1,5}([ -][a-zA-Z]{1,5}){0,3}$', 11),
]


class TestXeger(unittest.TestCase):
    def setUp(self) -> None:
        self.rs = Xeger()

    def test_patterns_match(self) -> None:
        for pattern in MATCH_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIsNotNone(re.match(pattern, self.rs.xeger(pattern)))

    def test_patterns_match_repeatedly(self) -> None:
        for pattern, max_length in REPEATED_MATCH_CASES:
            with self.subTest(pattern=pattern):
                for _ in range(100):
                    result = self.rs.xeger(pattern)
                    if max_length is not None:
                        self.assertLessEqual(len(result), max_length)
                    self.assertIsNotNone(re.match(pattern, result))

    def test_unbounded_lookahead_with_low_star_plus_limit(self) -> None:
        pattern = r'^(?=.{2,11}$)[a-zA-Z]+([ -][a-zA-Z]+)*$'
        rs = Xeger(star_plus_limit=10)
        for _ in range(100):
            self.assertIsNotNone(re.match(pattern, rs.xeger(pattern)))

    def test_unsatisfiable_assertion_returns_a_draw(self) -> None:
        self.assertEqual(self.rs.xeger(r'a(?=b)c'), 'abc')

    def test_patterns_search(self) -> None:
        for pattern in SEARCH_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIsNotNone(re.search(pattern, self.rs.xeger(pattern)))
