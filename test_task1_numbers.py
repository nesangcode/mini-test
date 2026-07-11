import io
import unittest
from contextlib import redirect_stdout

from task1_numbers import is_prime, main, transform


EXPECTED_OUTPUT = (
    "Bar, Foo, 98, Foo, Bar, 94, Foo, 92, 91, FooBar, 88, Foo, 86, Bar, "
    "Foo, 82, Foo, Bar, Foo, 77, 76, FooBar, 74, Foo, Bar, Foo, 68, Foo, "
    "Bar, 64, Foo, 62, FooBar, 58, Foo, 56, Bar, Foo, 52, Foo, Bar, 49, "
    "Foo, 46, FooBar, 44, Foo, Bar, Foo, 38, Foo, Bar, 34, Foo, 32, "
    "FooBar, 28, Foo, 26, Bar, Foo, 22, Foo, Bar, Foo, 16, FooBar, 14, "
    "Foo, Bar, Foo, 8, Foo, 4, 1\n"
)


class PrimeTests(unittest.TestCase):
    def test_prime_numbers(self) -> None:
        for number in (2, 3, 5, 97):
            with self.subTest(number=number):
                self.assertTrue(is_prime(number))

    def test_non_prime_numbers_and_boundaries(self) -> None:
        for number in (-1, 0, 1, 4, 9, 15, 100):
            with self.subTest(number=number):
                self.assertFalse(is_prime(number))


class TransformTests(unittest.TestCase):
    def test_skips_primes_before_substitution(self) -> None:
        self.assertIsNone(transform(3))
        self.assertIsNone(transform(5))

    def test_foo(self) -> None:
        self.assertEqual(transform(9), "Foo")
        self.assertEqual(transform(12), "Foo")

    def test_bar(self) -> None:
        self.assertEqual(transform(10), "Bar")
        self.assertEqual(transform(25), "Bar")

    def test_foobar(self) -> None:
        self.assertEqual(transform(15), "FooBar")
        self.assertEqual(transform(45), "FooBar")
        self.assertEqual(transform(90), "FooBar")

    def test_plain_number(self) -> None:
        self.assertEqual(transform(1), "1")
        self.assertEqual(transform(98), "98")

    def test_complete_output(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertEqual(output.getvalue(), EXPECTED_OUTPUT)


if __name__ == "__main__":
    unittest.main()
