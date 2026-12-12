"""Task 1 - time 500 look-ups in a list, with binary_search, and in a set."""
import random
import time

from algorithms import binary_search

LOOKUPS = 500


def time_it(check, targets):
    """Return the seconds taken to run check(target) for every target."""
    start = time.perf_counter()
    for target in targets:
        check(target)
    return time.perf_counter() - start


def main():
    """Print one timing row for each list size."""
    random.seed(1)
    print(f"{'n':>10} | {'x in list (s)':>14} | {'binary_search (s)':>17} | {'x in set (s)':>13}")
    print("-" * 64)
    for n in (1_000, 10_000, 100_000, 1_000_000):
        numbers = list(range(n))          # already sorted
        number_set = set(numbers)
        targets = [random.randrange(n) for _ in range(LOOKUPS)]
        t_list = time_it(lambda x: x in numbers, targets)
        t_binary = time_it(lambda x: binary_search(numbers, x), targets)
        t_set = time_it(lambda x: x in number_set, targets)
        print(f"{n:>10,} | {t_list:>14.6f} | {t_binary:>17.6f} | {t_set:>13.6f}")


if __name__ == "__main__":
    main()
