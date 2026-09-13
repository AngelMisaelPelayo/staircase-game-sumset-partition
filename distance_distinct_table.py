"""Table 2 of the distance section: n-feasible sequences with k pairwise DISTINCT
parts, 5 <= k <= 9, 6 <= n <= 13.  For every non-realizable one, both distances
(vanishing allowed / forbidden) by BFS and the order ord(a) of the companion
paper (assignment_tree.order).  Reports per cell: #non-realizable, max d, max d',
extremal sequences, max order, and whether d <= ord - 1 holds throughout.

Run: python3 distance_distinct_table.py [NMAX=13] [KMAX=9]
"""
import sys, time
from assignment_tree import n_realizable, order

def distinct_partitions(total, k, maxpart):
    """partitions of total into exactly k distinct positive parts, decreasing"""
    if k == 0:
        if total == 0: yield ()
        return
    lo = k  # smallest possible largest part: k, k-1, ..., 1
    for p in range(min(total - k*(k-1)//2, maxpart), lo - 1, -1):
        rest_max = total - p
        if rest_max > (p - 1) * (k - 1) - (k - 1) * (k - 2) // 2: break
        for r in distinct_partitions(total - p, k - 1, p - 1):
            yield (p,) + r

def real(b, n):
    b = tuple(x for x in b if x > 0)
    return n_realizable(b, n)

def distance(seq, n, allow_vanish=True, maxd=8):
    start = tuple(sorted(seq, reverse=True)); k = len(start)
    if real(start, n): return 0, start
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
            if real(b, n): return d, b
        frontier = nxt
    return None, None

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 13
    KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 9
    for k in range(5, KMAX + 1):
        for n in range(6, NMAX + 1):
            if k > n: continue
            T = n * (n + 1) // 2
            t0 = time.time()
            cnt = nonreal = differ = 0
            maxd = [0, []]; maxdx = [0, []]; maxord = [0, []]; viol = []
            for a in distinct_partitions(T, k, T):
                cnt += 1
                if real(a, n): continue
                nonreal += 1
                d, b = distance(a, n, True)
                dx, bx = distance(a, n, False)
                o = order(a, n)
                if d != dx: differ += 1
                if d > o - 1: viol.append((a, d, o))
                for store, val in ((maxd, d), (maxdx, dx), (maxord, o)):
                    if val > store[0]: store[0] = val; store[1][:] = [(a, b if store is maxd else (bx if store is maxdx else o))]
                    elif val == store[0]: store[1].append((a, b if store is maxd else (bx if store is maxdx else o)))
            print(f"k={k} n={n}: distinct feasible={cnt} nonreal={nonreal} | max d={maxd[0]} "
                  f"e.g. {maxd[1][:3]} | max d'={maxdx[0]} e.g. {[x[0] for x in maxdx[1][:3]]} | #(d!=d')={differ} | "
                  f"max ord={maxord[0]} e.g. {[x[0] for x in maxord[1][:3]]} | "
                  f"violations of d<=ord-1: {viol[:5]} (total {len(viol)}) | {time.time()-t0:.0f}s")
            sys.stdout.flush()
