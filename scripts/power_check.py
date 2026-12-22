"""How often can the held-out photos show that B3 beats B2? Simulation behind docs/research/gemini-evaluation.md.

One mode, 4 photos per item, two thirds of them hard. B2 answers as many photos as B3, best agreement score first,
and a tied score group counts by its expected errors. The test flips signs per item, not per photo.
"""

import random

RUNS = 1000
FLIPS = 400
PHOTOS_PER_ITEM = 4
ALPHA = 0.025  # 5% split over the two main comparisons, expiry dates and banknotes

# Every rate below is a guess until the week-2 probe and the dev set replace it.
EASY_ERROR = 0.01  # share of easy photos Gemini gets dangerously wrong
ITEM_CORRELATION = 0.5  # how alike the errors on photos of one item are
UNSTABLE_ERRORS = 0.5  # share of errors where the 5 answers differ, so B2 can see them
UNSTABLE_CORRECT = 0.1  # share of correct answers where the 5 answers differ
B3_FALSE_REFUSALS = 0.25  # share of correct answers B3 refuses


def item_error_rate(mean: float) -> float:
    """Error rate of one item, drawn so that photos of the same item fail together."""
    spread = 1 / ITEM_CORRELATION - 1
    return random.betavariate(mean * spread, (1 - mean) * spread)


def differences(items: int, hard_error: float, b3_catches: float, unstable: tuple[float, float]) -> list[float]:
    """Per item: expected B2 errors minus B3 errors, with B2 answering as many photos as B3."""
    photos = []
    for item in range(items):
        rate = item_error_rate(hard_error)
        for _ in range(PHOTOS_PER_ITEM):
            wrong = random.random() < (rate if random.random() < 2 / 3 else EASY_ERROR)
            stable = random.random() >= unstable[0 if wrong else 1]
            b3_speaks = random.random() >= (b3_catches if wrong else B3_FALSE_REFUSALS)
            photos.append((item, wrong, stable, b3_speaks))
    answered = sum(p[3] for p in photos)
    stable_count = sum(p[2] for p in photos)
    share_stable = min(1.0, answered / stable_count)
    share_unstable = max(0, answered - stable_count) / max(1, len(photos) - stable_count)
    result = [0.0] * items
    for item, wrong, stable, b3_speaks in photos:
        if wrong:
            result[item] += (share_stable if stable else share_unstable) - b3_speaks
    return result


def b3_wins(diffs: list[float]) -> bool:
    """Two-sided sign-flip permutation test per item, in B3's favour."""
    values = [d for d in diffs if d]
    observed = sum(values)
    if observed <= 0:
        return False
    as_extreme = sum(abs(sum(d if random.random() < 0.5 else -d for d in values)) >= observed for _ in range(FLIPS))
    return (as_extreme + 1) / (FLIPS + 1) <= ALPHA


def win_rate(items: int, hard_error: float, b3_catches: float, unstable: tuple[float, float]) -> float:
    return sum(b3_wins(differences(items, hard_error, b3_catches, unstable)) for _ in range(RUNS)) / RUNS


if __name__ == "__main__":
    random.seed(1)
    assert not b3_wins([1.0] * 5 + [0.0] * 45)
    assert b3_wins([1.0] * 12 + [0.0] * 38)
    print("False wins: B3 refuses at random and the 5 answers never differ (should stay near or under 2.5%)")
    for items in (50, 75):
        for hard_error in (0.15, 0.25):
            print(f"{items} items | {hard_error:.0%} | {win_rate(items, hard_error, B3_FALSE_REFUSALS, (0, 0)):.1%}")
    print("Power: items | Gemini error on hard photos | B3 catches 90%, 75%, 60%")
    for items in (50, 75):
        for hard_error in (0.075, 0.15, 0.25):
            shares = [win_rate(items, hard_error, b3, (UNSTABLE_ERRORS, UNSTABLE_CORRECT)) for b3 in (0.9, 0.75, 0.6)]
            print(f"{items} | {hard_error:.1%} | " + ", ".join(f"{s:.0%}" for s in shares))
