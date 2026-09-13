"""Distance to realizability for k = m = 2 (two colors, two figures), n <= NMAX.

Realizable matrices: A = X^T L Y over all maps x, y : [n] -> {1,2}.  Maps with an
empty class give matrices with a zero row or column; these are exactly the padded
realizable matrices of smaller format that the distance d_n allows as targets.
Feasible matrices: (s, u, t), 1 <= s, u <= T-1, max(0, s+u-T) <= t <= min(s, u).

Reports, for each n: the counts of Table tab:counts (feasible / realizable, no
zero row or column), the distribution of d_n(A) over feasible A, the extremal
matrices, the same for d'_n (targets with no zero row/column), and a check of the
marginal heuristic  d_n(A) <= 2 * dist(t, [t_min(s,u), t_max(s,u)]).

Run: python3 distance_2x2.py [NMAX=8]
"""
import sys
from collections import Counter, defaultdict

def realizable_set(n):
    T = n*(n+1)//2
    full = set(); padded = set()
    rows = list(range(1, n+1))
    for xm in range(1 << n):
        R1 = [i for i in rows if xm >> (i-1) & 1]
        for ym in range(1 << n):
            C1 = [j for j in rows if ym >> (j-1) & 1]
            # t = #{(i,j): j<=i, i in R1, j in C1}
            t = sum(1 for i in R1 for j in C1 if j <= i)
            s = sum(R1)                          # row-1 tiles
            u = sum(n+1-j for j in C1)           # column-1 tiles
            A = (t, s-t, u-t, T-s-u+t)
            padded.add(A)
            if 0 < xm < (1 << n)-1 and 0 < ym < (1 << n)-1:
                full.add(A)
    return full, padded

def feasible(n):
    T = n*(n+1)//2
    for s in range(1, T):
        for u in range(1, T):
            for t in range(max(0, s+u-T), min(s, u)+1):
                yield (t, s-t, u-t, T-s-u+t)

def l1half(A, B):
    return sum(abs(a-b) for a, b in zip(A, B)) // 2

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for n in range(2, NMAX+1):
        T = n*(n+1)//2
        full, padded = realizable_set(n)
        feas = list(feasible(n))
        # interval data per marginal class
        tt = defaultdict(list)
        for (t, b, c, e) in full:
            tt[(t+b, t+c)].append(t)
        dist = Counter(); distx = Counter(); worst = []; worstx = []
        heur_viol = []
        padded_l = list(padded); full_l = list(full)
        for A in feas:
            d = 0 if A in padded else min(l1half(A, B) for B in padded_l)
            dx = 0 if A in full else min(l1half(A, B) for B in full_l)
            dist[d] += 1; distx[dx] += 1
            if d and d >= max(dist.keys()): worst.append((d, A))
            if dx and dx >= max(distx.keys()): worstx.append((dx, A))
            s, u, t = A[0]+A[1], A[0]+A[2], A[0]
            if (s, u) in tt:
                lo, hi = min(tt[(s, u)]), max(tt[(s, u)])
                gap = max(0, lo-t, t-hi)
                if d > 2*gap: heur_viol.append((A, d, gap))
        md = max(dist); mdx = max(distx)
        print(f"n={n}: feasible={len(feas)} realizable={len(full)} | "
              f"d distribution {dict(sorted(dist.items()))} max={md} e.g. {[A for d,A in worst if d==md][:4]} | "
              f"d' distribution {dict(sorted(distx.items()))} max={mdx} e.g. {[A for d,A in worstx if d==mdx][:4]} | "
              f"heuristic 2*gap violated: {len(heur_viol)} e.g. {heur_viol[:3]}")
        sys.stdout.flush()
