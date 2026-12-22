"""How often can the held-out photos show that B3 beats B2? Simulation behind docs/research/gemini-evaluation.md.

One mode, 4 photos per item, two thirds of them hard. B2 answers as many photos as B3, best agreement score first,
and a tied score group counts by its expected errors. The test flips signs per item, not per photo.
"""

import random

RUNS = 1000
FLIPS = 400
PHOTOS_PER_ITEM = 4
ITEMS = 75  # 300 held-out photos per mode
ALPHA = 0.025  # 5% split over the two main comparisons, expiry dates and banknotes

# Every rate below is a guess until the week-2 probe and the dev set replace it.
EASY_ERROR = 0.01  # share of easy photos Gemini gets dangerously wrong
ITEM_CORRELATION = 0.5  # how alike the errors on photos of one item are
UNSTABLE_ERRORS = 0.5  # share of errors where the 5 answers differ, so B2 can see them
UNSTABLE_CORRECT = 0.1  # share of correct answers where the 5 answers differ
B3_FALSE_REFUSALS = (0.25, 0.6)  # share of correct answers B3 refuses: hoped for, and weak OCR


def item_error_rate(mean: float) -> float:
    """Error rate of one item, drawn so that photos of the same item fail together."""
    spread = 1 / ITEM_CORRELATION - 1
    return random.betavariate(mean * spread, (1 - mean) * spread)


def differences(hard_error: float, b3_catches: float, refusals: float, unstable: tuple[float, float]) -> list[float]:
    """Per item: expected B2 errors minus B3 errors, with B2 answering as many photos as B3."""
    photos = []
    for item in range(ITEMS):
        rate = item_error_rate(hard_error)
        for _ in range(PHOTOS_PER_ITEM):
            wrong = random.random() < (rate if random.random() < 2 / 3 else EASY_ERROR)
            stable = random.random() >= unstable[0 if wrong else 1]
            b3_speaks = random.random() >= (b3_catches if wrong else refusals)
            photos.append((item, wrong, stable, b3_speaks))
    answered = sum(p[3] for p in photos)
    stable_count = sum(p[2] for p in photos)
    share_stable = min(1.0, answered / max(1, stable_count))
    share_unstable = max(0, answered - stable_count) / max(1, len(photos) - stable_count)
    result = [0.0] * ITEMS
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


def win_rate(hard_error: float, b3_catches: float, refusals: float, unstable: tuple[float, float]) -> float:
    return sum(b3_wins(differences(hard_error, b3_catches, refusals, unstable)) for _ in range(RUNS)) / RUNS


if __name__ == "__main__":
    random.seed(1)
    assert not b3_wins([1.0] * 5 + [0.0] * 45)
    assert b3_wins([1.0] * 12 + [0.0] * 38)
    print("False wins, B3 refuses at random and the 5 answers never differ: share refused | Gemini error 5%, 15%, 25%")
    for refusals in (0.25, 0.7, 0.8):
        wins = [win_rate(error, refusals, refusals, (0, 0)) for error in (0.05, 0.15, 0.25)]
        print(f"{refusals:.0%} | " + ", ".join(f"{w:.1%}" for w in wins))
    print("Power: correct answers refused | Gemini error on hard photos | B3 catches 90%, 75%, 60%")
    for refusals in B3_FALSE_REFUSALS:
        for error in (0.075, 0.15, 0.25):
            wins = [win_rate(error, c, refusals, (UNSTABLE_ERRORS, UNSTABLE_CORRECT)) for c in (0.9, 0.75, 0.6)]
            print(f"{refusals:.0%} | {error:.1%} | " + ", ".join(f"{w:.0%}" for w in wins))
