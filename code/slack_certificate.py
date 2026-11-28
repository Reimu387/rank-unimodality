"""Certify composition-ideal rank unimodality at prescribed N - 2*max(w).

Examples:
    python slack_certificate.py --self-test
    python slack_certificate.py 6 7 8 9 --verbose

Python 3.10+ and its standard library suffice. A completed row certifies all
lengths and all part sizes at that delta. An actual failure prints a host.
Running time and memory grow with the requested delta.
"""

import argparse
from collections import defaultdict
from itertools import combinations_with_replacement, product
from math import comb
from random import Random
from time import perf_counter


def pairs(a, b):
    if a is b:
        return combinations_with_replacement(a, 2)
    return product(a, b)


def choose(n, k):
    if k < 0:
        return 0
    if n < 0:
        return (-1) ** k * comb(k - n - 1, k)
    return comb(n, k) if k <= n else 0


def needed_depth(n, hmax):
    """Orders above this depth have nonnegative, nondecreasing slope contributions."""
    last = 0
    for j in range(1, hmax + 1):
        column = [choose(n - j, h - j) for h in range(hmax + 1)]
        marked = [2 * v - (column[h - 1] if h else 0) for h, v in enumerate(column)]
        if any(a > b for seq in (column, marked) for a, b in zip(seq, seq[1:])):
            last = j
    return max(min(2, hmax), last)


class Digits:
    """Encode polynomials as integers with one unsigned coefficient per digit."""

    def __init__(self, bits):
        self.bits = bits
        self.base = 1 << bits
        self.digit = self.base - 1

    def interval(self, top):
        return (self.base ** (top + 1) - 1) // self.digit

    def mask(self, top):
        return (1 << (self.bits * (top + 1))) - 1

    def at(self, poly, k):
        return (poly >> (self.bits * k)) & self.digit if k >= 0 else 0


