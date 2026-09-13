"""Table 1 of the distance section, for BOTH metrics, exact for n <= 10, k <= 6.

  d_n(a)  : nearest n-realizable multiset, vanishing parts allowed (b may have < k parts)
  d'_n(a) : nearest n-realizable sequence with exactly k positive parts

Method: the set of all block-sum multisets of set partitions of [n] into <= k
blocks (padded with zeros to length k) is enumerated once per (n,k); the
distance of each feasible non-realizable a is then found by BFS over unit
moves (one tile re-typed) with membership tests in that set.

Run: python3 distance_metrics_compare.py [NMAX=10] [KMAX=6]
"""
import sys
from distance_bruteforce import set_partitions_sums, partitions_exact

def bfs_dist(a, real, allow_vanish, maxd=12):
    k = len(a)
    start = tuple(sorted(a, reverse=True))
    if start in real:
        return 0, start
    frontier = {start}; seen = {start}
    for d in range(1, maxd + 1):
        nxt = set()
        for s in frontier:
            for i in range(k):
                if s[i] == 0: continue
                for j in range(k):
                    if i == j: continue
                    b = list(s); b[i] -= 1; b[j] += 1
                    if b[i] == 0 and not allow_vanish: continue
                    b = tuple(sorted(b, reverse=True))
                    if b in seen: continue
                    seen.add(b); nxt.add(b)
        for b in nxt:
            if b in real and (allow_vanish or b[-1] > 0):
                return d, b
        frontier = nxt
    return None, None

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    for n in range(4, NMAX + 1):
        T = n * (n + 1) // 2
        for k in range(3, KMAX + 1):
            if k > n: continue
            real = set_partitions_sums(n, k)
            cnt = nonreal = differ = 0
            best = {True: (0, []), False: (0, [])}
            for a in partitions_exact(T, k):
                cnt += 1
                if a in real: continue
                nonreal += 1
                dv, _ = bfs_dist(a, real, True)
                dx, _ = bfs_dist(a, real, False)
                if dv != dx: differ += 1
                for flag, d in ((True, dv), (False, dx)):
                    m, arg = best[flag]
                    if d > m: best[flag] = (d, [a])
                    elif d == m: arg.append(a)
            print(f"n={n} k={k}: feasible={cnt} nonreal={nonreal} | "
                  f"max d={best[True][0]} e.g. {best[True][1][:3]} | "
                  f"max d'={best[False][0]} e.g. {best[False][1][:3]} | "
                  f"#(d != d')={differ}")
            sys.stdout.flush()
