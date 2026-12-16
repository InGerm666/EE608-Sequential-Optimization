"""Verify the local search constraints and the numerical claims in LOCAL_BO.md."""
from itertools import combinations

import numpy as np
from local_bo import BUDGET, START, load_sweep, replay
from local_core import gpr


def check_path(start, powers, measure):
    low, high = min(start), max(start)
    window = {p for p in powers if low <= p <= high}
    previous = list(start)
    for seen, q in replay(start, powers, measure):
        assert list(seen) == previous
        feasible = sorted(window.difference(seen))
        if start == START:
            print(f"After {len(seen)} trials: feasible powers {feasible} W, next {q}")
        if q is None:
            assert not feasible or len(seen) == BUDGET
        else:
            assert len(seen) < BUDGET and q in feasible
            previous.append(q)
    assert len(seen) == min(len(window), BUDGET)
    return seen


def check_example(seen):
    left, middle, right = 16.465, 18.300, 20.135
    assert np.isclose(middle, (left + right) / 2)
    a, b, c = gpr(seen, [left, middle, right])[0]
    assert b > (a + c) / 2
    print(f"Five-trial fitted mean violates convexity: {b:.3f} > {(a+c)/2:.3f} nm")


def main():
    powers, measure = load_sweep()
    runs = {s: check_path(s, powers, measure) for s in combinations(powers, 3)}
    check_example(runs[START])

    # Use the reference winner only after every path has finished.
    best = min(powers, key=lambda p: measure(p)[0])
    missed = [s for s in runs if best not in s]
    inside = [s for s in missed if min(s) < best < max(s)]
    outside = [s for s in missed if best < min(s) or best > max(s)]
    assert all(best not in runs[s] for s in outside)
    hits = sum(best in list(runs[s])[:7] for s in missed)
    print(f"{len(runs)} starts | {len(runs)-len(missed)} initial hits | "
          f"{len(inside)} reachable | {len(outside)} outside the interval")
    for group, name in [(inside, "reachable"), (missed, "all initial misses")]:
        print(f"By trial 7 ({name}): {hits}/{len(group)} = {hits/len(group):.1%}")
    print(f"Coverage limit among initial misses: {len(inside)/len(missed):.1%}")


if __name__ == "__main__":
    main()