class UpperBands:
    """Cartesian-tree closure of high-rank profiles to a fixed loss depth."""

    def __init__(self, digits, depth):
        self.digits = digits
        self.depth = depth
        self.cap = depth + 1
        self.mask = digits.mask(depth)
        self.kernel = [0] + [
            digits.interval(min(m - 1, depth)) - (digits.base ** m if m <= depth else 0)
            for m in range(1, self.cap + 1)
        ]
        self.groups = [[
            (int(t > 0), t, digits.interval(min(t, depth))) for t in range(self.cap + 1)
        ]]
        self.bare = [[(w, r) for _, w, r in self.groups[0]]]

    def merge_top(self, m, a, b, prod):
        _, aw, ar = a
        _, bw, br = b
        value = self.kernel[min(m, self.cap)] * prod
        if m + bw <= self.depth:
            value += ar << (self.digits.bits * (m + bw))
        if m + aw <= self.depth:
            value += br << (self.digits.bits * (m + aw))
        return value & self.mask

    def productions(self, n):
        for i in range((n - 1) // 2 + 1):
            j = n - i - 1
            for a, b in pairs(self.groups[i], self.groups[j]):
                am, aw, ar = a
                bm, bw, br = b
                prod = ar * br
                for m in range(max(2, am, bm), self.cap + 1):
                    parent = (m, min(self.cap, m + aw + bw), self.merge_top(m, a, b, prod))
                    yield parent, i, a, j, b

    def ensure(self, n):
        while len(self.groups) <= n:
            states = {parent for parent, *_ in self.productions(len(self.groups))}
            self.groups.append(sorted(states))
            self.bare.append(sorted({(w, r) for _, w, r in states}))


def continuation_rows(n, hmax, depth):
    """Linear map from coefficients through depth to their binomial extension."""
    rows = []
    for h in range(hmax + 1):
        row = []
        for k in range(depth + 1):
            if h <= depth:
                row.append(int(h == k))
                continue
            v = sum((-1) ** (j - k) * choose(n - k, j - k) * choose(n - j, h - j)
                    for j in range(k, depth + 1))
            row.append(v)
        rows.append(row)
    return rows


def tested_pairs(ns, bands, hmax, deltas):
    """Coarse pairs whose low ranks or remaining high ranks still matter."""
    out = {d: set() for d in deltas}
    total = 0
    digits = bands.digits
    depth = bands.depth
    upper = {d: [((d - h + 3) * 2 ** (d - h)) // 4
                 for h in range(hmax + 1)] for d in deltas}
    for n in ns:
        bands.ensure(n)
        rows = continuation_rows(n, hmax, depth)
        for i in range(n // 2 + 1):
            j = n - i
            for a, b in pairs(bands.bare[i], bands.bare[j]):
                aw, ar = a
                bw, br = b
                prod = ar * br
                # Below the cutoff in total arm weight we run an independent check.
                # A large host has no empty-empty term in the degrees used here.
                both = prod
                if aw <= depth:
                    both -= br << (digits.bits * aw)
                if bw <= depth:
                    both -= ar << (digits.bits * bw)
                if aw + bw <= depth:
                    both += 1 << (digits.bits * (aw + bw))
                raw = [digits.at(prod, h) for h in range(depth + 1)]
                nonempty = [digits.at(both, h) for h in range(depth + 1)]
                slopes = [raw[h] + nonempty[h] - (nonempty[h-1] if h else 0)
                          for h in range(depth + 1)]
                prev_nonempty = nonempty[-1]
                for h in range(depth + 1, hmax + 1):
                    row = rows[h]
                    here = sum(x * y for x, y in zip(row, nonempty))
                    slopes.append(sum(x * y for x, y in zip(row, raw)) + here - prev_nonempty)
                    prev_nonempty = here
                total += 1
                for d in deltas:
                    least = None
                    for h in range(hmax, 0, -1):
                        s = slopes[h]
                        if least is not None and s >= least + 2:
                            out[d].add(((i, aw, ar), (j, bw, br)))
                            break
                        if s < upper[d][h] and (least is None or s < least):
                            least = s
    return total, out


def refinements(bands, keys, fine, delta, top_only=False):
    """Invert the coarse grammar only for requested records; keep actual witnesses."""
    if not keys:
        return {}
    max_n = max(k[0] for k in keys)
    needed = [set() for _ in range(max_n + 1)]
    for n in range(max_n + 1):
        for state in bands.groups[n]:
            if (n, state[1], state[2]) in keys:
                needed[n].add(state)
    rules = defaultdict(list)
    for n in range(max_n, 0, -1):
        if not needed[n]:
            continue
        for parent, i, a, j, b in bands.productions(n):
            if parent not in needed[n]:
                continue
            rules[n, parent].append((i, a, j, b))
            needed[i].add(a)
            needed[j].add(b)
    low_degree = -1 if top_only else delta - 1
    part_cap = fine.cap if top_only else delta
    weight_cap = fine.cap if top_only else 2 * delta
    digits = fine.digits
    low_mask = digits.mask(low_degree)
    low_kernel = [digits.interval(min(m, low_degree)) - 2 for m in range(delta + 1)]
    exact = {}
    by_key = defaultdict(dict)
    for n in range(max_n + 1):
        for state in needed[n]:
            m0, w0, r0 = state
            records = {}
            if n == 0:
                last = weight_cap if w0 == bands.cap else w0
                for t in range(w0, last + 1):
                    rec = (int(t > 0), t, digits.interval(min(t, low_degree)),
                           digits.interval(min(t, fine.depth)))
                    records[rec] = () if top_only else (1,) * t
            else:
                max_root = part_cap if m0 == bands.cap else m0
                for i, a, j, b in rules[n, state]:
                    for left, right in pairs(exact[i, a], exact[j, b]):
                        am, aw, al, ar = left
                        bm, bw, bl, br = right
                        for m in range(max(m0, am, bm), max_root + 1):
                            lo = (al + bl + low_kernel[m] * al * bl) & low_mask
                            hi = fine.merge_top(m, (am, aw, ar), (bm, bw, br), ar * br)
                            rec = (m, min(weight_cap, m + aw + bw), lo, hi)
                            if rec not in records:
                                records[rec] = (() if top_only else
                                                exact[i, a][left] + (m,) + exact[j, b][right])
            exact[n, state] = records
            key = (n, w0, r0)
            if key in keys:
                by_key[key].update(records)
    return by_key


def exact_slopes(a, b, digits, hmax):
    _, aw, ar = a
    _, bw, br = b
    rev = ar * br
    both = rev - (ar << (digits.bits*bw)) - (br << (digits.bits*aw))
    both += 1 << (digits.bits*(aw+bw))
    return [digits.at(rev, h) + digits.at(both, h) - digits.at(both, h-1)
            for h in range(hmax + 1)]


def can_fail(slopes, upper):
    least = None
    for h in range(len(slopes)-1, 0, -1):
        s = slopes[h]
        # The true low coefficients are positive for weights 0..T.
        if least is not None and s >= max(least + 2, 2):
            return True
        if s < upper[h] and (least is None or s < least):
            least = s
    return False


def refine_flags(bands, fine, flagged, delta):
    """Discard inconclusive partial profiles using exact upper coefficients first."""
    keys = {k for group in flagged.values() for ab in group for k in ab}
    top = refinements(bands, keys, fine, delta, top_only=True)
    blocks = {}
    high_mask = fine.digits.mask(fine.depth - 1)
    for key in keys:
        by_prefix = defaultdict(set)
        for _, w, _, r in top[key]:
            by_prefix[w, r & high_mask].add((key[0], w, r))
        blocks[key] = [sorted(group) for group in by_prefix.values()]
    filtered = {d: set() for d in flagged}
    upper = {d: [((d-h+3) * 2**(d-h)) // 4 for h in range(fine.depth+1)] for d in flagged}
    for d, pairs_to_check in flagged.items():
        for ka, kb in pairs_to_check:
            for ba, bb in pairs(blocks[ka], blocks[kb]):
                # The last upper coefficient only influences the earliest slope,
                # with nonnegative multiplier. Start at both attainable minima.
                slopes = exact_slopes(ba[0], bb[0], fine.digits, fine.depth)
                if not can_fail(slopes, upper[d]):
                    continue
                for a, b in pairs(ba, bb):
                    if can_fail(exact_slopes(a, b, fine.digits, fine.depth), upper[d]):
                        filtered[d].add((a, b))
    return filtered


def exact_profiles_ok(left, right, d, hmax, digits):
    am, aw, al, ar = left
    bm, bw, bl, br = right
    prod = al * bl
    rev = ar * br
    seen_drop = False
    for h in range(hmax, 0, -1):
        value = 2 * digits.at(rev, h) - digits.at(rev, h - 1) - digits.at(prod, d - h)
        for wt, top in ((aw, br), (bw, ar)):
            value += digits.at(top, h - wt - 1) - digits.at(top, h - wt)
        if seen_drop and value > 0:
            return False
        seen_drop |= value < 0
    return True


def low_total(deltas):
    """Exact Cartesian recurrence at fixed total weight for the other branch."""
    cap = max(deltas) - 4
    bound = 2 * max(deltas) - 4
    digits = Digits(bound + 4)
    kernel = [digits.interval(m) - 2 for m in range(max(deltas) + 1)]
    groups = [{(0, 1): ()}]
    for w in range(1, bound + 1):
        group = {}
        for m in range(1, min(w, cap) + 1):
            for i in range((w - m) // 2 + 1):
                j = w - m - i
                for (am, a), (bm, b) in pairs(groups[i], groups[j]):
                    if max(am, bm) > m:
                        continue
                    f = a + b + kernel[m] * a * b
                    rec = (m, f)
                    if rec not in group:
                        group[rec] = groups[i][am, a] + (m,) + groups[j][bm, b]
        groups.append(group)
    counts = {}
    for d in deltas:
        counts[d] = 0
        for w in range(d + 1, 2*d - 3):
            m = w - d
            for i in range(w // 2 + 1):
                j = w - i
                for (am, a), (bm, b) in pairs(groups[i], groups[j]):
                    if max(am, bm) > m:
                        continue
                    f = a + b + kernel[m] * a * b
                    seen_drop = False
                    prev = digits.at(f, w - d//2)
                    for k in range(w - d//2 + 1, w + 1):
                        here = digits.at(f, k)
                        if seen_drop and here > prev:
                            raise ValueError(("counterexample", groups[i][am, a] + (m,) + groups[j][bm, b]))
                        seen_drop |= here < prev
                        prev = here
                    counts[d] += 1
    return counts


def certify(deltas, verbose=False):
    hmax = max(deltas) // 2
    # Both parities use the same fine representation, even when run separately.
    delta = 2 * hmax + 1
    limit = 2*hmax - 1 if hmax <= 4 else 2*hmax
    bits = max(((delta+3) * 2**delta).bit_length(),
               comb(2*limit+3+hmax, hmax).bit_length()) + 2
    digits = Digits(bits)
    fine = UpperBands(digits, hmax)
    low_counts = low_total(deltas)
    depth_groups = defaultdict(list)
    for n in range(limit + 1):
        depth = needed_depth(n, hmax)
        depth_groups[depth].append(n)
    stats = {d: [low_counts[d], 0, 0, 0] for d in deltas}
    for depth, ns in sorted(depth_groups.items(), reverse=True):
        begin = perf_counter()
        bands = UpperBands(digits, depth)
        checked, risky = tested_pairs(ns, bands, hmax, deltas)
        filtered = risky if depth == hmax else refine_flags(bands, fine, risky, delta)
        high_keys = {key for group in filtered.values() for pair in group for key in pair}
        def project(key):
            n, w, r = key
            return n, min(bands.cap, w), r & bands.mask
        keys = {project(k) for k in high_keys}
        full = refinements(bands, keys, fine, delta)
        exact = defaultdict(dict)
        for (n, _, _), recs in full.items():
            for rec, witness in recs.items():
                hk = (n, min(fine.cap, rec[1]), rec[3])
                if hk in high_keys:
                    exact[hk][rec] = witness
        for d in deltas:
            hits = 0
            for ka, kb in filtered[d]:
                for a, b in pairs(exact[ka], exact[kb]):
                    t = a[1] + b[1]
                    if t < 2*d - 3 or t-max(a[0], b[0]) < d:
                        continue
                    if not exact_profiles_ok(a, b, d, hmax, digits):
                        left, right = exact[ka][a], exact[kb][b]
                        raise ValueError(("counterexample", left + (sum(left+right)-d,) + right))
                    hits += 1
            stats[d][1] += checked
            stats[d][2] += len(risky[d])
            stats[d][3] += hits
        if verbose:
            print(f"  depth {depth}, n {ns}: coarse {checked:,}; requested arms {len(keys):,}; "
                  f"{perf_counter()-begin:.1f}s", flush=True)
    return stats


def exceptional_arms(hmax, digits, delta_cap):
    """Generate only short arms or arms with a strict drop through loss hmax."""
    limit = 2 * hmax - 2
    low_mask = digits.mask(delta_cap - 1)
    high_mask = digits.mask(hmax)
    low_kernel = [digits.interval(m) - 2 for m in range(hmax + 1)]
    high_kernel = [digits.interval(m - 1) - digits.base**m for m in range(hmax + 1)]
    groups = [{(int(t > 0), t, digits.interval(t), digits.interval(t)): (1,) * t
               for t in range(hmax + 1)}]
    for n in range(1, limit + 1):
        records = {}
        for i in range((n - 1) // 2 + 1):
            j = n - i - 1
            for a, b in pairs(groups[i], groups[j]):
                am, aw, al, ar = a
                bm, bw, bl, br = b
                reverse_product = ar * br
                for m in range(max(2, am, bm), hmax + 1):
                    weight = m + aw + bw
                    reverse = high_kernel[m] * reverse_product
                    if m + bw <= hmax:
                        reverse += ar << (digits.bits * (m + bw))
                    if m + aw <= hmax:
                        reverse += br << (digits.bits * (m + aw))
                    reverse &= high_mask
                    if weight > hmax and all(digits.at(reverse, h - 1) <= digits.at(reverse, h)
                                             for h in range(1, hmax + 1)):
                        continue
                    low = (al + bl + low_kernel[m] * al * bl) & low_mask
                    record = (m, weight, low, reverse)
                    if record not in records:
                        records[record] = groups[i][a] + (m,) + groups[j][b]
        groups.append(records)
    return groups


def certify_by_arms(deltas, verbose=False):
    hmax = max(deltas) // 2
    delta_cap = 2 * hmax + 1
    limit = 2*hmax - 1 if hmax <= 4 else 2*hmax
    bits = max(((delta_cap + 3) * 2**delta_cap).bit_length(),
               comb(2*limit + 3 + hmax, hmax).bit_length()) + 2
    digits = Digits(bits)
    small = low_total(deltas)
    groups = exceptional_arms(hmax, digits, delta_cap)
    buckets = []
    # Within each bucket only the last top coefficient can vary.
    for n, group in enumerate(groups):
        by_prefix = defaultdict(list)
        for record in group:
            _, weight, _, reverse = record
            by_prefix[min(weight, hmax+1), reverse & digits.mask(hmax-1)].append(record)
        layer = []
        for (w, _), members in by_prefix.items():
            minimum = (n, w, min(record[3] for record in members))
            layer.append((minimum, max(record[1] for record in members), members))
        buckets.append(layer)
    if verbose:
        print(f"  H={hmax}: {sum(map(len, groups)):,} exceptional arm records; "
              f"weight at most {max(a[1] for group in groups for a in group)}", flush=True)
    upper = {d: [((d - h + 3) * 2**(d-h)) // 4 for h in range(hmax + 1)] for d in deltas}
    counts = {d: [small[d], sum(map(len, groups)), 0, 0] for d in deltas}
    for n in range(limit + 1):
        for i in range(n // 2 + 1):
            j = n - i
            if j >= len(groups):
                continue
            for left, right in pairs(buckets[i], buckets[j]):
                a_min, a_max_weight, a_group = left
                b_min, b_max_weight, b_group = right
                if a_max_weight + b_max_weight < 2*min(deltas) - 3:
                    continue
                slopes = exact_slopes(a_min, b_min, digits, hmax)
                for d in deltas:
                    if a_max_weight + b_max_weight < 2*d - 3:
                        continue
                    counts[d][2] += 1
                    if not can_fail(slopes, upper[d]):
                        continue
                    for a, b in pairs(a_group, b_group):
                        t = a[1] + b[1]
                        if t < 2*d-3 or t-d < max(a[0], b[0]):
                            continue
                        counts[d][3] += 1
                        if not exact_profiles_ok(a, b, d, hmax, digits):
                            witness = groups[i][a] + (t-d,) + groups[j][b]
                            raise ValueError(("counterexample", witness))
    return counts


def direct_ranks(word):
    """Independent oracle by the first letter's leftmost eligible position."""
    suffixes = [[1] for _ in range(len(word) + 1)]
    for start in reversed(range(len(word))):
        total = sum(word[start:])
        jumps = [0] * (total + 2)
        largest = 0
        for end in range(start, len(word)):
            if word[end] <= largest:
                continue
            for k, value in enumerate(suffixes[end + 1]):
                jumps[largest + 1 + k] += value
                jumps[word[end] + 1 + k] -= value
            largest = word[end]
        active = 0
        result = []
        for jump in jumps[:-1]:
            active += jump
            result.append(active)
        result[0] += 1
        suffixes[start] = result
    return suffixes[0]


def self_test():
    digits = Digits(24)
    coarse = UpperBands(digits, 1)
    fine = UpperBands(digits, 2)
    cap = 4
    coarse.ensure(2)
    keys = {(n, w, r) for n, states in enumerate(coarse.bare) for w, r in states}
    computed = refinements(coarse, keys, fine, cap)
    oracle = defaultdict(set)
    count = 0
    for n in range(3):
        for letters in product(range(2, cap + 1), repeat=n):
            for runs in product(range(2 * cap + 1), repeat=n + 1):
                word = (1,) * runs[0]
                for m, t in zip(letters, runs[1:]):
                    word += (m,) + (1,) * t
                coeffs = direct_ranks(word)
                w = sum(word)
                lo = sum(a << (digits.bits*k) for k, a in enumerate(coeffs[:cap]))
                hi = sum(a << (digits.bits*k) for k, a in enumerate(coeffs[::-1][:3]))
                key = (n, min(2, w), hi & digits.mask(1))
                oracle[key].add((max(word, default=0), min(2*cap, w), lo, hi))
                count += 1
    assert keys == set(oracle)
    assert all(set(computed[k]) == oracle[k] for k in keys)

    hmax = 3
    generated = exceptional_arms(hmax, digits, 7)
    small_arms = 0
    for n in range(3):
        expected = set()
        for letters in product((2, 3), repeat=n):
            for runs in product(range(4), repeat=n + 1):
                word = (1,) * runs[0]
                for m, t in zip(letters, runs[1:]):
                    word += (m,) + (1,) * t
                a = direct_ranks(word)
                r = (a[::-1] + [0] * hmax)[:hmax+1]
                if sum(word) <= hmax or any(x > y for x, y in zip(r, r[1:])):
                    low = sum(val << (digits.bits*k) for k, val in enumerate(a[:7]))
                    rev = sum(val << (digits.bits*k) for k, val in enumerate(r))
                    expected.add((max(word, default=0), sum(word), low, rev))
                small_arms += 1
        assert set(generated[n]) == expected

    rng = Random(20261128)
    tested = 0
    for _ in range(400):
        hmax = rng.randrange(3, 8)
        arms = [tuple(rng.randrange(1, 9) for _ in range(rng.randrange(9))) for _ in range(2)]
        a, b = map(direct_ranks, arms)
        n = sum(x > 1 for arm in arms for x in arm)
        depth = needed_depth(n, hmax)
        rows = continuation_rows(n, hmax, depth)
        prod = [0] * (len(a) + len(b) - 1)
        both = list(prod)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                prod[i+j] += x*y
                if i and j:
                    both[i+j] += x*y
        for poly, marked in (([p-c for p, c in zip(prod, both)], False), (both, True)):
            values = (poly[::-1] + [0] * hmax)[:hmax + 1]
            gamma = [sum((-1)**(j-k) * choose(n-k, j-k) * values[k]
                         for k in range(j + 1)) for j in range(hmax + 1)]
            assert min(gamma) >= 0
            base = [sum(x*y for x, y in zip(row, values)) for row in rows]
            tail = [x-y for x, y in zip(values, base)]
            if marked:
                tail = [2*x - (tail[h-1] if h else 0) for h, x in enumerate(tail)]
            assert tail[0] >= 0 and all(x <= y for x, y in zip(tail, tail[1:]))
        if any(len(poly)-1 > hmax and all(poly[-h-1] >= poly[-h] for h in range(1, hmax+1))
               for poly in (a, b)):
            rv = (prod[::-1] + [0]*hmax)[:hmax+1]
            nonempty = (both[::-1] + [0]*hmax)[:hmax+1]
            slopes = [x + nonempty[h] - (nonempty[h-1] if h else 0) for h, x in enumerate(rv)]
            assert all(x <= y for x, y in zip(slopes, slopes[1:]))
        # Check the peak identity against the independent oracle at every rank.
        m = rng.randrange(max((1, *arms[0], *arms[1])), 12)
        whole = direct_ranks(arms[0] + (m,) + arms[1])
        for k, actual in enumerate(whole):
            expected = ((a[k] if k < len(a) else 0) + (b[k] if k < len(b) else 0)
                        - (prod[k] if k < len(prod) else 0) + sum(prod[max(0, k-m):k]))
            assert actual == expected
        tested += 1
    print(f"Self-test passed: {count:,} band-oracle arms, {small_arms} pruning-oracle arms, "
          f"and {tested} independent pairs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deltas", nargs="*", type=int)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--method", choices=("arms", "bands"), default="arms")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        if not args.deltas:
            raise SystemExit(0)
    if not args.deltas:
        args.deltas = [6, 7]
    if min(args.deltas) < 4:
        parser.error("Specify delta >= 4. Values up to 3 follow directly from the two rank bounds.")
    groups = defaultdict(list)
    for delta in sorted(set(args.deltas)):
        groups[delta//2].append(delta)
    if args.method == "arms":
        print("delta | small-total pairs | exceptional arms | candidate bucket pairs "
              "| exact large-total pairs | result", flush=True)
    else:
        print("delta | small-total pairs | coarse pairs | flagged coarse pairs "
              "| exact large-total pairs | result", flush=True)
    for deltas in groups.values():
        method = certify_by_arms if args.method == "arms" else certify
        for delta, counts in method(deltas, args.verbose).items():
            print(delta, *counts, "PASS", sep=" | ", flush=True)
