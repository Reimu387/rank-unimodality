"""Exact checks for the accompanying note on ranks of composition ideals.

Run with Python 3.10 or newer. All computations use integer arithmetic and
the standard library.
"""

from collections import Counter
from itertools import combinations, product
from math import comb
from random import Random


def rank_polynomial(word):
    """Coefficient list in ascending degree, using the earliest possible match."""
    suffixes = [[1] for _ in range(len(word) + 1)]
    for start in reversed(range(len(word))):
        total = sum(word[start:])
        changes = [0] * (total + 2)
        previous_max = 0
        for end in range(start, len(word)):
            bound = word[end]
            if bound <= previous_max:
                continue
            for degree, count in enumerate(suffixes[end + 1]):
                changes[degree + previous_max + 1] += count
                changes[degree + bound + 1] -= count
            previous_max = bound
        active = 0
        coeffs = []
        for delta in changes[:-1]:
            active += delta
            coeffs.append(active)
        coeffs[0] += 1
        suffixes[start] = coeffs
    return suffixes[0]


def subwords(word):
    choices = (range(part + 1) for part in word)
    return {tuple(x for x in selection if x) for selection in product(*choices)}


def central_differences(word):
    coeffs = rank_polynomial(word)
    total = sum(word)
    left = total // 2
    right = (total + len(word) - 1) // 2
    return tuple(coeffs[k] - coeffs[k - 1] for k in range(left + 1, right + 1))


def compress_peak(word):
    """Compress for delta >= 2, preserving the differences in the central window."""
    peak = max(word)
    pivot = word.index(peak)
    arms = word[:pivot] + word[pivot + 1:]
    slack = sum(arms) - peak
    assert slack >= 2
    depth = slack + len(word) + 2
    for j in range(1, len(word) + 1):
        if not any(j * depth < x <= (j + 1) * depth for x in arms):
            cap = (j + 1) * depth + 1
            break
    capped = tuple(min(x, cap) for x in arms)
    new_peak = sum(capped) - slack
    assert new_peak >= max(capped)
    return capped[:pivot] + (new_peak,) + capped[pivot:]


def greedy_boxes(word):
    """The coordinates of a box are the intervals [lower + 1, upper]."""
    for mask in range(1 << len(word)):
        lower = 0
        box = []
        for i, upper in enumerate(word):
            if mask & (1 << i):
                if upper <= lower:
                    break
                box.append((lower, upper))
                lower = 0
            else:
                lower = max(lower, upper)
        else:
            yield box


def numerator_terms(word):
    """Group the signed monomials of the boxes for an arbitrary dilation."""
    terms = Counter()
    for box in greedy_boxes(word):
        size = len(box)
        for chosen in product((0, 1), repeat=size):
            exponent = sum(interval[j] for interval, j in zip(box, chosen))
            terms[size, exponent] += (-1) ** sum(chosen)
    return {key: value for key, value in terms.items() if value}


def exact_dilated_difference(terms, scale, degree):
    answer = 0
    for (size, exponent), sign in terms.items():
        h = degree - size - scale * exponent
        if size >= 2 and h >= 0:
            answer += sign * comb(h + size - 2, size - 2)
        elif size == 1 and h == 0:
            answer += sign
        elif size == 0:
            answer += sign * (int(h == 0) - int(h == 1))
    return answer


def terminal_exponents(word):
    """The polynomial E_A of the consecutive-ones identity."""
    result = Counter()
    for prefix in subwords(word):
        if prefix and prefix[-1] == 1:
            continue
        stop = 0
        for x in prefix:
            while word[stop] < x:
                stop += 1
            stop += 1
        result[sum(prefix) + len(word) - stop] += 1
    return result


def check_small():
    count = 0
    for length in range(6):
        for word in product(range(1, 4), repeat=length):
            expected = Counter(map(sum, subwords(word)))
            coeffs = rank_polynomial(word)
            assert coeffs == [expected[k] for k in range(sum(word) + 1)]
            if word:
                upper = (sum(word) + length - 1) // 2
                assert all(a >= b for a, b in zip(coeffs[upper:], coeffs[upper + 1:]))
            count += 1
    print(f"Direct comparison with enumerated sets of subwords: {count} hosts")


def check_compression():
    rng = Random(20261128)
    count = 0
    changed = 0
    while count < 300:
        length = rng.randrange(4, 13)
        slack = rng.randrange(2, 28)
        arms = [rng.randrange(1, 24) for _ in range(length - 1)]
        for _ in range(rng.randrange(1, 4)):
            arms[rng.randrange(length - 1)] = rng.randrange(70, 260)
        peak = sum(arms) - slack
        if peak < max(arms):
            continue
        pivot = rng.randrange(length)
        word = tuple(arms[:pivot] + [peak] + arms[pivot:])
        reduced = compress_peak(word)
        assert central_differences(word) == central_differences(reduced)
        changed += reduced != word
        count += 1
    print(f"Central differences under compression: {count} hosts, {changed} shortened")


