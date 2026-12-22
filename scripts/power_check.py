"""How often can the held-out photos show that B3 beats B2? Simulation behind docs/research/gemini-evaluation.md."""

import random
from math import comb

RUNS = 4000
EASY_ERROR = 0.01  # share of easy photos B1 gets dangerously wrong (guess)
B3_CATCHES = 0.9  # share of B1's dangerous errors B3 stops (guess)
ALPHA = 0.025  # 5% split over the two main comparisons, expiry dates and banknotes


def sign_test(wins: int, losses: int) -> float:
    """Two-sided exact McNemar p-value on the discordant pairs."""
    n = wins + losses
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n)


def power(photos: int, hard: int, hard_error: float, b2_catches: float) -> float:
    """Share of simulated experiments where B3 has significantly fewer errors than B2."""
    found = 0
    for _ in range(RUNS):
        wins = losses = 0
        for i in range(photos):
            if random.random() >= (hard_error if i < hard else EASY_ERROR):
                continue
            b3, b2 = random.random() < B3_CATCHES, random.random() < b2_catches
            wins += b3 and not b2
            losses += b2 and not b3
        found += wins > losses and sign_test(wins, losses) <= ALPHA
    return found / RUNS


if __name__ == "__main__":
    random.seed(1)
    assert sign_test(6, 0) > ALPHA > sign_test(7, 0)
    print("photos | hard | B1 error on hard | B2 catches | power")
    # Photos of one mode, two thirds hard: the old banknote and expiry sets, then the size chosen for each mode.
    for photos, hard in ((60, 40), (140, 93), (200, 133), (300, 200)):
        for hard_error in (0.075, 0.15, 0.25):
            for b2_catches in (0.3, 0.5):
                share = power(photos, hard, hard_error, b2_catches)
                print(f"{photos:6} | {hard:4} | {hard_error:16.1%} | {b2_catches:10.0%} | {share:.0%}")
