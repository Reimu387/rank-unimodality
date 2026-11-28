"""Supplementary implementation checks for the consolidated boundary-cap lemma.

This does not replace the proof, and does not extend the certified slack range.
Python 3.10+; uses the original direct rank-polynomial routine as an oracle.
"""
from itertools import product
from random import Random
from verify_composition import rank_polynomial


def jet(coefficients, depth):
    return tuple((coefficients + [0] * (depth + 1))[:depth + 1])


def slack_window(word):
    n = sum(word)
    m = max(word)
    d = n - 2*m
    t = n - m
    a = rank_polynomial(word)
    return tuple(a[k] - a[k-1] for k in range(t-d//2+1, t+1))


def main():
    tests = 0
    for length in range(6):
        for word in product(range(1, 6), repeat=length):
            actual = rank_polynomial(word)
            for depth in range(7):
                capped = tuple(min(x, depth+1) for x in word)
                new = rank_polynomial(capped)
                assert jet(actual, depth) == jet(new, depth)
                assert jet(actual[::-1], depth) == jet(new[::-1], depth)
                tests += 1
    print(f'Two-ended truncation: {tests:,} word/depth checks passed.')
    rng = Random(20261128)
    count = 0
    changed = 0
    while count < 1200:
        length = rng.randrange(3, 11)
        arms = [rng.randrange(1, 60) for _ in range(length-1)]
        d = rng.randrange(2, 25)
        m = sum(arms)-d
        if m < max(arms):
            continue
        pivot = rng.randrange(length)
        old = tuple(arms[:pivot] + [m] + arms[pivot:])
        new_arms = [min(x,d) for x in arms]
        new_m = sum(new_arms)-d
        new = tuple(new_arms[:pivot] + [new_m] + new_arms[pivot:])
        assert new_m >= max(new_arms)
        assert sum(new)-2*new_m == d
        assert sum(new) <= (2*length-3)*d
        assert slack_window(old) == slack_window(new)
        count += 1
        changed += new != old
    print(f'Slack-window preservation: {count:,} hosts passed ({changed:,} changed).')


if __name__ == '__main__':
    main()