def check_ones():
    arms = [word for size in range(3) for word in product(range(1, 5), repeat=size)]
    count = 0
    for left, right in product(arms, repeat=2):
        e_left = terminal_exponents(left)
        e_right = terminal_exponents(right[::-1])
        base = rank_polynomial(left + right)
        for run in (1, 2, 5):
            expected = base + [0] * run
            for i, a in e_left.items():
                for j, b in e_right.items():
                    for h in range(1, run + 1):
                        expected[i + j + h] += a * b
            assert expected == rank_polynomial(left + (1,) * run + right)
            count += 1
    print(f"Factorization for a run of ones: {count} hosts")


def small_slack_arms():
    """One representative alphabet for rank 0..4 and top losses 0..2."""
    for nonone_count in range(8):
        for letters in product((2, 3, 6), repeat=nonone_count):
            for run_count in range(min(nonone_count + 1, 7 - nonone_count) + 1):
                for slots in combinations(range(nonone_count + 1), run_count):
                    for sizes in product((1, 2, 3, 6), repeat=run_count):
                        runs = dict(zip(slots, sizes))
                        word = []
                        for slot in range(nonone_count + 1):
                            word.extend([1] * runs.get(slot, 0))
                            if slot < nonone_count:
                                word.append(letters[slot])
                        yield tuple(word)


def arm_profiles():
    profiles = [set() for _ in range(8)]
    words = 0
    for arm in small_slack_arms():
        a = rank_polynomial(arm)
        top = tuple((a[::-1] + [0, 0])[:3])
        low = tuple((a + [0] * 4)[:5])
        weight = sum(arm)
        spare = weight - max(arm, default=0)
        profiles[top[1]].add((min(weight, 5), min(spare, 5), top, low))
        words += 1
    assert words == 172304
    assert [len(group) for group in profiles] == [1, 7, 12, 20, 16, 19, 23, 27]
    return profiles


def check_small_slack():
    profiles = arm_profiles()
    for slack, expected in ((4, 3949), (5, 3860)):
        count = 0
        for first_size, first_group in enumerate(profiles):
            for second_size in range(8 - first_size):
                for first in first_group:
                    for second in profiles[second_size]:
                        a, spare_a, top_a, low_a = first
                        b, spare_b, top_b, low_b = second
                        if min(a + spare_b, b + spare_a) < slack:
                            continue
                        top_product = (1, first_size + second_size,
                                       top_a[2] + first_size * second_size + top_b[2])
                        differences = []
                        for h in (2, 1):
                            j = slack - h
                            low_product = sum(low_a[i] * low_b[j-i] for i in range(j + 1))
                            slope = 2 * top_product[h] - top_product[h - 1] - low_product
                            for opposite_weight, top in ((b, top_a), (a, top_b)):
                                loss = h - opposite_weight
                                if loss >= 1:
                                    slope += top[loss - 1]
                                if loss >= 0:
                                    slope -= top[loss]
                            differences.append(slope)
                        assert not (differences[0] < 0 < differences[1])
                        count += 1
        assert count == expected
        print(f"All feasible small profiles at slack {slack}: {count} ordered pairs")


def check_ray():
    shape = (2, 5, 1, 4, 2, 6, 4)
    terms = numerator_terms(shape)
    expected = (
        (1846, 6022, 8718, 5896, 1525, 0),
        (1005, 3386, 5032, 3476, 915, 0),
        (92, 683, 1325, 1056, 305, 0),
    )
    print("Newton coefficients for t >= 2:")
    for shift, target in enumerate(expected, start=1):
        values = [exact_dilated_difference(terms, t, 12 * t + shift) for t in range(2, 8)]
        coefficients = []
        while values:
            coefficients.append(values[0])
            values = [b - a for a, b in zip(values, values[1:])]
        assert tuple(coefficients) == target
        print(f"  j={shift}  {coefficients}")

    assert central_differences(shape) == (171, 90, -17)
    for t in range(1, 16):
        word = tuple(t * x for x in shape)
        actual = rank_polynomial(word)
        for k in range(1, len(actual)):
            assert exact_dilated_difference(terms, t, k) == actual[k] - actual[k - 1]
    print("Rank 23 through 29 at t=2:", rank_polynomial(tuple(2*x for x in shape))[23:30])


if __name__ == "__main__":
    check_small()
    check_compression()
    check_ones()
    check_small_slack()
    check_ray()
