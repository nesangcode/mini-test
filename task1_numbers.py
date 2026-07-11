from math import isqrt


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    for divisor in range(3, isqrt(n) + 1, 2):
        if n % divisor == 0:
            return False
    return True


def transform(n: int) -> str | None:
    if is_prime(n):
        return None

    if n % 3 == 0 and n % 5 == 0:
        return "FooBar"
    if n % 3 == 0:
        return "Foo"
    if n % 5 == 0:
        return "Bar"

    return str(n)


def main() -> None:
    results = [transform(n) for n in range(1, 101)]  # [1, ..., 100]

    output = [item for item in reversed(results) if item is not None]
    print(", ".join(output))


if __name__ == "__main__":
    main()
